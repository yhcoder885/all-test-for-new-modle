"""List measured triangle contacts, with object, side and position. Keep
designed attachments visible in the report; they matter to fitting too."""
import bpy,bmesh,os,sys,collections
from pathlib import Path
d=Path(__file__).resolve().parent
os.environ['SKIP_AUDIT']='1'
exec((d/'audit.py').read_text())
def select(obj,word):
 return word=='' or word[0]=='!' and not select(obj,word[1:]) or any(obj.name.startswith(k) or obj.users_collection[0].name.startswith(k) for k in word.split('|'))
def pos(m,ids):
 return np.stack([m.polygons[i].center[:] for i in ids])
def bbox(A):
 x0,y0,z0=A.min(0);x1,y1,z1=A.max(0)
 return [float(round(k,1)) for k in [x0,x1,y0,y1,z0,z1]]
def fmt(x):
 return ' '.join('%g/%g'%(i,j) for i,j in zip(x[::2],x[1::2]))
def cross(rules):
 cache={};results={};boxes={}
 def get(o):
  if o not in cache:cache[o]=bv(o)
  return cache[o]
 def box(o):
  if o not in boxes:
   pts=np.array(o.evaluated_get(dg).bound_box);boxes[o]=np.stack([pts.min(0),pts.max(0)])
  return boxes[o]
 for expr in rules:
  x,y=expr.split(':')
  A=[o for o in parts if select(o,x)];B=[o for o in parts if select(o,y)]
  for a in A:
   for b in B:
    if a==b or (b.name+' / '+a.name) in results:continue
    limits=box(a);test=box(b)
    if (limits[0]>test[1]).any() or (test[0]>limits[1]).any():continue
    hits=get(a).overlap(get(b))
    if not hits:continue
    ids=sorted(set(i for i,j in hits))
    P=pos(model(a),ids);bounds=bbox(P)
    key=a.name+' / '+b.name
    if key in results:continue
    results[key]={'pairs':len(hits),'limits':bounds,'sample':hits[0]}
    print('%-72s %6d  %s'%(key,len(hits),fmt(bounds)))
 return results
default_rules='Foundation:!02|03|04;Lining:07|08;03:05|06|07|08|09|10|11;06:10|11;07:08|09|10|11;08:10|11;09:10|11;10:11'
track={}
for fr in os.getenv('FRAMES','1').split(','):
 print('POSE',fr,flush=True)
 sc.frame_set(int(fr));track[fr]=cross(os.getenv('CROSS',default_rules).split(';'))
file=os.getenv('REPORT','contacts')
(base/'qa'/(file+'.json')).write_text(json.dumps(track,ensure_ascii=False,indent=1))
