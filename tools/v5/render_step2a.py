"""Orthographic dress check, natural rest pose, plus evaluated shoulder measurement."""
import bpy,math,sys,os,json
from pathlib import Path
from mathutils import Vector,Quaternion
D=Path.cwd();S=bpy.context.scene;rig=next(o for o in S.objects if o.type=='ARMATURE')
for side in ('L','R'):
 b=rig.pose.bones[f'J_Bip_{side}_UpperArm'];p=b.head.copy()
 q=Quaternion((0,1,0),math.radians(72 if p.x>=0 else -72))@b.matrix.to_quaternion()
 m=q.to_matrix().to_4x4();m.translation=p;b.matrix=m
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get();edge=[]
for o in S.objects:
 if not o.name.startswith(('Step 2A fitted short academy','Step 2A slim continuous sleeve')):continue
 a=o.evaluated_get(deps)
 edge.extend((a.matrix_world@p.co).x for p in a.data.vertices if 1.225<(a.matrix_world@p.co).z<1.307)
json.dump({'shoulder_max_m':max(edge)-min(edge),'measurement_z_m':[1.225,1.307],'collar_gap_m':1.3503458499908447-1.318},open('step2a-measurements.json','w'),indent=2)
S.render.engine='CYCLES';S.cycles.samples=int(os.getenv('SAMPLES','22'));S.cycles.use_denoising=False;S.cycles.transparent_max_bounces=48;S.cycles.max_bounces=4
S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.view_settings.look='None'
w=bpy.data.worlds.new('V5 neutral dress check');w.use_nodes=True;S.world=w
w.node_tree.nodes['Background'].inputs[0].default_value=(.47,.51,.62,1);w.node_tree.nodes['Background'].inputs[1].default_value=.77
for j,(xyz,watts,size) in enumerate([((-1.25,2.55,3.15),150,2.8),((1.3,1.8,1.52),65,2.35),((1,-1.5,2.4),93,2.1)]):
 d=bpy.data.lights.new('V5 dress softbox '+str(j),'AREA');d.energy=watts;d.size=size
 o=bpy.data.objects.new(d.name,d);S.collection.objects.link(o);o.location=xyz;o.rotation_euler=(Vector((0,0,.98))-o.location).to_track_quat('-Z','Y').to_euler()
c=bpy.data.cameras.new('V5 whole-body ortho');c.type='ORTHO';cam=bpy.data.objects.new(c.name,c);S.collection.objects.link(cam);S.camera=cam
O=D/'dress-renders';O.mkdir(exist_ok=True)
def shot(n,a,scale=1.78,height=.826):
 t=Vector((0,0,height));r=math.radians(a);cam.location=t+Vector((-math.sin(r),math.cos(r),0))*3
 cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();c.ortho_scale=scale
 S.render.resolution_x,S.render.resolution_y=610,1000
 S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath=str(O/(n+'.png'))
 bpy.ops.render.render(write_still=True)
if sys.argv[-1]=='front':shot('front',0)
else:
 for n,a in [('front',0),('angle',35),('side',90),('back',180)]:shot(n,a)
