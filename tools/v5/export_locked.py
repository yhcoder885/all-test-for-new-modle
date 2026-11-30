"""Export portable GLB with bound hair and controlled culling on actual ink meshes."""
import bpy,os,struct,hashlib,json
from pathlib import Path
D=Path.cwd();F=bpy.data.objects['Face'];expected=json.load(open('lock.json'))['sha256']
def digest(f):
 h=hashlib.sha256()
 for k in f.data.shape_keys.key_blocks:
  h.update(k.name.encode())
  for v in k.data:h.update(struct.pack('<fff',*v.co))
 return h.hexdigest()
assert digest(F)==expected
for m in bpy.data.materials:
 if 'v5_hull_rgb' not in m:continue
 col=tuple(m['v5_hull_rgb']);N=m.node_tree.nodes;N.clear()
 x=N.new('ShaderNodeEmission');x.inputs[0].default_value=col
 y=N.new('ShaderNodeOutputMaterial');m.node_tree.links.new(x.outputs[0],y.inputs[0]);m.use_backface_culling=True
bpy.ops.export_scene.gltf(filepath=str(D/os.getenv('SUZU_GLB','step1-native.glb')),export_format='GLB',export_skins=True,export_morph=True,export_morph_normal=False,export_animations=os.getenv("SUZU_MOTION")=="1",export_animation_mode="SCENE",export_extras=True,export_cameras=False,export_lights=False)
assert digest(F)==expected
print('FACE native coordinates unchanged during export',expected,flush=True)
