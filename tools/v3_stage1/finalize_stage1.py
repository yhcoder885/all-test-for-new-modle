import bpy, json, math
from pathlib import Path
p=Path(__file__).resolve().parent
out=p/'submit/assets'
s=bpy.context.scene
f=s.objects['Suzu · Face'];rig=s.objects['Suzu · Humanoid']
keys=f.data.shape_keys.key_blocks
for k in keys[1:]:k.value=0
assert len(keys)==58 and len(rig.data.bones)==154
assert sum(o.get('suzu_stage_role')=='prop' for o in s.objects)==15
s['stage']='V3 Stage 1 formal review candidate'
s['art_source']='Round 9.8 locked body; continuous hair surface, native texture and head-bound accessory mesh'
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'suzu_v3_stage1.blend'),compress=True)
fp=out/'suzu_v3_stage1.glb'
bpy.ops.export_scene.gltf(filepath=str(fp),export_format='GLB',export_texcoords=True,export_normals=True,export_extras=True,export_animations=False,export_morph=True,export_morph_normal=True,export_skins=True)
b=fp.read_bytes();assert b[:4]==b'glTF' and int.from_bytes(b[8:12],'little')==len(b)
g=json.loads(b[20:20+int.from_bytes(b[12:16],'little')])
k=next(m['extras']['targetNames'] for m in g['meshes'] if m.get('extras',{}).get('targetNames'))
assert k==[a.name for a in keys[1:]] and len(g['skins'][0]['joints'])==154
assert all('bufferView' in a for a in g['images'])
assert any('hairline contour in three dimensions' in x.get('name','') for x in g['nodes'])
print('VERIFY_FINAL_STAGE1',len(k),len(g['images']),len(g['meshes']),len(b))
