"""Check the exact editable hash and bidirectional GLB shape-key coordinate agreement."""
import bpy,os,sys,struct,hashlib,json
from pathlib import Path
from mathutils.kdtree import KDTree
D=Path.cwd();source=bpy.data.objects['Face']
def points(o):
 return {k.name:[o.matrix_world@v.co for v in k.data] for k in o.data.shape_keys.key_blocks}
native=points(source)
def hashkeys(f):
 h=hashlib.sha256()
 for k in f.data.shape_keys.key_blocks:
  h.update(k.name.encode())
  for v in k.data:h.update(struct.pack('<fff',*v.co))
 return h.hexdigest()
assert hashkeys(source)==json.load(open(D/'lock.json'))['sha256']
if sys.argv[-1]=='blend':
 for im in bpy.data.images:
  if im.source=='FILE' and im.users:assert im.packed_file,im.name
 print('V5 LOCK PASSED BLEND',len(native),len(next(iter(native.values()))),flush=True)
else:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(D/os.getenv('SUZU_GLB','step1-native.glb')))
 obj=bpy.data.objects['Face'];obj=obj if obj.type=='MESH' else next(o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Face (merged)') and o.data.shape_keys);copy=points(obj)
 assert set(native)==set(copy),(len(native),len(copy))
 def diff(xs,ys):
  k=KDTree(len(ys))
  for i,v in enumerate(ys):k.insert(v,i)
  k.balance()
  return max(k.find(v)[2] for v in xs)
 magn=max(max(diff(native[name],copy[name]),diff(copy[name],native[name])) for name in native)
 assert magn<=.0005,magn
 print('V5 LOCK PASSED GLB max bidirectional per-key delta (m)',magn,flush=True)
