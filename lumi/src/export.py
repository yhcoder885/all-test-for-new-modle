"""Compile the evaluated Blender model for the self-contained WebGL viewer.
Mesh data is rest-space, not a set of projected views. Export both triangle
indices and original edge lists so that the wireframe omits tessellation.
Film and face keys are sampled only from the local armature and its properties.
"""
import bpy,numpy as np,math,time,sys,os,struct,json,gzip
from pathlib import Path
from mathutils import Quaternion
base=Path(__file__).resolve().parents[1]
work=base/'cache'
sc=bpy.context.scene
rig=next(o for o in sc.objects if o.type=='ARMATURE')
sc.frame_set(1)
objects=[o for o in sc.objects if o.type=='MESH' and not o.hide_render and 'line' in o]
for o in objects:
 for m in o.modifiers:
  if m.type=='ARMATURE':m.show_viewport=False
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
names=[b.name for b in rig.data.bones];idx={n:i for i,n in enumerate(names)}
assert len(names)<256
rest=[b.matrix_local.inverted() for b in rig.data.bones]
bones=[[b.name,list(b.head_local),list(b.tail_local),idx.get(b.parent.name,-1) if b.parent else -1,b.use_deform] for b in rig.data.bones]
def field(seq,name,n=3,dt='f'):
 a=np.empty((len(seq),n),dt);seq.foreach_get(name,a.ravel());return a
def byte(t):return np.rint(np.clip(t,0,1)*255).astype('u1')
def srgb(t):
 return np.where(t>.0031308,np.maximum(t,0)**(1/2.4)*1.055-.055,t*12.92)
ts=time.time()
parts=[];vc=0;tc=0;ec=0;mc=1
morphs=[];deltas=[];blocks={}
def block(tag,v):
 blocks.setdefault(tag,[]).append(np.ascontiguousarray(v))
def short(x):return np.clip(np.rint(x),-32767,32767).astype('<i2')
for o in objects:
 m=o.evaluated_get(dg).data
 n=len(m.vertices)
 geom=field(m.vertices,'co');norm=field(m.vertices,'normal')
 pos=geom-[0,0,370]
 assert np.abs(pos).max()<511
 attribute=m.attributes
 colors=srgb(field(attribute['Tint'].data,'color',4)[:,:3])
 material=m.materials[0].get('kind',0)
 color=np.zeros((n,4),'u1')
 color[:,:3]=byte(colors)
 color[:,3]=np.uint8(o.get('ink',0)+material*4)
 line=np.zeros((n,4),'i1');line[:,:3]=np.rint(127*np.clip(norm,-1,1));line[:,3]=int(np.clip(np.round(o.get('line',0)*40),0,127))
 uv=np.zeros((n,2),'<u2')
 fx=np.zeros((n,4),'u1')
 if 'ArtUV' in attribute:
  uv[:,:]=np.rint(np.clip(field(attribute['ArtUV'].data,'vector')[:,:2],0,1)*65535)
  fx[:,0]=byte(field(attribute['Use print'].data,'value',1)[:,0])
 if 'Warmth' in attribute:fx[:,1]=byte(field(attribute['Warmth'].data,'value',1)[:,0])
 if 'Eye travel' in attribute:fx[:,2]=byte(-field(attribute['Eye travel'].data,'vector')[:,0]*100)
 fx[:,3]=int(o.users_collection[0].name[:2])
 ids=np.zeros((n,4),'u1');weights=np.zeros((n,4),'u1')
 groupids=[idx[g.name] for g in o.vertex_groups]
 if len(groupids)==1:ids[:,0]=groupids[0];weights[:,0]=255
 else:
  for k,v in enumerate(m.vertices):
   ww=sorted(((g.weight,groupids[g.group]) for g in v.groups if g.weight>1.e-5),reverse=True)[:4]
   total=sum(x[0] for x in ww)
   assert total>0.,o.name
   remaining=255
   for i,(w,j) in enumerate(ww):
    ids[k,i]=j
    val=min(remaining,round(w/total*255)) if i<len(ww)-1 else remaining
    weights[k,i]=val;remaining-=val
 mid=np.zeros(n,'<u2')
 if o.data.shape_keys:
  sk=o.data.shape_keys.key_blocks;neutral=field(sk[0].data,'co')
  assert len(sk[0].data)==n
  mid[:]=np.arange(mc,mc+n)
  assert mc+n<65536
  side=o.get('Cuff hand',o.name)[-2:]
  for k in list(sk)[1:]:
   values=field(k.data,'co')-neutral
   assert abs(values).max()<63.998
   deltas.append(short(values*512))
   morphs.append([mc,n,k.name,side])
  mc+=n
 block('position',short(pos*64));block('normal',line);block('color',color);block('uv',uv);block('effects',fx)
 block('joints',ids);block('weights',weights);block('morphIndex',mid)
 triangles=field(m.loop_triangles,'vertices',3,'i')+vc
 edges=np.sort(field(m.edges,'vertices',2,'i'),axis=-1)+vc
 edges=edges[np.lexsort((edges[:,1],edges[:,0]))]
 block('triangles',triangles);block('edges',edges)
 parts.append([o.name,vc,n,tc,triangles.size,ec,edges.size,int(o.users_collection[0].name[:2])])
 vc+=n;tc+=triangles.size;ec+=edges.size
