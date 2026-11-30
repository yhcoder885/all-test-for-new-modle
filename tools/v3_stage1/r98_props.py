"""Remount the original modeled crescent, sapphire and silk bow to the new side part."""
import bpy,os
from mathutils import Vector,Matrix
from pathlib import Path
d=Path(__file__).resolve().parent
s=bpy.context.scene;rig=s.objects['Suzu · Humanoid']
src=os.environ['SUZU_PHASEB_SOURCE']
with bpy.data.libraries.load(src,link=False) as (source,dest):
 assert 'SUZU_PHASE_B_PROPS' in source.collections
 dest.collections=['SUZU_PHASE_B_PROPS']
prop=dest.collections[0]
s.collection.children.link(prop);prop.name='SUZU · V3 remounted crescent star bow'
bpy.context.view_layer.update()
starts=[Vector((.1425,.0016,1.5373)),Vector((.101,-.0774,1.4977)),Vector((.142,.023,1.51))]
ends=[Vector((.105,-.006,1.564)),Vector((.076,-.076,1.524)),Vector((.112,.033,1.545))]
for o in list(prop.all_objects):
 tag=next((i for i,k in enumerate(('01','02','03')) if o.name.startswith(k)),None)
 if o.type!='MESH' or tag is None:
  bpy.data.objects.remove(o,do_unlink=True);continue
 w=o.matrix_world.copy()
 for v in o.data.vertices:
  q=w@v.co
  v.co=ends[tag]+(q-starts[tag])*.80
 o.parent=rig;o.parent_type='BONE';o.parent_bone='J_Bip_C_Head'
 bpy.context.view_layer.update();o.matrix_world=Matrix.Identity(4)
 o['suzu_stage_role']='prop'
assert len(prop.all_objects)==15
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(d/'r98_remounted.blend'),compress=True)
