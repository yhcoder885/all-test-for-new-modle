"""Round 21.5 contact fixes on the shaded, posed asset; no native face edit."""
import bpy,bmesh,math,sys
from pathlib import Path
S=bpy.context.scene;R=next(o for o in S.objects if o.type=='ARMATURE');body=S.objects['Body']
b=bmesh.new();b.from_mesh(body.data);drop=[]
for f in b.faces:
 p=f.calc_center_median()
 if 'Body_00_SKIN' not in body.data.materials[f.material_index].name:continue
 if (abs(p.x)>.125 and abs(p.x)<.506 and p.z>1.20) or (p.z<.098 and abs(p.x)>.034):drop.append(f)
bmesh.ops.delete(b,geom=drop,context='FACES');b.to_mesh(body.data);b.free()
for o in S.objects:
 if o.type!='MESH':continue
 if o.name.startswith('V5 closed shoulder gusset'):
  for v in o.data.vertices:
   q=v.co;u=math.exp(-((abs(q.x)-.110)/.039)**2)
   q.y=-.019+(q.y+.019)*(1+.14*u);q.z-=.0021*u
 if 'charcoal ankle' in o.name:
  for v in o.data.vertices:
   if v.co.z<.054:v.co.y+=.0035*math.exp(-((v.co.z-.033)/.022)**2)
 if o.name.startswith('Step 2A white raised neck'):
  for v in o.data.vertices:
   if v.co.z>1.31:v.co.z+=.0009;v.co.x*=.984
  # Real thin piping at the collar rim, visible in white-background preview.
  n=72;vv=[];ff=[]
  for j in range(n):
   a=math.tau*j/n
   for k in range(8):
    t=math.tau*k/8;r=.036+.00063*math.cos(t)
    vv.append((r*math.sin(a),-.016+(.052+.00063*math.cos(t))*math.cos(a),1.319+.00061*math.sin(t)))
  for j in range(n):
   for k in range(8):
    ff.append((j*8+k,j*8+(k+1)%8,((j+1)%n)*8+(k+1)%8,((j+1)%n)*8+k))
  me=bpy.data.meshes.new('V5 ivory collar warm seam');me.from_pydata(vv,[],ff);me.update()
  p=bpy.data.objects.new(me.name,me);S.collection.objects.link(p);c=bpy.data.materials.new('V5 warm collar rim');c.use_nodes=True
  no=c.node_tree.nodes;no.clear();a=no.new('ShaderNodeEmission');a.inputs[0].default_value=(.20,.145,.116,1);z=no.new('ShaderNodeOutputMaterial');c.node_tree.links.new(a.outputs[0],z.inputs[0]);me.materials.append(c)
  g=p.vertex_groups.new(name='J_Bip_C_Neck');g.add(list(range(len(vv))),1.,'REPLACE');m=p.modifiers.new('Native collar follow','ARMATURE');m.object=R
from mathutils import Quaternion
for side in ('L','R'):
 sg=-1 if side=='L' else 1
 for j,name in enumerate(('Thumb','Index','Middle','Ring','Little')):
  for i in (1,2,3):
   b=R.pose.bones.get(f'J_Bip_{side}_{name}{i}')
   if not b:continue
   b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion((0,0,1),sg*math.radians((4+j*2)*(1. if i<3 else .72)))
   if R.animation_data and R.animation_data.action:
    for n in (1,211,244,342):b.keyframe_insert('rotation_quaternion',frame=n,group=b.name)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/sys.argv[-1]),compress=True)
