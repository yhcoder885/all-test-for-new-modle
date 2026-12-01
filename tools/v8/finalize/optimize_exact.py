"""Byte-preserving core-GLB factoring for the signed Gate2 asset; no interpolation, quantization or cloth rebake."""
import argparse,collections,hashlib,itertools,json,mmap,os,shutil,struct,tempfile
from pathlib import Path
import numpy as np
SRC='ed21e932bc54ef7e275df3ea59d913d133f10d0430aad32f6fadf70b023813ca'
NATIVE='f3805d1fd7c4ed46255a0da37e745f6d875947eae7cfe967c6411a004c177efb'
T={5121:np.dtype('u1'),5123:np.dtype('<u2'),5125:np.dtype('<u4'),5126:np.dtype('<f4')};D={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
BASE={'translation':[0,0,0],'rotation':[0,0,0,1],'scale':[1,1,1]}
def checksum(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
class GLB:
 def __init__(self,p):
  self.f=Path(p).open('rb');self.m=mmap.mmap(self.f.fileno(),0,access=mmap.ACCESS_READ)
  magic,version,n,z,tag=struct.unpack_from('<4sIIII',self.m)
  assert (magic,version,n,tag)==(b'glTF',2,len(self.m),0x4e4f534a)
  self.j=json.loads(self.m[20:20+z]);self.b=28+z
  assert struct.unpack_from('<II',self.m,20+z)==(len(self.m)-self.b,0x004e4942)
  assert set(self.j.get('extensionsUsed',[]))<={'KHR_materials_unlit','KHR_materials_specular'}
 def bv(self,i):
  v=self.j['bufferViews'][i];assert v['buffer']==0 and 'extensions'not in v;return v
 def block(self,i):
  v=self.bv(i);z=self.b+v.get('byteOffset',0);return memoryview(self.m)[z:z+v['byteLength']]
 def raw(self,i):
  a=self.j['accessors'][i];v=self.bv(a['bufferView']);stride=T[a['componentType']].itemsize*D[a['type']]
  if 'sparse'in a or v.get('byteStride',stride)!=stride or any(x in a for x in ('extensions','name')):raise ValueError('requires tightly packed audited schema')
  z=self.b+v.get('byteOffset',0)+a.get('byteOffset',0);return memoryview(self.m)[z:z+a['count']*stride]
 def arr(self,i):return np.frombuffer(self.raw(i),dtype=T[self.j['accessors'][i]['componentType']])
 def metadata(self,i):return {k:v for k,v in self.j['accessors'][i].items()if k not in ('bufferView','byteOffset')}
def invariant(raw):
 if raw.ndim!=2 or not len(raw):raise ValueError('tightly packed (keys, components) required')
 u=raw.view(f'u{raw.dtype.itemsize}');return bool(np.all(u==u[0])),raw[0]
def redundant_track(rows,base,path,protected,normalized=False):
 if protected or path not in ('weights','rotation','translation','scale') or base is None:return False
 q,x=invariant(rows)
 if not q:return False
 val=x.astype('<f8')/(np.iinfo(rows.dtype).max if normalized else 1)
 return np.array_equal(val.view('u8'),np.asarray(base,dtype='<f8').view('u8'))
def default(j,n,path):
 if path in BASE:return None if 'matrix'in n else n.get(path,BASE[path])
 m=j['meshes'][n['mesh']];return n.get('weights',m.get('weights',[0]*len(m['primitives'][0].get('targets',[]))))
def is_safe_clip_track(n,p):return p!='weights' or 'V8CanonicalLayerIndex' in n.get('extras',{})
def channels(j,a):return {(o['target']['node'],o['target']['path']):a['samplers'][o['sampler']]for o in a['channels']}
def save_glb(j,pools,out,temp):
 bins=j['bufferViews'];length=0
 for p in pools.values():
  stream,v=p;length+=(4-length%4)%4;v['byteOffset']=length;v['byteLength']=stream.tell();length+=v['byteLength'];stream.seek(0)
 j['buffers']=[{'byteLength':length}];head=json.dumps(j,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode();head+=b' '*(-len(head)%4)
 with temp.open('wb')as f:
  f.write(struct.pack('<4sIIII',b'glTF',2,28+len(head)+length+(-length%4),len(head),0x4e4f534a));f.write(head);f.write(struct.pack('<II',length+(-length%4),0x004e4942))
  for stream,v in pools.values():
   f.write(b'\0'*(-((f.tell()-len(head)-28))%4));assert f.tell()-len(head)-28==v['byteOffset'];shutil.copyfileobj(stream,f,4*1024*1024)
  f.write(b'\0'*(-length%4))
 return len(head),length

def optimize(src,out,scratch):
 old=GLB(src);j=old.j;d={k:v for k,v in j.items()if k not in ('accessors','bufferViews','buffers')};d['accessors']=[];d['bufferViews']=[];stats=collections.Counter();used={};reserved={};bvused={};pools={};file=None
 # No second large scratch BIN. The pools are memory-backed, and the file is streamed out once.
 from io import BytesIO
 def place(raw,role,stride=0,alone=False):
  key=(role,stride)if not alone else (role,len(pools));p=pools.get(key)
  if p is None:
   iv=len(d['bufferViews']);v={'buffer':0}
   if role=='vertices':v.update(target=34962,byteStride=stride)
   if role=='indices':v['target']=34963
   d['bufferViews'].append(v);reserved[key]=iv;p=pools[key]=(BytesIO(),v)
  stream,_=p;stream.write(b'\0'*(-stream.tell()%4));off=stream.tell();stream.write(raw);return reserved[key],off
 def put(i,role,raw=None,meta=None):
  if raw is None and (i,role) in used:return used[i,role]
  explicit=raw is not None
  if raw is None and 'sparse' in old.j['accessors'][i]:
   a=old.j['accessors'][i]; assert 'bufferView' not in a and 'byteOffset' not in a
   spec=old.metadata(i);sp=dict(spec['sparse']);spec['sparse']=sp
   for k in ('indices','values'):
    sub=sp[k]; orig=sub['bufferView']; by=old.block(orig); sig=('sparse_'+k,0,hashlib.sha256(by).digest())
    if sig not in bvused:bvused[sig]=place(by,'sparse_'+k)
    v,o=bvused[sig];sp[k]={**sub,'bufferView':v,'byteOffset':o+sub.get('byteOffset',0)}
   idx=len(d['accessors']);d['accessors'].append(spec);used[i,role]=idx;return idx
  if raw is None:raw=old.raw(i)
  if meta is None:meta=old.metadata(i)
  st=T[meta['componentType']].itemsize*D[meta['type']];sig=hashlib.sha256(raw).digest();spec=json.dumps(meta,sort_keys=True,separators=(',',':'));key=(role,st if role=='vertices'else 0,sig)
  if key not in bvused:bvused[key]=place(raw,role,st if role=='vertices'else 0)
  else:stats['duplicate_payload_bytes_avoided']+=len(raw)
  if (key,spec) not in access:
   v,o=bvused[key];idx=len(d['accessors']);d['accessors'].append(dict(meta,bufferView=v,**({'byteOffset':o}if o else {})));access[key,spec]=idx
  idx=access[key,spec]
  if not explicit:used[i,role]=idx
  return idx
 access={};d['animations']=[];detail=[]
 for aa in j['animations']:
  an=dict(aa,channels=[],samplers=[]);d['animations'].append(an);ss={};counts=collections.Counter();rows_for_clip=[]
  for c in aa['channels']:
   t=c['target'];p=t['path'];s=aa['samplers'][c['sampler']];n=j['nodes'][t['node']];a,b=s['input'],s['output'];inter=s.get('interpolation','LINEAR');assert inter in ('LINEAR','STEP')
   x=old.arr(b).reshape(len(old.arr(a)),-1);norm=old.j['accessors'][b].get('normalized',False);fixed,v=invariant(x);keep=not is_safe_clip_track(n,p)or 'Hips'in n['name'] and p=='translation'
   stng=f'{p}_';counts[stng+'old']+=1
   if redundant_track(x,default(j,n,p),p,keep,norm):counts[stng+'removed_exact_effective_default']+=1;continue
   if fixed and len(x)>2:
    tk=np.array([old.arr(a)[0],old.arr(a)[-1]],'<f4');bm=old.metadata(b);am=old.metadata(a);am.update(count=2,min=[float(tk[0])],max=[float(tk[-1])]);bm['count']=2*len(x[0])//D[bm['type']];bo=put(b,'anim',np.repeat(x[:1],2,axis=0).tobytes(),bm);ao=put(a,'anim',tk.tobytes(),am);counts[stng+'preserved_constant_as_two_endpoints']+=1
   else:ao,bo=put(a,'anim'),put(b,'anim')
   key=(ao,bo,inter)
   if key not in ss:ss[key]=len(an['samplers']);an['samplers'].append(dict(s,input=ao,output=bo))
   an['channels'].append(dict(c,sampler=ss[key]));counts[stng+'left']+=1
  counts['unique_time_axes_left']=len({s['input']for s in an['samplers']});stats.update(counts);detail.append(dict(id=an['name'],stats=dict(counts)))
 d['meshes']=[dict(mesh,primitives=[])for mesh in j['meshes']]
 for mesh,srcm in zip(d['meshes'],j['meshes']):
  for p in srcm['primitives']:
   q={**p,'attributes':{k:put(v,'vertices')for k,v in p['attributes'].items()}}
   if 'indices'in p:q['indices']=put(p['indices'],'indices')
   if 'targets'in p:q['targets']=[{k:put(v,'vertices')for k,v in att.items()}for att in p['targets']]
   mesh['primitives'].append(q)
 d['skins']=[{**x,'inverseBindMatrices':put(x['inverseBindMatrices'],'skin')}for x in j['skins']]
 for i,x in enumerate(j['images']):
  b,_=place(old.block(x['bufferView']),'image',alone=True);assert _==0
  if i==0:d['images']=[]
  d['images'].append(dict(x,bufferView=b))
 tem=out.with_suffix('.partial');J,B=save_glb(d,pools,out,tem);pools.clear();report=verify(old,GLB(tem));assert report['verified_all_original_numerical_track_phases_and_semantic_geometry'];os.replace(tem,out)
 return dict(before=src.stat().st_size,after=out.stat().st_size,glb_sha256=checksum(out),input_buffer_views=len(j['bufferViews']),buffer_views=len(d['bufferViews']),input_accessors=len(j['accessors']),accessors=len(d['accessors']),json_bytes=J,bin_bytes=B,clipped_or_requantized=False,counts=dict(stats),details=detail,comparison=report)

def verify(S,C):
 sj,cj=S.j,C.j;fixed={'animations','meshes','skins','images','accessors','bufferViews','buffers'};assert {k:v for k,v in sj.items()if k not in fixed}=={k:v for k,v in cj.items()if k not in fixed};byte_sum=0;pc=0
 memo=set()
 def bits(i,j):
  nonlocal byte_sum
  if (i,j)not in memo:
   ma,mb=S.metadata(i),C.metadata(j)
   if 'sparse'in ma:
    assert {k:v for k,v in ma.items()if k!='sparse'}=={k:v for k,v in mb.items()if k!='sparse'};x,y=ma['sparse'],mb['sparse'];n=x['count'];assert y['count']==n
    for k,stride in [('indices',T[x['indices']['componentType']].itemsize),('values',T[ma['componentType']].itemsize*D[ma['type']])]:
     a0,b0=x[k],y[k];assert a0.get('componentType')==b0.get('componentType');o0,o1=a0.get('byteOffset',0),b0.get('byteOffset',0);assert S.block(a0['bufferView'])[o0:o0+n*stride]==C.block(b0['bufferView'])[o1:o1+n*stride];byte_sum+=n*stride
   else:
    a,b=S.raw(i),C.raw(j);assert ma==mb and a==b,(i,j);byte_sum+=len(a)
   memo.add((i,j))
 for a,b in zip(sj['images'],cj['images'],strict=True):assert {k:v for k,v in a.items()if k!='bufferView'}=={k:v for k,v in b.items()if k!='bufferView'} and S.block(a['bufferView'])==C.block(b['bufferView'])
 for a,b in zip(sj['skins'],cj['skins'],strict=True):
  assert {k:v for k,v in a.items()if k!='inverseBindMatrices'}=={k:v for k,v in b.items()if k!='inverseBindMatrices'};bits(a['inverseBindMatrices'],b['inverseBindMatrices'])
 for s,c in zip(sj['meshes'],cj['meshes'],strict=True):
  assert {k:v for k,v in s.items()if k!='primitives'}=={k:v for k,v in c.items()if k!='primitives'}
  for x,y in zip(s['primitives'],c['primitives'],strict=True):
   pc+=1;omit={'attributes','indices','targets'};assert {k:v for k,v in x.items()if k not in omit}=={k:v for k,v in y.items()if k not in omit}
   if 'indices'in x:bits(x['indices'],y['indices'])
   for ta,tb in zip([x['attributes']]+x.get('targets',[]),[y['attributes']]+y.get('targets',[]),strict=True):
    assert ta.keys()==tb.keys()
    for k in ta:bits(ta[k],tb[k])
 samples=collections.Counter();protected=set()
 for aa,bb in zip(sj['animations'],cj['animations'],strict=True):
  assert aa['name']==bb['name'];a,b=channels(sj,aa),channels(cj,bb);assert set(b)<=set(a);t0=max(float(S.arr(x['input'])[-1])for x in a.values());t1=max(float(C.arr(x['input'])[-1])for x in b.values());assert t0==t1
  for (i,p),x in a.items():
   nd=sj['nodes'][i];vv=nd['name'];morph= p=='weights'and not is_safe_clip_track(nd,p); y=b.get((i,p));at=S.arr(x['input']);raw=S.arr(x['output']).reshape(len(at),-1);s_norm=S.metadata(x['output']).get('normalized',False);samples[p]+=len(raw);samples['numeric_scalar_components']+=raw.size
   if morph:
    assert y is not None;protected.add(vv)
   if y is None:
    assert redundant_track(raw,default(sj,nd,p),p,morph,s_norm), (nd['name'],p);continue
   assert x.get('interpolation','LINEAR')==y.get('interpolation','LINEAR')
   if raw.size==len(C.arr(y['output'])):bits(x['input'],y['input']);bits(x['output'],y['output']);continue
   ctime=C.arr(y['input']);craw=C.arr(y['output']).reshape(len(ctime),-1);assert len(ctime)==2 and ctime[0]==at[0]and ctime[-1]==at[-1] and invariant(raw)[0]and np.repeat(raw[:1],2,axis=0).tobytes()==craw.tobytes()
 assert len(protected)==11
 return dict(verified_all_original_numerical_track_phases_and_semantic_geometry=True,all_animation_clock_samples=dict(samples),sampled_geometry_primitives=pc,unique_data_bytes_compared=byte_sum,protected_face_PSD_named_groups=sorted(protected),Face_target_names=next(sj['meshes'][n['mesh']]['extras']['targetNames']for n in sj['nodes']if n.get('name')=='Face'),byte_exact_indexed_vertices_and_normals=True,images_unchanged=True)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('src',type=Path);p.add_argument('out',type=Path);p.add_argument('--report',type=Path,required=True);p.add_argument('--native',type=Path);p.add_argument('--native-out',type=Path);a=p.parse_args();assert a.out!=a.src and not a.out.exists() and checksum(a.src)==SRC
 if a.native:
  assert a.native_out and not a.native_out.exists() and checksum(a.native)==NATIVE;nn=a.native_out.with_suffix('.partial');shutil.copyfile(a.native,nn);assert checksum(nn)==NATIVE;os.replace(nn,a.native_out)
 r=optimize(a.src,a.out,None);a.report.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(a.out,r['after'],r['glb_sha256'],flush=True)
if __name__=='__main__':main()
