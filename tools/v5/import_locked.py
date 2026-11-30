import bpy,hashlib,struct,os,json
from pathlib import Path
D=Path.cwd()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(D/'source-alice.glb'))
s=bpy.context.scene
for o in s.objects:
 if o.type=='MESH':
  v=[o.matrix_world@p.co for p in o.data.vertices];print(o.name,len(v),'bounds',[(min(p[i] for p in v),max(p[i] for p in v)) for i in range(3)],'keys',len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0,'mats',[(m.name,m.surface_render_method) for m in o.data.materials])
 if o.type=='ARMATURE':print(o.name,len(o.data.bones),[(b.name,tuple(b.head_local)) for b in o.data.bones if b.name in ('J_Bip_C_Neck','J_Bip_C_Head')])
bdata=bpy.data.objects['Face'].data.shape_keys.key_blocks
x=hashlib.sha256()
for k in bdata:
 x.update(k.name.encode())
 for v in k.data:x.update(struct.pack('<fff',*v.co))
(D/'lock.json').write_text(json.dumps({'sha256':x.hexdigest(),'keys':len(bdata),'verts':len(bdata[0].data)},indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'alice-pristine.blend'),compress=True)
