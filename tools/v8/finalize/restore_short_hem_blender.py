"""R36 surgery: restore the native short-tailored-hem default, never re-solve/alter any hair, cloth-atlas or other animation."""
import bpy,sys,argparse,hashlib,json,os
from pathlib import Path
import numpy as np
BLEND='f3805d1fd7c4ed46255a0da37e745f6d875947eae7cfe967c6411a004c177efb'
CLIPS=('01_Idle','02_EasterEgg_Cheer','03_EasterEgg_Bow','04_Walk','05_Walk_Stop','06_Walk_to_Run','07_Run','08_Run_to_Walk','09_Run_Stop')
HEM={f'J_Sec_Hair{a}_{b:02}'for a in (1,2)for b in range(5,9)}
PATHS={f'pose.bones["{n}"].rotation_quaternion':n for n in HEM}
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def signature(fc):
 h=hashlib.sha256(); points=fc.keyframe_points;h.update((fc.data_path+str(fc.array_index)+'|'+fc.extrapolation).encode());
 for k in ('co','handle_left','handle_right'):
  x=np.empty(len(points)*2,'f4');points.foreach_get(k,x);h.update(x.tobytes())
 h.update(str([(p.interpolation,p.easing,p.handle_left_type,p.handle_right_type)for p in points]).encode());return h.hexdigest()
def owns(s,r):
 out={'Armature':r};out.update({o.name:o.data.shape_keys for o in s.objects if o.type=='MESH'and o.data.shape_keys});return out

def run():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True,type=Path);p.add_argument('--plan',required=True,type=Path);p.add_argument('--control',type=Path,help='optional measured local hem quaternion by frame for exact same GLB/native bake');p.add_argument('--only',nargs='*',choices=CLIPS);q=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert sha(bpy.data.filepath)==BLEND and not q.output.exists();s=bpy.context.scene;r=s.objects['Armature'];data=json.loads(s['suzu_v8_multiclip_clock']);tracks={t.name:t.strips[0].action for t in r.animation_data.nla_tracks};assert set(tracks)=={'Dance_20s',*CLIPS}
 clips=q.only if q.only else CLIPS;reference={}
 for n in sorted(HEM):
  b=r.data.bones[n];pr=b.parent;assert pr.name==('J_Bip_C_Spine'if n.startswith('J_Sec_Hair1')else n.replace('Hair2','Hair1')) and r.pose.bones[n].rotation_mode=='QUATERNION';basis=(pr.matrix_local.inverted()@b.matrix_local);reference[n]={'rest_local_native_XYZW':list(basis.to_quaternion()[:][1:])+[basis.to_quaternion().w],'parent':pr.name};
 ctrl=json.loads(q.control.read_text()) if q.control else None
 before={};allowed=set();after={};existing=[]
 for o,z in owns(s,r).items():
  for t in z.animation_data.nla_tracks:
   for st in t.strips:
    a=st.action
    for fc in a.fcurves:
     u=(o,t.name,a.name,fc.data_path,fc.array_index);assert u not in before
     before[u]=signature(fc);existing.append((u,fc))
     if o=='Armature'and t.name in clips and fc.data_path in PATHS:allowed.add(u)
 result={'old_blender_sha256':BLEND,'clip_controls':{},'scope':'Only the 8 lower jacket auxiliary skin bones, quaternion curves; 9 motion clips. Original locked native rest.' ,'bone_rest':reference}
 for st in data:
  id=st['id'];first=st['first'];F=st['frames']+1
  if id not in clips:continue
  a=tracks[id];states={n:np.tile([1.,0.,0.,0.],(F,1)).astype('f4') for n in HEM};nsc=0;entries={};original={n:np.empty((F,4),'f4')for n in HEM}
  if ctrl:
   for n in HEM:
    v=np.asarray(ctrl[id][n],dtype='f4');assert v.shape==(F,4) and np.max(abs(np.linalg.norm(v,axis=1)-1))<1e-5 and np.min(abs(v[:,0]))>=np.cos(np.deg2rad(15/2));states[n]=v
  for fc in a.fcurves:
   if fc.data_path not in PATHS:continue
   n=PATHS[fc.data_path];ix=fc.array_index;assert len(fc.keyframe_points)==F and 0<=ix<4 and all(p.interpolation=='LINEAR'for p in fc.keyframe_points);k=fc.keyframe_points
   tmp=np.empty((F,2),'f4');k.foreach_get('co',tmp.ravel());assert np.array_equal(tmp[:,0],np.arange(1,F+1));original[n][:,ix]=tmp[:,1];x0=tmp[:,0].copy();tmp[:,1]=states[n][:,ix];k.foreach_set('co',tmp.ravel());assert np.array_equal(tmp[:,0],x0)
   for handle in ('handle_left','handle_right'):
    k.foreach_get(handle,tmp.ravel());tmp[:,1]=states[n][:,ix];k.foreach_set(handle,tmp.ravel())
   fc.update();nsc+=1
  assert nsc==32
  for n,ar in original.items():
   def angle(Q):return 2*np.degrees(np.arccos(np.clip(np.abs(Q[:,0].astype('f8'))/np.linalg.norm(Q.astype('f8'),axis=1),0,1)))
   entries[n]=dict(before_actual_angle_degrees=float(np.max(angle(ar))),after_actual_angle_degrees=float(np.max(angle(states[n]))),states=states[n].tolist())
  result['clip_controls'][id]={'samples':F,'start':first,'endpoint':st['endpoint'],'hem':entries}
 after={u:signature(fc)for u,fc in existing};assert set(before)==set(after) and {u for u,x in before.items()if x!=after[u]}<=allowed;result['protected_fcurves_exact']=len(before)-len(allowed);result['permitted_fcurves']=len(allowed);assert len(allowed)==32*len(clips);result['actually_changed_fcurves']=sum(before[u]!=after[u]for u in allowed)
 result['protected_original_fc_sha256']=hashlib.sha256(repr(sorted((u,v)for u,v in before.items()if u not in allowed)).encode()).hexdigest();result['atlas_native_original_packed_images']={img.name:hashlib.sha256(img.packed_file.data).hexdigest()for img in bpy.data.images if img.packed_file}
 temp=q.output.with_name(q.output.stem+'.part.blend');q.output.parent.mkdir(parents=True,exist_ok=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True);assert temp.stat().st_size<35000000;os.replace(temp,q.output)
 result['output_sha256']=sha(q.output);result['output_bytes']=q.output.stat().st_size;q.plan.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print('R36 ACTUAL HEM EDIT ONLY',result['output_bytes'],result['output_sha256'],flush=True)
if __name__=='__main__':run()
