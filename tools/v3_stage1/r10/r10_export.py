import bpy,json
from pathlib import Path
d=Path(__file__).resolve().parent
out=d/'r10-submit/assets'
s=bpy.context.scene
f=s.objects['Suzu · Face'];r=s.objects['Suzu · Humanoid']
keys=f.data.shape_keys.key_blocks
for k in keys[1:]:k.value=0
assert len(keys)==58 and len(r.data.bones)==154
s.render.engine='CYCLES';s.cycles.transparent_max_bounces=80
s['stage']='V3 Stage 1 Round 10 revision'
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'suzu_v3_stage1.blend'),compress=True)
for m in list(bpy.data.materials):
 if 'glb_outline_rgb' in m:
  col=tuple(m['glb_outline_rgb']);n=m.node_tree.nodes;n.clear()
  o=n.new('ShaderNodeOutputMaterial');e=n.new('ShaderNodeEmission');e.inputs[0].default_value=col
  m.node_tree.links.new(e.outputs[0],o.inputs[0]);m.use_backface_culling=True
 elif m.get('suzu_hair_style')=='NPR' or m.name=='R10 · low-gloss silver backing':
  n=m.node_tree.nodes
  old=next(x for x in n if x.type=='TEX_IMAGE' and x.image and 'directional silk paint' in x.label.lower())
  im=old.image;n.clear();l=m.node_tree.links
  p=n.new('ShaderNodeBsdfPrincipled');p.inputs['Roughness'].default_value=.78;p.inputs['Specular IOR Level'].default_value=.15
  tx=n.new('ShaderNodeTexImage');tx.image=im
  uv=n.new('ShaderNodeUVMap');uv.uv_map='HairUV';l.new(uv.outputs['UV'],tx.inputs['Vector'])
  l.new(tx.outputs[0],p.inputs['Base Color']);l.new(tx.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.12
  o=n.new('ShaderNodeOutputMaterial');l.new(p.outputs[0],o.inputs['Surface'])
# Portable GLB LOD: outline positions remain head-bound; reduce long ribbons
# and subpixel inverted hull topology only, never the body or expression mesh.
for obj in s.objects:
 if obj.type!='MESH':continue
 if obj.get('suzu_outline'):
  opt=obj.modifiers.new('Outline LOD (GLB only)','DECIMATE');opt.ratio=.20
 elif obj.get('suzu_stage_role')=='hair' and len(obj.data.polygons)>2200:
  opt=obj.modifiers.new('Silk LOD (GLB only)','DECIMATE');opt.ratio=.76
for obj in s.objects:
 if obj.type!='MESH':continue
 opt=next((m for m in obj.modifiers if 'LOD (GLB only)' in m.name),None)
 if opt:
  bpy.context.view_layer.objects.active=obj
  bpy.ops.object.modifier_apply(modifier=opt.name)
fp=out/'suzu_v3_stage1.glb'
bpy.ops.export_scene.gltf(filepath=str(fp),export_format='GLB',export_texcoords=True,export_normals=True,export_morph=True,export_morph_normal=False,export_apply=False,export_skins=True,export_extras=True,export_animations=False)
b=fp.read_bytes();assert b[:4]==b'glTF' and len(b)==int.from_bytes(b[8:12],'little')
j=json.loads(b[20:20+int.from_bytes(b[12:16],'little')]);nk=next(x['extras']['targetNames'] for x in j['meshes'] if x.get('extras',{}).get('targetNames'))
assert nk==[k.name for k in keys[1:]]
materials=[m for m in j['materials'] if 'inverted hull' in m['name']]
assert len(materials)==2 and all(not m.get('doubleSided',False) for m in materials)
assert len(j['skins'][0]['joints'])==154
assert all('bufferView' in p for p in j['images'])
print('R10 GLB verified',len(nk),len(j['images']),len(materials),len(b))
