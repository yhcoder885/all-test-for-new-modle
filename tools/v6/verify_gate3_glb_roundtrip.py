"""Verify the exact final portable expression mesh before publishing."""
import bpy,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import gate3_eye_visibility as g
p,out=sys.argv[sys.argv.index('--')+1:]
import hashlib
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path(p).resolve()))
scene=bpy.context.scene
f=next(o for o in scene.objects if o.type=='MESH' and o.data.shape_keys and any('EyeIris' in m.name for m in o.data.materials))
existing=bpy.data.objects.get('Face')
if existing is not None and existing!=f:existing.name='Original GLB Face container'
f.name='Face'
assert bpy.data.objects['Face']==f and f.type=='MESH'
g.set_expression(bpy,{})
shapes=list(f.data.shape_keys.key_blocks)
r={'source_GLB_sha256':hashlib.sha256(Path(p).read_bytes()).hexdigest(),'shape_key_count':len(shapes),'original_key_names':[s.name for s in shapes],'closures':{},'packed_images_2K':[im.name for im in bpy.data.images if tuple(im.size)==(2048,2048) and im.packed_file]}
assert len(shapes)==58
obj,mesh,roles,coords=g.slots_and_data(bpy)
try: maps=g.alpha_maps(mesh,roles)
finally:obj.to_mesh_clear()
for k in ['Fcl_EYE_Close','Fcl_EYE_Joy']:
 g.set_expression(bpy,{k:1.0})
 aa=g.sample_eye_visibility(bpy,[-75,-55,-35,-18,0,18,35,55,75],maps,pitch=.00025)
 x=sum(v['first_opaque_surfaces'].get('EyeIris',0)for v in aa.values())
 y=sum(v['first_opaque_surfaces'].get('EyeWhite',0)for v in aa.values())
 r['closures'][k]={'visible_iris_rays':x,'visible_sclera_rays':y}
 print('PORTABLE_CLOSE',k,x,y,flush=True)
Path(out).write_text(json.dumps(r,indent=2)+'\n')
assert all(not(m['visible_iris_rays'] or m['visible_sclera_rays']) for m in r['closures'].values())
