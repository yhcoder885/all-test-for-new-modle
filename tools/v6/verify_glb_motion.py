import collections,hashlib,json,re,struct,sys
from pathlib import Path
def read(p):
 b=Path(p).read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);raw=b[28+n:];return j,raw
def data(j,raw,i):
 a=j['accessors'][i];size={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]*{5120:1,5121:1,5122:2,5123:2,5125:4,5126:4}[a['componentType']]
 assert a.get('sparse') is None, a
 v=j['bufferViews'][a['bufferView']];start=v.get('byteOffset',0)+a.get('byteOffset',0)
 stride=v.get('byteStride',size);n=a['count']
 return (a['count'],a['type'],a['componentType'],hashlib.sha256(b''.join(raw[start+k*stride:start+k*stride+size] for k in range(n))).hexdigest())
def exact_anim(p):
 j,b=read(p);h={}
 for a in j['animations']:
  for ch in a['channels']:
   sm=a['samplers'][ch['sampler']];t=ch['target'];name=(j['nodes'][t['node']]['name'],t['path'])
   assert name not in h,name
   h[name]=(sm.get('interpolation','LINEAR'),data(j,b,sm['input']),data(j,b,sm['output']))
 return h
if __name__=='__main__':
 a,b=map(exact_anim,sys.argv[1:]);same=[n for n in a if a[n]==b.get(n)]
 print('num channels',len(a),len(b),'unique sets?',set(a)==set(b),'exact same',len(same))
 uns=[(n,a[n],b.get(n)) for n in a if n not in same]
 print('differences',len(uns)); print(*uns[:5],sep='\n')
 assert len(same)==len(a)==len(b)
