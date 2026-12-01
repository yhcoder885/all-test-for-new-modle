"""Independent Blender BVH import of the short private witness; never saved/published."""
import argparse,sys,json,hashlib
from pathlib import Path
import bpy,numpy as np
p=argparse.ArgumentParser();p.add_argument('--bvh',type=Path,required=True);p.add_argument('--cache',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
scene=bpy.context.scene
assert bpy.ops.import_anim.bvh(filepath=str(a.bvh.resolve()),target='ARMATURE',global_scale=.01,
    frame_start=1,use_fps_scale=False,update_scene_fps=False,update_scene_duration=False,
    axis_forward='Z',axis_up='Y')=={'FINISHED'}
obj=bpy.context.object
src=np.load(a.cache,allow_pickle=False);jn=src['bone_names'].tolist()
assert set(obj.pose.bones.keys())==set(jn),(obj.name,list(obj.pose.bones.keys()))
keys=(0,91,318,508,897,1200,1516,1612,1679,2400)
arr=[]
for key in keys:
 scene.frame_set(key+1)
 bpy.context.view_layer.update()
 arr.append([tuple(obj.matrix_world@obj.pose.bones[n].head)for n in jn])
x=src['x120'][list(keys)];y=np.array(arr)
# Importer canonical display chooses its own stage axes; compare all
# source joints through a single rigid frame, never per-bone fits.
xm=x.reshape(-1,3);ym=y.reshape(-1,3)
U,_,VT=np.linalg.svd((xm-xm.mean(0)).T@(ym-ym.mean(0)));r=U@VT
if np.linalg.det(r)<0:raise ValueError('Imported witness mirrored')
t=ym.mean(0)-xm.mean(0)@r
e=np.linalg.norm(ym-(xm@r+t),axis=1)
assert e.max()<7e-5,('BVH euler composition vs Blender mismatch',e.max())
out={'raw_imported_joint_count':len(jn),'scene_fps_unchanged':scene.render.fps,
    'selected_immutable_original_sample_indices0':[5520+k for k in keys],
    'independent_Blender_BVH_import_vs_direct_full_FK_max_error_m':float(e.max()),
    'orthogonal_frame_position_rotation_blender_vs_canonical':r.tolist(),'trans_m':t.tolist(),
    'private_data_saved_or_published':False}
a.out.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
