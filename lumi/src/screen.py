"""Fast animated inter-part screening. Confirms pairs across transition frames,
records the first intersecting triangles for follow-up with Blender's BVH."""
from pathlib import Path
from time import perf_counter
import numpy as np,ctypes as c,os,bpy,json
root=Path(__file__).resolve().parents[1]
os.environ.pop('SHOTS',None)
exec((root/'src/draw.py').read_text())
lib2=c.CDLL(str(root/'cache/bounds.so'))
lib2.make.argtypes=[P,I,P];lib2.make.restype=I;lib2.refit.restype=None
lib2.overlaps.argtypes=[I,P,P];lib2.overlaps.restype=None
def match(x,expr):return any(x.obj.name.startswith(q) or x.obj.users_collection[0].name.startswith(q) for q in expr.split('|'))
rules='Wing:03|05|06|07|08|11;Tail:03|05|06|07|08|09;03:05|06|07|08;Face:06|08;Foundation:06|07|08|09;Skirt • tulip:Train • long|08|09;Skirt • tail:Train • long|Skirt • tulip;07:08;07:09;Lining:07|08;06:Sleeve;Eye window|Lash arch|Mouth:Face|Fringe|Temple;Sixfold • hairpin • fold:02|03;08:09;06:09;Knot • hem • fold|Knot • hem • seed:Skirt|Train|Appliqué;Sash • ribbon|Sash • tassel|Sash • short|Sash • chain|Sash • long|Sash • link|Sash • pendant|Sash • stud|Sash • hanging|Sash • pearl|Sash • small stone:Skirt|Train|Bodice;Knot • waist.L • fold|Knot • waist.R • fold:Skirt|Train|Sash • pleated|Sash • ribbon;Sash • ribbon:Sash • tassel|Sash • chain|Sash • link|Sash • pendant|Sash • long;Sash • pendant:Sash • tassel;Lining:09'
pairs=set()
def channel(o):return o.obj.name
def name(i):return model[i].obj.name
def add(i,j):pairs.add((min(i,j),max(i,j)))
for rule in os.getenv('FILTER',rules).split(';'):
 x,y=rule.split(':')
 A=[i for i,o in enumerate(model) if match(o,x)]
 B=[i for i,o in enumerate(model) if match(o,y)]
 for i in A:
  for j in B:
   if i!=j:add(i,j)
if os.getenv('SELF'):
 for i,o in enumerate(model):
  if match(o,os.environ['SELF']):add(i,i)
mids=sorted(set(k for ij in pairs for k in ij))
lookup={}
for i in mids:
 part=model[i]
 lookup[i]=lib2.make(ptr(part.v),len(part.ft),ptr(part.ft))
pairs=sorted(pairs)
tests=np.array([(lookup[i],lookup[j]) for i,j in pairs],dtype='i')
out=np.empty_like(tests)
print('TESTING',len(mids),'objects',len(pairs),'pairs',flush=True)
trace={};samples={}
def run(f):
 sc.frame_set(f);dg.update()
 for i in mids:
  p=model[i]
  m=p.obj.evaluated_get(dg).data
  m.vertices.foreach_get('co',p.v.ravel())
 lib2.refit();lib2.overlaps(len(tests),ptr(tests),ptr(out))
 for h in np.where(out[:,0]>=0)[0]:
  i,j=pairs[h]
  key=name(i)+' / '+name(j)
  trace.setdefault(key,[]).append(f)
  if key not in samples:
   samples[key]=[f]
   for k,it in zip((i,j),out[h]):
    part=model[k];ids=part.ft[it]
    m=part.obj.evaluated_get(dg).data
    position=part.v[ids].mean(0);v=m.vertices[int(ids[0])]
    w={part.obj.vertex_groups[g.group].name:round(g.weight,2) for g in v.groups}
    orig=part.obj.data
    pt=list(orig.vertices[int(ids[0])].co) if len(orig.vertices)==len(m.vertices) else []
    samples[key].append((position.round(1).tolist(),w,pt))
ranges=os.getenv('RANGE','1:337:1')
frames=[k for group in ranges.split(',') for k in (range(*(int(v) for v in group.split(':'))) if ':' in group else [int(group)])]
t0=perf_counter()
for j,f in enumerate(frames):
 run(f)
 if j%12==0:print('SCAN',f,round(perf_counter()-t0,2),'s',len(trace),'pairs',flush=True)
for k,ls in trace.items():print(k,len(ls),ls[:7],ls[-1])
report=os.getenv('REPORT','bvh')
(root/'qa'/(report+'.json')).write_text(json.dumps({'tested':len(pairs),'frames':frames,'rules':os.getenv('FILTER',rules),'self':os.getenv('SELF',''),'contacts':trace,'example':samples},ensure_ascii=False,indent=1))
print('scanned',len(frames),round(perf_counter()-t0,2),'s',flush=True)
