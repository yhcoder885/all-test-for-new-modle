"""Apply cosmetic textures only. Face mesh and every shape-key coordinate are locked."""
import bpy,hashlib,struct,json,os
from pathlib import Path
D=Path.cwd();P=D/'palette';S=bpy.context.scene;face=S.objects['Face']
def face_hash(o):
 h=hashlib.sha256()
 for k in o.data.shape_keys.key_blocks:
  h.update(k.name.encode())
  for v in k.data:h.update(struct.pack('<fff',*v.co))
 return h.hexdigest()
baseline=json.load(open(D/'lock.json'));assert baseline['verts']==4167 and baseline['keys']==58
assert face_hash(face)==baseline['sha256']
mapping={'EyeIris':1,'Face_00_SKIN':3,'FaceBrow':5,'FaceEyelash':6,'FaceEyeline':7,'HairBack_00':9,'Hair_00_HAIR':15}
for m in bpy.data.materials:
 for role,n in mapping.items():
  if role not in m.name or not m.use_nodes:continue
  t=next((t for t in m.node_tree.nodes if t.type=='TEX_IMAGE' and t.image),None)
  assert t is not None,m.name
  src=bpy.data.images.load(str(P/f'{n:02}.png'),check_existing=True);src.pack();t.image=src
assert face_hash(face)==baseline['sha256']
face['v5_locked_face_sha256']=baseline['sha256']
face['v5_source']='Alice.Chan.Uniform.ver.1.0.2.vrm (yuna0x0, CC BY-SA 4.0)'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(D/'v5-palette.blend'),compress=True)
print('FACE EXACT',face_hash(face),flush=True)
