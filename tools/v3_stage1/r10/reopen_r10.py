import bpy,math
from pathlib import Path
p=Path(__file__).resolve().parent/'r10-submit/assets/suzu_v3_stage1.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(p))
s=bpy.context.scene
f=next(o for o in s.objects if o.type=='MESH' and o.data.shape_keys and len(o.data.shape_keys.key_blocks)==58)
r=next(o for o in s.objects if o.type=='ARMATURE' and len(o.data.bones)==154)
b=next(o for o in s.objects if o.type=='MESH' and o.name.startswith('Suzu · Body'))
dg=bpy.context.evaluated_depsgraph_get()
q=b.evaluated_get(dg)
ground=min((q.matrix_world@v.co).z for v in q.data.vertices)
crown=max((q.matrix_world@v.co).z for v in q.data.vertices)
assert abs(ground)<.005 and abs(crown-1.62)<.005
k=f.data.shape_keys.key_blocks
name=next(x.name for x in k if 'close' in x.name.lower() or 'blink' in x.name.lower())
k[name].value=1;bpy.context.view_layer.update();assert k[name].value==1
assert len({x.name for x in k})==58
print('COLD REOPEN PASS',len(k),len(r.data.bones),ground,crown,name)