print('REST MESH',round(time.time()-ts,2),vc,tc,ec,mc,flush=True)
for o in objects:o.hide_set(True)
dg.update()
# Capture the world-space skin transforms as dual quaternions. Quaternion
# signs are kept continuous in time before interpolation and per vertex.
frame_list=[];expressions=[]
facekeys=['Smile','Voice','Blink.L','Blink.R','Joy.L','Joy.R','Squint.L','Squint.R','Blush','Gaze','Brow lift','Curious','Cuff.L','Cuff.R']
for f in range(1,338):
 sc.frame_set(f)
 pc=rig.evaluated_get(dg).pose.bones
 fr=[]
 for ib,name in enumerate(names):
  M=pc[name].matrix@rest[ib];q=M.to_quaternion().normalized();p=M.to_translation()
  dual=(Quaternion((0.,p.x,p.y,p.z))@q)*.5
  fr.append((q.x,q.y,q.z,q.w,dual.x,dual.y,dual.z,dual.w))
 fr=np.array(fr,'f')
 if len(frame_list):
  dot=np.sum(fr[:,:4]*frame_list[-1][:,:4],axis=1)
  fr[dot<0]*=-1.
 frame_list.append(fr)
 expressions.append([pc['Hand'+n[-2:]]['Clearance'] if n.startswith('Cuff') else pc['Face'][n] for n in facekeys])
 if f%96==0:print(f,round(time.time()-ts,2),flush=True)
arr=np.stack(frame_list)
assert np.isfinite(arr).all()
assert np.linalg.norm(arr[-1]-arr[0])<.2
assert np.max(np.abs(np.array(expressions)[:,2]))>.85
stats={'parts':parts,'bones':bones,'frames':len(frame_list),'faces':facekeys,'morphs':morphs,'mcount':mc,'chunks':{},'vertices':vc,'triangles':tc//3,'edges':ec//2,'fps':24}
block('deform',np.concatenate(deltas))
block('animation',arr)
block('controls',np.array(expressions,'f'))
body=bytearray()
for k,rows in blocks.items():
 x=np.concatenate(rows).ravel()
 if k in ('triangles','edges'):x=np.diff(x,prepend=0).astype('<i4')
 while len(body)%4:body.append(0)
 stats['chunks'][k]=[len(body),len(x),str(x.dtype)]
 body.extend(x.tobytes())
header=json.dumps(stats,ensure_ascii=False,separators=(',',':')).encode()
while len(header)%4:header+=b' '
file=work/'pearl.bin'
with file.open('wb') as out:
 out.write(struct.pack('<I',len(header)));out.write(header);out.write(body)
(work/'stats.json').write_text(json.dumps(stats,ensure_ascii=False))
print('STORED',file.stat().st_size,round(time.time()-ts,2),flush=True)
