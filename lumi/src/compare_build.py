"""Compare two Blender files in one process, mesh by mesh and key by key.
Run with REBUILT=... bash compare-build. No source file is written."""
from pathlib import Path
import os,bpy,hashlib,numpy as np,json
root=Path(__file__).resolve().parents[1]
original=os.getenv('ORIGINAL','output/Pearl.blend')
replica=os.environ['REBUILT']
report=os.getenv('STATS','qa/recovery.json')
samples=(1,52,85,168,169,212,243,294,336,337)
def collect(path,first):
 bpy.ops.wm.open_mainfile(filepath=str(Path(path).absolute()))
 scene=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
 arm=next(o for o in scene.objects if o.type=='ARMATURE')
 action=arm.animation_data.action
 curves={}
 for c in action.fcurves:
  name=(c.data_path,c.array_index)
  assert name not in curves
  curves[name]=np.array([c.evaluate(f) for f in range(1,338)],'f')
 blocks=sorted((o for o in scene.objects if o.type=='MESH' and 'line' in o and not o.hide_render),key=lambda o:o.name)
 geom=[]
 for f in samples:
  scene.frame_set(f);vs=[];starts=[]
  for o in blocks:
   m=o.evaluated_get(dg).data
   a=np.empty((len(m.vertices),3),'f')
   m.vertices.foreach_get('co',a.ravel())
   vs.append(a);starts.append(len(a))
  frame=np.concatenate(vs)
  if first:geom.append(frame)
  else:
   dist=np.linalg.norm(frame-ref[f],axis=1)
   hi=int(np.argmax(dist));idx=int(np.searchsorted(np.cumsum(starts),hi,side='right'))
   mask=dist>1.e-5
   r=dict(max_mm=float(dist.max()),rms_mm=float(np.mean(dist**2)**.5),over_1e_neg5mm=int(mask.sum()),peak_mesh=blocks[idx].name if dist[hi]>0 else None)
   result['frames'][f]=r
   print('RECOVERY',f,r,flush=True)
 return curves,dict(zip(samples,geom))
result={'frames':{}}
old,ref=collect(original,True)
new,_=collect(replica,False)
assert set(old)==set(new)
errs=[(float(abs(old[n]-new[n]).max()),n) for n in old]
errs.sort(reverse=True)
result.update({'channels':len(new),'changed':sum(e>0 for e,n in errs),'curve_max':errs[0][0],'peak_curves':[(str(k),e) for e,k in errs[:12] if e]})
print('CURVES',result['changed'],errs[:3],flush=True)
(root/report).write_text(json.dumps(result,ensure_ascii=False,indent=1))
