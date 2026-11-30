"""Garment silhouette correction, with true exported inverted hulls."""
import bpy,bmesh,math
from pathlib import Path
from mathutils import Vector
S=bpy.context.scene
m=bpy.data.materials.new('Step 2A deep-indigo tailored outline');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear()
rgb=tuple((a/12.92 if a<.04045 else ((a+.055)/1.055)**2.4) for a in [18/255,23/255,43/255])+(1.,)
m['v5_hull_rgb']=rgb;m.use_backface_culling=True
out=N.new('ShaderNodeOutputMaterial');mix=N.new('ShaderNodeMixShader');g=N.new('ShaderNodeNewGeometry');t=N.new('ShaderNodeBsdfTransparent');e=N.new('ShaderNodeEmission');e.inputs[0].default_value=rgb
L.new(g.outputs['Backfacing'],mix.inputs[0]);L.new(e.outputs[0],mix.inputs[1]);L.new(t.outputs[0],mix.inputs[2]);L.new(mix.outputs[0],out.inputs[0])
for o in list(S.objects):
 if o.type!='MESH':continue
 n=o.name
 if n.startswith('Step 2A continuous tailored waist'):
  for v in o.data.vertices:
   if v.co.y<-.013:v.co.y=-.013+(v.co.y+.013)*.80
   elif v.co.y>.032 and v.co.z>1.011:
    v.co.y-=.015*min(1.,(v.co.z-1.011)/.021)
 if not n.startswith(('Step 2A fitted short academy jacket','Step 2A slim continuous sleeve','Step 2A crisp sixteen','Step 2A second skin over-knee')):continue
 me=o.data;me.update()
 def avg(p):
  if 'sleeve' in n:return Vector((0,p.y+.024,p.z-1.274))
  if 'patent leather' in n:return Vector((p.x-(.077 if p.x>=0 else -.077),p.y-.043,0))
  if 'over-knee' in n:return Vector((p.x-(.077 if p.x>=0 else -.077),p.y+.017,0))
  return Vector((p.x,p.y+.013,0))
 possible=[p.normal.dot(avg(p.center)) for p in me.polygons];v=sum(q>0 for q in possible)
 if v<len(possible)*.47:
  bb=bmesh.new();bb.from_mesh(me);bmesh.ops.reverse_faces(bb,faces=list(bb.faces));bb.to_mesh(me);bb.free();me.update()
 d=o.copy();d.data=o.data.copy();d.name=n+' / navy hull';S.collection.objects.link(d)
 bb=bmesh.new();bb.from_mesh(d.data)
 if 'fitted short' in n:
  # The waistband meets the curved hem here. Keep the real piping, not an overlapping hull.
  bmesh.ops.delete(bb,geom=[f for f in bb.faces if f.calc_center_median().z<1.092 and f.calc_center_median().y>.012],context='FACES')
 bb.normal_update()
 for k in bb.verts:
  if k.normal.length_squared>.1:k.co+=k.normal*.00068
 bmesh.ops.reverse_faces(bb,faces=list(bb.faces));bb.to_mesh(d.data);bb.free();d.data.materials.clear();d.data.materials.append(m)
 for q in d.data.polygons:q.material_index=0
# Native exposed-skin envelope: one hair-independent warm fine border.
skin=bpy.data.objects['Body'];d=skin.copy();d.data=skin.data.copy()
d.name='Step 2A exposed neck, hands and legs warm hull';S.collection.objects.link(d)
rose=m.copy();rose.name='Step 2A fine warm body outline'
def tolin(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
rose['v5_hull_rgb']=(tolin(110/255),tolin(66/255),tolin(66/255),1.)
for e0 in rose.node_tree.nodes:
 if e0.type=='EMISSION':e0.inputs[0].default_value=rose['v5_hull_rgb']
bb=bmesh.new();bb.from_mesh(d.data);bad=[]
for f0 in bb.faces:
 p=f0.calc_center_median();slot=skin.data.materials[f0.material_index].name
 keep='Body_00_SKIN' in slot and ((1.28<p.z<1.397 and abs(p.x)<.09) or (1.228<p.z<1.322 and abs(p.x)>.526) or (.556<p.z<.714 and .025<abs(p.x)<.143))
 if not keep:bad.append(f0)
bmesh.ops.delete(bb,geom=bad,context='FACES')
bb.normal_update()
for v in bb.verts:
 if v.normal.length_squared>.1:v.co+=v.normal*.00108
bmesh.ops.reverse_faces(bb,faces=list(bb.faces));bb.to_mesh(d.data);bb.free()
d.data.materials.clear();d.data.materials.append(rose)
for p in d.data.polygons:p.material_index=0
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'v5-step2a-lined.blend'),compress=True)
