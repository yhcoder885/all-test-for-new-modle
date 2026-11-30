import bpy, math
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
out=Path(__file__).resolve().parent
s.render.engine='CYCLES';s.cycles.samples=84;s.cycles.use_denoising=False
s.render.resolution_x=660;s.render.resolution_y=690;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=-.49
for o in s.objects:
 if o.type=='LIGHT':o.hide_render=True
s.world=bpy.data.worlds.new('Lilac studio')
s.world.use_nodes=True
b=s.world.node_tree.nodes.get('Background');b.inputs[0].default_value=(.125,.149,.206,1);b.inputs[1].default_value=.65
t=Vector((0,-.011,1.507))
for name,pos,power,size,color in [('key',(-.7,-2,2.6),100,2,(1,.90,.86)),('fill',(.8,-1.5,1.2),49,2,(.86,.91,1)),('rim',(.1,1.3,2.2),66,1.7,(.91,.95,1))]:
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.size=size;d.color=color
 o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler()
cd=bpy.data.cameras.new('Stage 1 close-up');cd.type='ORTHO';cd.ortho_scale=.340
c=bpy.data.objects.new(cd.name,cd);s.collection.objects.link(c);s.camera=c
for name,az,el in [('front',0,0),('3q',35,4),('side',90,0),('right',-90,0),('back',180,0),('top',41,58)]:
 a,e=math.radians(az),math.radians(el)
 c.location=t+3*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
 c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(out/f'face-{name}.png');bpy.ops.render.render(write_still=True)
