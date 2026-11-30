import bpy
from pathlib import Path
p=Path(__file__).resolve().parent
for name in ('Suzu · Face','Suzu · Body'):
 o=bpy.data.objects[name]
 for f in o.data.polygons:f.use_smooth=True
 o.data.normals_split_custom_set([(0,0,0)]*len(o.data.loops))
 o.data.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'r98_body_clean.blend'),compress=True)
