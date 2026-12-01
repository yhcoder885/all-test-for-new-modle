from pathlib import Path
import bpy,hashlib,json,sys
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from render_v7_hero_turntable import fingerprint_model
p=Path(bpy.data.filepath); s=bpy.context.scene
s.frame_set(1); bpy.context.view_layer.update()
rig=bpy.data.objects['Armature']
deps=bpy.context.evaluated_depsgraph_get()
bones={}
for b in rig.pose.bones:
 bones[b.name]={'location':list(b.location),'rotation_mode':b.rotation_mode,'quaternion':list(b.matrix_basis.to_quaternion()),'scale':list(b.scale),
 'head':list(rig.matrix_world@b.head),'tail':list(rig.matrix_world@b.tail),'parent':b.parent.name if b.parent else None}
m={};coords=[]
for o in s.objects:
 if o.type=='MESH':
  ev=o.evaluated_get(deps); ww=[ev.matrix_world@Vector(v) for v in ev.bound_box]
  bb=[[min(p[i] for p in ww) for i in range(3)],[max(p[i] for p in ww) for i in range(3)]]
  m[o.name]={'aabb':bb,'verts':len(o.data.vertices),'render_hide':o.hide_render,'kind':o.type,
      'mats':[q.name for q in o.data.materials if q],'modifiers':[q.type for q in o.modifiers]}
  if not o.hide_render:coords.extend(ww)
w={k:list(v.location) for k,v in bpy.data.objects.items()if v.type in ('LIGHT','CAMERA')}
q=dict(model_hash=hashlib.sha256(p.read_bytes()).hexdigest(),blender=bpy.app.version_string,
 scene=s.name,engine=s.render.engine,v7_face_fingerprint=fingerprint_model(),armature_animation=rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None,
 rig_matrix=[list(row) for row in rig.matrix_world],bones=bones,visible_model_aabb=[[min(p[i] for p in coords) for i in range(3)],[max(p[i] for p in coords) for i in range(3)]],
 meshes=m,stage_objects=w,
 packed_count=sum(1 for im in bpy.data.images if im.packed_file),
 image_types={i.name:(list(i.size),bool(i.packed_file)) for i in bpy.data.images})
Path(sys.argv[-1]).write_text(json.dumps(q,indent=2)+'\n')
