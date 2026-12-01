"""Write exact local jacket quaternions from the guarded Blender plan, leaving every original byte of original GLB buffers untouched."""
import argparse,json,hashlib,mmap,struct,copy,os
from pathlib import Path
import numpy as np
BASE='7c6e484e5c78afb5743b653b0b1917b51e3a7a92caf356688e82c0c579ae900a'
CLIPS=('01_Idle','02_EasterEgg_Cheer','03_EasterEgg_Bow','04_Walk','05_Walk_Stop','06_Walk_to_Run','07_Run','08_Run_to_Walk','09_Run_Stop')
HEM={f'J_Sec_Hair{a}_{b:02}'for a in (1,2)for b in range(5,9)}
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
class G:
 def __init__(self,x):
  self.f=Path(x).open('rb');self.m=mmap.mmap(self.f.fileno(),0,access=mmap.ACCESS_READ);magic,v,n,J,k=struct.unpack_from('<4sIIII',self.m);assert (magic,v,n,k)==(b'glTF',2,len(self.m),0x4e4f534a);self.j=json.loads(self.m[20:20+J]);self.b=28+J;self.n=int(self.j['buffers'][0]['byteLength']);assert 0<=len(self.m)-self.b-self.n<=3
 def arr(self,k):
  d=self.j['accessors'][k];v=self.j['bufferViews'][d['bufferView']];assert d['componentType']==5126 and d['type']in ('SCALAR','VEC4')and not d.get('sparse');n=1 if d['type']=='SCALAR' else 4
  return np.frombuffer(self.m,'<f4',count=n*d['count'],offset=self.b+v.get('byteOffset',0)+d.get('byteOffset',0)).reshape(d['count'],n)
 def bin(self):return memoryview(self.m)[self.b:self.b+self.n]
def relative_q(base,bq):
 a=np.asarray(base,np.float64);b=np.asarray(bq,np.float64);av=a[:3];aw=a[3];bw=b[:,0];bv=b[:,1:];t=(aw*bv + bw[:,None]*av +np.cross(av,bv));s=aw*bw-bv@av
 z=np.column_stack((t,s));dot=z@a;z[dot<0]*=-1
 return z.astype('f4')
def payload_g3(src,out,plan,proof):
 assert sha(src)==BASE and not out.exists();G0=G(src);j=copy.deepcopy(G0.j);plan=json.loads(plan.read_text());focus=plan['clip_controls'];assert focus and set(focus)<=set(CLIPS)and set(plan['bone_rest'])==HEM
 h={n['name']:i for i,n in enumerate(j['nodes'])};targets={h[n]:n for n in HEM};mine=bytearray();first_byte=G0.n+(-G0.n%4);rec={};pos={}
 def append(a):
  if a.tobytes() in pos:return pos[a.tobytes()]
  at=len(mine)+first_byte;mine.extend(a.tobytes());m=len(j['accessors']);view=len(j['bufferViews']);j['bufferViews'].append({'buffer':0,'byteOffset':at,'byteLength':a.nbytes});j['accessors'].append({'bufferView':view,'componentType':5126,'count':len(a),'type':'VEC4'});pos[a.tobytes()]=m;return m
 for B,A in zip(G0.j['animations'],j['animations'],strict=True):
  id=A['name'].split(' | ')[-1];
  if id not in focus:continue
  F=focus[id]['samples'];record={};tables={}
  for ch in A['channels']:
   t=ch['target'];nd=t['node'];k=t['path'];
   if nd not in targets or k!='rotation':continue
   name=targets[nd];s0=ch['sampler'];s=copy.copy(B['samplers'][s0]);tt=G0.arr(s['input']);assert np.array_equal(tt[:,0],np.arange(F,dtype='f8').__truediv__(30).astype('f4'))
   native=focus[id]['hem'][name]['states'];rest=np.asarray(j['nodes'][nd]['rotation'],'f4');assert np.array_equal(rest,np.asarray(plan['bone_rest'][name]['rest_local_native_XYZW'],'f4'))
   vals=relative_q(rest,native);o=append(vals);s['output']=o;ch['sampler']=len(A['samplers']);A['samplers'].append(s);record[name]={'source_rotation_accessor':B['samplers'][s0]['output'],'candidate_rotation_accessor':o,'n':F,'native_degrees_max':focus[id]['hem'][name]['after_actual_angle_degrees']}
  assert len(record)==8;rec[id]=record
 j['buffers'][0]['byteLength']=first_byte+len(mine);raw=json.dumps(j,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode();raw+=b' '*(-len(raw)%4);tmp=out.with_suffix('.partial')
 with tmp.open('wb')as f:
  f.write(struct.pack('<4sIIII',b'glTF',2,28+len(raw)+j['buffers'][0]['byteLength'],len(raw),0x4e4f534a));f.write(raw);f.write(struct.pack('<II',j['buffers'][0]['byteLength'],0x004e4942));f.write(G0.bin());f.write(bytes(first_byte-G0.n));f.write(mine)
 gr=G(tmp);assert gr.bin()[:G0.n]==G0.bin() and tmp.stat().st_size<35000000 and gr.j['accessors'][:len(G0.j['accessors'])]==G0.j['accessors'] and gr.j['bufferViews'][:len(G0.j['bufferViews'])]==G0.j['bufferViews']
 EX={'animations','buffers','accessors','bufferViews'};assert {k:v for k,v in G0.j.items()if k not in EX}=={k:v for k,v in gr.j.items()if k not in EX};changed=0
 for A,B in zip(G0.j['animations'],gr.j['animations'],strict=True):
  id=A['name'].split(' | ')[-1];
  if id not in focus:assert A==B;continue
  assert B['samplers'][:len(A['samplers'])]==A['samplers'];assert len(A['channels'])==len(B['channels']);
  for x,y in zip(A['channels'],B['channels'],strict=True):
   if x==y:continue
   assert x['target']==y['target']and y['target']['node']in targets and y['target']['path']=='rotation';z=targets[y['target']['node']];res=gr.arr(B['samplers'][y['sampler']]['output']);assert np.array_equal(res,relative_q(G0.j['nodes'][y['target']['node']]['rotation'],focus[id]['hem'][z]['states']));changed+=1
 assert changed==len(focus)*8;os.replace(tmp,out);d={'role':'surgical R36 jacket only','input_glb_sha256':BASE,'output_glb_sha256':sha(out),'bytes':out.stat().st_size,'from_hem_blender_sha256':plan['output_sha256'],'original_whole_bin_prefix_including_all_PNG_UV_shapes_and_original_channels_identical':True,'unchanged_all_10_clips_names_clocks':True,'unchanged_Dance_all_channels_and_sampler_json':True,'active_rotation_edits':changed,'copy_on_append_crossover_guard':True,'changes':rec};proof.write_text(json.dumps(d,indent=2)+'\n');print(d['bytes'],d['output_glb_sha256'],changed,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('output',type=Path);p.add_argument('--plan',type=Path,required=True);p.add_argument('--proof',type=Path,required=True);q=p.parse_args();payload_g3(q.source,q.output,q.plan,q.proof)
