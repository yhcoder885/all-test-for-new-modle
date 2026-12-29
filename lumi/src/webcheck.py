"""Independently evaluate quantized WebGL positions and compare them to the
actual evaluated meshes. Covers morphs, anti-podality and weighted skinning."""
from pathlib import Path
import numpy as np,bpy,json,os,hashlib,gzip
base=Path(__file__).resolve().parents[1]
src=base/'cache/pearl.gz';data=gzip.decompress(src.read_bytes())
start=4+int.from_bytes(data[:4],'little')
meta=json.loads(data[4:start])
def get(key,cols):
 begin,count,dt=meta['chunks'][key]
 return np.frombuffer(data,dt,count,start+begin).reshape(-1,cols)
pos=get('position',3).astype('f')/64
pos[:,2]+=370
ids=get('joints',4)
weights=get('weights',4).astype('f')/255
assert np.all(np.abs(weights.sum(1)-1)<1.e-5)
morphId=get('morphIndex',1).ravel()
deltas=get('deform',3).astype('f')/512
poses=get('animation',8).reshape(meta['frames'],-1,8)
ctrl=get('controls',len(meta['faces']))
def shaped(i):
 vals=dict(zip(meta['faces'],ctrl[i]))
 shapes=np.zeros((meta['mcount'],3),'f')
 offset=0
 for first,n,name,side in meta['morphs']:
  b,j,q=(vals.get(k+side) for k in ('Blink','Joy','Squint'))
  if name.startswith('Joy.'):w=b*j
  elif name.startswith('Squint.'):w=q*(1-b)
  elif name=='Glide':w=4*b*(1-b)
  elif name=='Glide joy':w=4*b*(1-b)*j
  elif name=='Cheek roll':w=4*q*(1-q)*(1-b)
  elif name=='Soft':w=vals['Smile']
  elif name=='Phoneme':w=vals['Voice']
  elif name=='Puzzled':w=vals['Curious']
  elif name=='Lift':w=max(0.,vals['Brow lift'])
  elif name=='Down':w=max(0.,-vals['Brow lift'])
  elif name.startswith('Cuff'):w=vals['Cuff'+side]
  else:w=vals[name]
  shapes[first:first+n]+=deltas[offset:offset+n]*w
  offset+=n
 assert offset==len(deltas)
 return pos+shapes[morphId]
def skin(i):
 p=shaped(i)
 t=poses[i,ids[:,0]].copy()
 u=weights[:,0]<.9999
 ref=t[u,:4]
 group=t[u]*weights[u,0:1]
 for j in [1,2,3]:
  row=poses[i,ids[u,j]]
  mult=weights[u,j]*np.where((row[:,:4]*ref).sum(1)<0,-1.,1.)
  group+=mult[:,None]*row
 t[u]=group/np.linalg.norm(group[:,:4],axis=1)[:,None]
 r,w,d,k=t[:,:3],t[:,3:4],t[:,4:7],t[:,7:]
 return p+2*(np.cross(r,np.cross(r,p)+w*p)+w*d-k*r+np.cross(r,d))
scene=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
out={'mesh_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'vertices':len(pos),'poses':{},'groups':{}}
def check(f):
 scene.frame_set(f)
 expected=np.empty_like(pos)
 for name,ix,n,*rest in meta['parts']:
  verts=scene.objects[name].evaluated_get(dg).data.vertices
  assert len(verts)==n
  verts.foreach_get('co',expected[ix:ix+n].ravel())
 got=skin(f-1)
 if 'settle' in meta:
  cfg=meta['settle'];a,b=cfg['offsets'][f-1:f+1]
  table=get('residual',4)[a:b]
  ix=table[:,0].astype(int)+cfg['base']
  got[ix]+=table[:,1:].astype('f')/128
 err=np.linalg.norm(got-expected,axis=1)
 assert np.all(np.isfinite(err))
 for name,ix,n,_,_,_,_,code in meta['parts']:
  worst=float(err[ix:ix+n].max())
  if worst>out['groups'].get(code,{}).get('max_mm',-1):out['groups'][code]=dict(max_mm=round(worst,6),mesh=name,frame=f)
 stat=dict(max_mm=round(float(err.max()),6),rms_mm=round(float(np.mean(err*err)**.5),6),p99_mm=round(float(np.percentile(err,99)),6))
 print('WEB',f,stat,flush=True);out['poses'][f]=stat
for f in [1,52,53,122,211,226,238,243,267,295,336]:check(f)
(base/'qa/web-mesh.json').write_text(json.dumps(out,ensure_ascii=False,indent=1))
