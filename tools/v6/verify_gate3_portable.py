"""Independently verify native Gate 3 face positions and shape targets after import."""
import bpy,sys
from pathlib import Path
from mathutils.kdtree import KDTree
def points(o):
 return {k.name:[o.matrix_world@v.co for v in k.data] for k in o.data.shape_keys.key_blocks}
def delta(a,b):
 t=KDTree(len(b))
 for i,v in enumerate(b):t.insert(v,i)
 t.balance();return max(t.find(v)[2] for v in a)
p=points(bpy.data.objects['Face'])
def gltface():
 return next(o for o in bpy.context.scene.objects if o.name.startswith('Face') and o.type=='MESH' and o.data.shape_keys)
target=Path(sys.argv[-1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(target))
q=points(gltface())
assert len(p)==58 and set(p)==set(q)
d=max(max(delta(p[k],q[k]),delta(q[k],p[k])) for k in p)
assert d<=.0000005,d
print('Gate 3 native/GLB Face 58 keys, max bidirectional difference (m)',d)
