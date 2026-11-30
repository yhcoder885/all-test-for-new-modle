"""Actual orthographic Step 1 renders, no geometry deformation."""
import bpy,math,sys,os
from pathlib import Path
from mathutils import Vector,Quaternion
from bpy_extras.object_utils import world_to_camera_view
D=Path.cwd();S=bpy.context.scene
S.render.engine='CYCLES';S.cycles.samples=int(os.getenv('SAMPLES','22'));S.cycles.use_denoising=False
S.cycles.transparent_max_bounces=48;S.cycles.max_bounces=6;S.cycles.adaptive_threshold=.04
S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.view_settings.look='None'
w=bpy.data.worlds.new('V5 neutral studio');w.use_nodes=True;S.world=w
w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.53,.62,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
def light(n,p,e,sz):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.size=sz;o=bpy.data.objects.new(n,d);S.collection.objects.link(o);o.location=p
 o.rotation_euler=(Vector((0,0,1.46))-o.location).to_track_quat('-Z','Y').to_euler()
light('V5 soft mirror',(-2.,-3.,3.3),160,2.5)
light('V5 ambient pack',(1.4,1.9,2.4),65,2.1)
c=bpy.data.cameras.new('V5 comparison');c.type='ORTHO';camera=bpy.data.objects.new(c.name,c);S.collection.objects.link(camera);S.camera=camera
f=S.objects['Face'];keys=f.data.shape_keys.key_blocks
# The head inspection does not need the original inspection T-pose below the neckline.
rig=next(o for o in S.objects if o.type=='ARMATURE')
for side in ('L','R'):
 b=rig.pose.bones[f'J_Bip_{side}_UpperArm']
 p=b.head.copy();m=(Quaternion((0,1,0),math.radians(62 if p.x>=0 else -62))@b.matrix.to_quaternion()).to_matrix().to_4x4();m.translation=p;b.matrix=m
bpy.context.view_layer.update()
out=D/'renders';out.mkdir(exist_ok=True)
def shot(name,az,scale=.475,center=1.465):
 a=math.radians(az);t=Vector((0,-.004,center));camera.location=t+Vector((-math.sin(a),math.cos(a),0))*3
 camera.rotation_euler=(t-camera.location).to_track_quat('-Z','Y').to_euler();c.ortho_scale=scale
 S.render.resolution_x=640;S.render.resolution_y=760;S.render.resolution_percentage=100
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
 S.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
a=sys.argv[-1]
if a=='wip':shot('palette-front',0);shot('palette-angle',31)
elif a=='views':
 for name,az in [('front',0),('angle',33),('side',90),('back',180)]:shot(name,az,.490)
elif a=='expr':
 vals=[{'MTH_Fun':.55,'MTH_Up':.28,'EYE_Fun':.13},
       {'MTH_Joy':.75,'EYE_Fun':.42,'BRW_Joy':.31},
       {'MTH_Fun':.70,'EYE_Joy':.88,'EYE_Close':.15},
       {'MTH_O':.68,'EYE_Surprised':.45,'BRW_Surprised':.28}]
 for i,d in enumerate(vals):
  for k in keys:k.value=d.get(k.name.split('Fcl_')[-1],0)
  bpy.context.view_layer.update();shot('expr-'+str(i),13)
