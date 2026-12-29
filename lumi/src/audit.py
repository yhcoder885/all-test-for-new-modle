import bpy,bmesh,json,numpy as np,os
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
base=Path(__file__).resolve().parents[1]
sc=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
parts=[o for o in sc.objects if o.type=='MESH' and 'line' in o]
def model(o):return o.evaluated_get(dg).data
def bv(o):return BVHTree.FromObject(o,dg,deform=True)
def self_hits(b,faces):
 return [(i,j) for i,j in b.overlap(b) if i<j and not set(faces[i].vertices).intersection(faces[j].vertices)]
def audit():
 data={'negative':{},'self_overlap':{},'loose':{},'nonmanifold':{},'degenerate':{},'no_uv':[],'influences':0,'err':0,'weights':[],'total':[0,0,0]}
 for o in parts:
  m=o.data;n=o.name;bm=bmesh.new();bm.from_mesh(m)
  data['total'][0]+=len(m.vertices);data['total'][1]+=len(m.polygons);data['total'][2]+=sum(len(f.vertices)==4 for f in m.polygons)
  for k,c in [('nonmanifold',sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)),('degenerate',sum(f.calc_area()<1e-8 for f in bm.faces)),('loose',sum(not v.link_faces for v in bm.verts))]:
   if c:data[k][n]=c
  vol=bm.calc_volume(signed=True)
  if vol<0:data['negative'][n]=vol
  bm.free()
  if not m.uv_layers:data['no_uv'].append(n)
  data['influences']=max(data['influences'],max(len(v.groups) for v in m.vertices))
  err=max(abs(sum(g.weight for g in v.groups)-1) for v in m.vertices)
  data['err']=max(err,data['err'])
  if err>1e-5:data['weights'].append(n)
  hits=self_hits(bv(o),model(o).polygons)
  if hits:data['self_overlap'][n]=[len(hits),hits[:2]]
 print('AUDIT',data,flush=True)
 (base/'qa'/'geometry.json').write_text(json.dumps(data,indent=1,ensure_ascii=False))
def check(A,B,collections=None):
 groupA=[o for o in parts if o.name.startswith(A)]
 groupB=[o for o in parts if o.name.startswith(B) and (not collections or o.users_collection[0].name[:2] in collections)]
 hits={};trees={}
 def tree(o):
  if o not in trees:trees[o]=bv(o)
  return trees[o]
 for a in groupA:
  for b in groupB:
   if a==b or (b.name+' / '+a.name) in hits:continue
   h=tree(a).overlap(tree(b))
   if h:hits[a.name+' / '+b.name]=len(h)
 return hits
if not os.getenv('SKIP_AUDIT'):
 audit()
 pin=check(('Sixfold','Pin'),'',('03','02'))
 print('CLASP',pin,flush=True)
 print('KNOT',check('Sixfold','Sixfold'),flush=True)
 print('EYES',check(('Eye window','Lash'),('Face','Fringe','Temple','Cheek')),flush=True)
 (base/'qa'/'clasp.json').write_text(json.dumps(pin,ensure_ascii=False,indent=1))
