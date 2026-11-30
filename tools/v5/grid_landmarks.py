"""Measure actual model anchors with the exact orthographic preview camera."""
import bpy,json
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
S=bpy.context.scene;c=bpy.data.cameras.new('V5 proof');c.type='ORTHO';c.ortho_scale=.490
cam=bpy.data.objects.new('V5 proof',c);S.collection.objects.link(cam)
cam.location=(0,2.996,1.465);cam.rotation_euler=(Vector((0,-.004,1.465))-cam.location).to_track_quat('-Z','Y').to_euler();S.render.resolution_x=640;S.render.resolution_y=760
F=S.objects['Face'];p=[F.matrix_world@v.co for v in F.data.vertices]
chin=min((v for v in p if abs(v.x)<.018 and v.y>.014),key=lambda v:v.z)
ls=[]
for o in S.objects:
 if o.type!='MESH' or not(o.name=='Hair' or o.name.startswith(('V5 dovetailed crown','V5 Fringe '))) or 'cold contour' in o.name:continue
 for v in o.data.vertices:
  q=o.matrix_world@v.co
  if abs(q.x)>.076:continue
  if o.name=='Hair' and any(o.vertex_groups[g.group].name.endswith('_17') and g.weight>.12 for g in v.groups):continue
  if q.z>1.624:continue
  ls.append(q)
upper=max(ls,key=lambda v:v.z)
bpy.context.view_layer.update()
cv=world_to_camera_view(S,cam,upper);ch=world_to_camera_view(S,cam,chin)
out={'crown_world':upper[:],'chin_world':chin[:],'crown_raw':(1-cv.y)*760,'chin_raw':(1-ch.y)*760,'center_raw':320}
json.dump(out,open('v5-landmarks.json','w'),indent=2);print(out)
