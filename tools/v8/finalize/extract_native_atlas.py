"""Extract the unchanged ten native packed Geometry Nodes inputs and cold pre-armature optical points for independent parity."""
import sys,json,hashlib,argparse,os,time
from pathlib import Path
import bpy,numpy as np
HOME=Path(__file__).resolve().parent;sys.path.insert(0,str(HOME))
from optimize_exact import checksum,NATIVE
ROLES={0:'Step 2A crisp sixteen knife pleats',1:'Step 2A split-gold skirt rail 0.714',2:'Step 2A split-gold skirt rail 0.729',3:'Step 2A softly scalloped ivory underskirt',6:'Step 2A crisp sixteen knife pleats / navy hull'}
def ass(x,k,w,d='f4'):
 a=np.empty(len(x)*w,d);x.foreach_get(k,a);return a.reshape(-1,w) if w>1 else a
def walk(g):
 for n in g.nodes:
  if n.bl_idname=='GeometryNodeImageTexture':yield n,g
  if n.bl_idname=='GeometryNodeGroup'and n.node_tree:yield from walk(n.node_tree)
def start():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--dir',required=True,type=Path);p.add_argument('--witness',action='store_true');a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);D=a.dir;D.mkdir(parents=True,exist_ok=True);S=Path(bpy.data.filepath);assert checksum(S)==NATIVE;s=bpy.context.scene;rows=json.loads(s['suzu_v8_multiclip_clock']);R={k:s.objects[n]for k,n in ROLES.items()};ats={};found={};mesh={};raw={}
 for k,o in R.items():
  m=o.data;g=[x.node_group for x in o.modifiers if x.type=='NODES'and x.show_viewport][-1];z=list(walk(g));local={}
  for n,v in z:
   im=n.inputs['Image'].default_value;assert im.colorspace_settings.name=='Non-Color'and im.packed_file and im.size[0]==1728 and n.interpolation=='Linear';b=im.packed_file.data;h=hashlib.sha256(b).hexdigest();x=n.outputs['Color'].links[0].to_node;y=x.outputs[0].links[0].to_node;assert(x.operation,y.operation)==('MULTIPLY','ADD');data={'lo':list(y.inputs[1].default_value),'span':list(x.inputs[1].default_value),'frames':im.size[1],'interpolation':n.interpolation};assert h not in local or data==local[h];local[h]=data;ats[h]=b
  assert set(local)=={x['source_atlas_sha256']for x in rows};assert not found or local==found;found=local
  v=m.vertices;corn=ass(m.loops,'vertex_index',1,'i4');sizes=ass(m.polygons,'loop_total',1,'i4');assert np.all(np.isin(sizes,[3,4]));assert sum(sizes)==len(corn) and np.all(ass(m.polygons,'use_smooth',1,'?'))
  dat={'corners':corn.tolist(),'face_vertex_counts':sizes.tolist(),'vertices':len(v)}
  if k in (1,2,6):
   x={n:ass(m.attributes['v8_cloth_'+n].data,'value',1,'i4').tolist()for n in ('column','segment','origin')};x['offset']=ass(m.attributes['v8_cloth_offset'].data,'vector',3).ravel().tolist();dat['anchor']=x
  mesh[str(k)]=dat
  if a.witness:
   # Research-only in-memory evaluation before rigid Hips transform. No save operation ever touches the source.
   for md in o.modifiers:
    if md.type=='ARMATURE':md.show_viewport=False
   raw[f'p{k}']=np.empty((1542,len(v),3),'<f4');raw[f'n{k}']=raw[f'p{k}'].copy()
 frames={};allc=0
 with (D/'textures.bin').open('wb')as g:
  for r in rows:
   sha=r['source_atlas_sha256'];b=ats[sha];m=found[sha];assert m['frames']==r['frames']+1;frames['Suzu V8 | '+r['id']]={**m,'sha256':sha,'jpeg':False,'offset':allc,'length':len(b),'cold_first':r['first']};g.write(b);allc+=len(b)
 data={'native_sha256':NATIVE,'glTf_native_change':['X','Z','-Y'],'codec':'rgb16png','frames':frames,'mesh':mesh,'byteLength':allc,'sha256':checksum(D/'textures.bin')};(D/'atlas.json').write_text(json.dumps(data,separators=(',',':'))+'\n');print('FROZEN BYTE-EXACT 10 PACKED PNG INPUTS',allc,data['sha256'],flush=True)
 if a.witness:
  for f in range(1,1543):
   s.frame_set(f);deps=bpy.context.evaluated_depsgraph_get()
   for k,o in R.items():
    me=o.evaluated_get(deps).data;raw[f'p{k}'][f-1]=ass(me.vertices,'co',3);raw[f'n{k}'][f-1]=ass(me.vertices,'normal',3)
   if f%330==0:print('COLD EXACT NATIVE PRE-SKIN',f,flush=True)
  np.savez(D/'actually_cold_prenormal_source.npz',**raw);print('DONE COLD READ',checksum(D/'actually_cold_prenormal_source.npz'),flush=True)
if __name__=='__main__':start()
