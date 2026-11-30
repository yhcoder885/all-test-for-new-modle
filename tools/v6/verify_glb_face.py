"""Compare all native Face point clouds after independent GLB imports."""
import bpy,sys
from pathlib import Path
from mathutils.kdtree import KDTree

def extract(file):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(Path(file).resolve()))
    f=next(o for o in bpy.context.scene.objects
           if o.name.startswith('Face') and o.type=='MESH' and o.data.shape_keys)
    return {k.name:[f.matrix_world @ v.co for v in k.data]
            for k in f.data.shape_keys.key_blocks}

def distance(a,b):
    tree=KDTree(len(b))
    for i,v in enumerate(b):
        tree.insert(v,i)
    tree.balance()
    return max(tree.find(v)[2] for v in a)

a,b=map(extract,sys.argv[sys.argv.index('--')+1:])
assert len(a)==58 and set(a)==set(b),(len(a),len(b))
limit=.0000005
s=max(max(distance(a[k],b[k]),distance(b[k],a[k])) for k in a)
assert s<=limit,s
print('V6 GLB Face maximum bidirectional distance from signed V5 (m):',s)
