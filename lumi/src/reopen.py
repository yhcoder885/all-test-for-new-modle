"""Inspect saved Pose Assets, timing and packed artwork in a fresh Blender.
Optionally compare the full evaluated geometry to an earlier file."""
import bpy,os,numpy as np,json,hashlib,time
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def snapshot(file,check=False):
 bpy.ops.wm.open_mainfile(filepath=str(root/file))
 scene=bpy.context.scene;d=bpy.data;view=bpy.context.view_layer
 rig=next(q for q in scene.objects if q.type=='ARMATURE')
 active=rig.animation_data.action if rig.animation_data else None
 dg=bpy.context.evaluated_depsgraph_get()
 objects=sorted((o for o in scene.objects if o.type=='MESH' and not o.hide_render and 'line' in o),key=lambda o:o.name)
 frames=[1,52,85,168,169,212,243,294,336,337] if active else [1]
 data={}
 def fingerprint(f):
  scene.frame_set(f)
  sha=hashlib.sha256()
  for o in objects:
   vs=o.evaluated_get(dg).data.vertices
   xyz=np.empty(len(vs)*3,'f')
   vs.foreach_get('co',xyz)
   sha.update(xyz.tobytes())
  return sha.hexdigest()
 for f in frames:data[str(f)]=fingerprint(f)
 print('geometry',Path(file).name,data['1'],len(objects),flush=True)
 if not check:return data
 assets=sorted((act for act in d.actions if act.asset_data),key=lambda act:act.name)
 assert len(assets)==8 and all(len(a.fcurves)==12 for a in assets)
 assert next(im for im in d.images if im.name.startswith('A •')).packed_file
 assert d.texts.get('00 • 使用说明')
 assert not [o for o in objects if 'ArtUV' in o.data.attributes and o.data.color_attributes.active_color.name!='Pearl • Solid']
 di={'objects':len(objects),'key_frames':data,'poses':[],'main':active.name if active else None,'clips':[]}
 for asset in assets:
  pv=asset.preview
  valid=bool(pv and tuple(pv.image_size)==(128,128) and len(set(pv.image_pixels[:]))>100)
  print('POSE',asset.name,valid,flush=True)
  assert valid
  di['poses'].append(asset.name)
  if active is None:
   rig.animation_data_create();rig.animation_data.action=asset;scene.frame_set(1)
   ctrl=rig.evaluated_get(dg).pose.bones['Face']
   for c in asset.fcurves:
    assert abs(float(ctrl[c.data_path.split('["')[-1][:-2]])-c.evaluate(1))<1e-5
 if active:
  for offset,label in [(0,'Pearl 01'),(168,'Pearl 02')]:
   clip=next(a for a in d.actions if a.name.startswith(label))
   rig.animation_data.action=clip
   diff=0.
   for curve in active.fcurves:
    fc=clip.fcurves.find(curve.data_path,index=curve.array_index)
    diff=max(diff,max(abs(fc.evaluate(i)-curve.evaluate(i+offset)) for i in range(1,170)))
   print('CLIP',clip.name,len(clip.fcurves),diff,flush=True)
   assert diff<2.e-5
   samples={}
   for f in (1,75,168,169):
    if str(f+offset) in data:samples[str(f)]=fingerprint(f)==data[str(f+offset)]
   print(samples,flush=True)
   di['clips'].append(dict(name=clip.name,channels=len(clip.fcurves),max_curve_error=diff,exact_vertex_hashes=samples))
 return di
allchecks={}
for name in ('Rig','Pearl'):
 path_old='cache/Rig.blend' if name=='Rig' else 'output/Pearl.blend'
 path_new=os.environ.get(name.upper()+'_TEST','cache/'+name+'Plus.blend')
 prior=snapshot(path_old) if not os.getenv('ONLY_NEW') else None
 final=snapshot(path_new,True)
 if prior:
  final['match_before_asset_library']=prior==final['key_frames']
  assert final['match_before_asset_library']
 allchecks[name]=final
(root/'qa/reopen.json').write_text(json.dumps(allchecks,ensure_ascii=False,indent=1))
print('REOPEN OK')
