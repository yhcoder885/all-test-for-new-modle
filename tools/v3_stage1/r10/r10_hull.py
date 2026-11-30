"""Back-facing expanded geometry for cold-indigo hair lines and warm facial contours."""
import bpy,math,bmesh
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parent
s=bpy.context.scene;rig=s.objects['Suzu · Humanoid']
C=bpy.data.collections.new('SUZU · Inverted outline surfaces');s.collection.children.link(C)
def rgb(hex):
 a=[int(hex[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(b/12.92 if b<.04045 else ((b+.055)/1.055)**2.4 for b in a)+(1.,)
def mat(name,color,edge):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.use_backface_culling=True;c=rgb(color);m.diffuse_color=c;m['glb_outline_rgb']=c
 n=m.node_tree.nodes;n.clear();l=m.node_tree.links
 o=n.new('ShaderNodeOutputMaterial')
 e=n.new('ShaderNodeEmission');e.inputs['Color'].default_value=c;e.inputs['Strength'].default_value=.90
 t=n.new('ShaderNodeBsdfTransparent')
 g=n.new('ShaderNodeNewGeometry');lp=n.new('ShaderNodeLightPath')
 facing=n.new('ShaderNodeMath');facing.operation='SUBTRACT';facing.inputs[0].default_value=1;l.new(g.outputs['Backfacing'],facing.inputs[1])
 dot=n.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';l.new(g.outputs['True Normal'],dot.inputs[0]);l.new(g.outputs['Incoming'],dot.inputs[1])
 ab=n.new('ShaderNodeMath');ab.operation='ABSOLUTE';l.new(dot.outputs['Value'],ab.inputs[0])
 lim=n.new('ShaderNodeMath');lim.operation='LESS_THAN';lim.inputs[1].default_value=edge;l.new(ab.outputs[0],lim.inputs[0])
 k=n.new('ShaderNodeMath');k.operation='MULTIPLY';l.new(lim.outputs[0],k.inputs[0]);l.new(lp.outputs['Is Camera Ray'],k.inputs[1])
 a=n.new('ShaderNodeMath');a.operation='MULTIPLY';l.new(facing.outputs[0],a.inputs[0]);l.new(k.outputs[0],a.inputs[1])
 mix=n.new('ShaderNodeMixShader');l.new(a.outputs[0],mix.inputs[0]);l.new(t.outputs[0],mix.inputs[1]);l.new(e.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],o.inputs[0])
 return m
hair=mat('R10 · Cold indigo inverted hull','5B587E',.25)
skin=mat('R10 · Warm brown inverted hull','7B504C',.23)
def hull(o,m,offset,face=False):
 coords=[o.matrix_world@v.co for v in o.data.vertices]
 idcs=[]
 for f in o.data.polygons:
  if face and (' • skin • ' not in o.data.materials[f.material_index].name or abs(f.center.x)<.023 and f.center.z>1.421): continue
  idcs.append(tuple(f.vertices))
 if not idcs:return
 me=bpy.data.meshes.new(o.name+' / expanded outline');me.from_pydata(coords,[],idcs);me.update()
 bm=bmesh.new();bm.from_mesh(me)
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.normal_update()
 if not face and bm.calc_volume(signed=True)<0:
  bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.normal_update()
 for v in bm.verts:v.co+=v.normal*offset
 bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 temp=bpy.data.objects.new(me.name,me);C.objects.link(temp);me.materials.append(m)
 w=temp.matrix_world.copy();temp.parent=rig;temp.parent_type='BONE';temp.parent_bone='J_Bip_C_Head';bpy.context.view_layer.update();temp.matrix_world=w
 temp['suzu_outline']='inverted hull'
for o in list(s.objects):
 if o.name=='Suzu · Face':hull(o,skin,.00050,True)
 elif o.get('suzu_stage_role')=='hair' and not any(x in o.name for x in ('recessed','OUT','Air ')):
  hull(o,hair,.00047)
assert len(C.objects)>12
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'r10_hull_probe.blend'),compress=True)
print('actual inverted-hull count',len(C.objects))
