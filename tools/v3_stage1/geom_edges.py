import bpy
from pathlib import Path
from mathutils import Matrix
p=Path(__file__).resolve().parent
s=bpy.context.scene
src=next(o for o in s.objects if 'continuous silk crown' in o.name)
rig=s.objects['Suzu · Humanoid']
m=bpy.data.materials.new('V3 hair · fine iris-violet edge')
m.diffuse_color=(.105,.100,.213,1.);m.use_nodes=True
b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=m.diffuse_color;b.inputs['Roughness'].default_value=.85
b.inputs['Emission Color'].default_value=m.diffuse_color;b.inputs['Emission Strength'].default_value=.30
me=src.data;w=224
def edge_range(n,l):
 c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.resolution_u=1;c.bevel_depth=.00022;c.bevel_resolution=2
 spl=c.splines.new('POLY');spl.points.add(len(l)-1)
 for p,i in zip(spl.points,l):
  q=src.matrix_world@me.vertices[len(me.vertices)-w+i].co
  p.co=(*q,1.)
 c.materials.append(m)
 o=bpy.data.objects.new(n,c);src.users_collection[0].objects.link(o)
 o.parent=rig;o.parent_type='BONE';o.parent_bone='J_Bip_C_Head'
 bpy.context.view_layer.update();o.matrix_world=Matrix.Identity(4)
 o['suzu_stage_role']='fine hairline mesh'
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
edge_range('R98 · hairline contour in three dimensions',list(range(56,169)))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'r98_geometric_ink.blend'),compress=True)
