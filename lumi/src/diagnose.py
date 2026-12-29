import bpy,bmesh,os,sys,collections
from pathlib import Path
d=Path(__file__).resolve().parent
os.environ['SKIP_AUDIT']='1'
exec((d/'audit.py').read_text())
def center(f):return tuple(round(x,1) for x in f.center)
def inspect(o):
 for m in [o.data,model(o)]:
  faces=m.polygons;b=BVHTree.FromPolygons([v.co[:] for v in m.vertices],[p.vertices[:] for p in faces])
  h=self_hits(b,faces)
  if not h:continue
  print(o.name,len(h),'self')
  for k,(i,j) in enumerate(h):
   if k>28:break
   print(i,j,center(faces[i]),center(faces[j]))
for o in parts:
 if o.name.startswith(os.getenv('WHAT','Foundation')):inspect(o)
