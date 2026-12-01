"""Blender cold reimport using actual finalized binary; compare spatial tracks and native face."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
import bpy

SAMPLES=[1,43,53,58,67,91,114,127,159,265,300,380,404,405,421,483,498,511,600,601]
BONES=['Root','J_Bip_C_Hips','J_Bip_C_Neck','J_Bip_C_Head','J_Sec_R_SkirtFront_end_01','J_Sec_Hair6_13']
for s in 'LR':
    for k in ('UpperArm','LowerArm','Hand','UpperLeg','LowerLeg','Foot','ToeBase','Index2'):
        BONES.append(f'J_Bip_{s}_{k}')
FK=['Fcl_EYE_Joy','Fcl_EYE_Joy_L','Fcl_EYE_Close','Fcl_BRW_Fun','Fcl_MTH_Joy','Fcl_MTH_Up']
BODY=['V7 hidden high-flex sock interior L','V7 hidden high-flex sock interior R']
SHA=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def sample(s,frames):
    r=next(o for o in bpy.data.objects if o.type=='ARMATURE' and len(o.pose.bones)==186)
    def by_keys(expect):
        cand=[x.data.shape_keys.key_blocks for x in bpy.data.objects if x.type=='MESH' and x.data.shape_keys
              and all(k in x.data.shape_keys.key_blocks for k in expect)]
        if len(cand)!=1:raise ValueError((expect,[len(g)for g in cand]))
        return cand[0]
    q=by_keys(FK)
    t=by_keys(BODY)
    values=[]
    bones=[]
    for f in frames:
        s.frame_set(f);bpy.context.view_layer.update()
        bones.append([tuple(r.matrix_world@r.pose.bones[n].head)for n in BONES])
        values.append([q[k].value for k in FK]+[t[k].value for k in BODY])
    return np.array(bones),np.array(values)

def main():
    p=argparse.ArgumentParser();p.add_argument('--glb',type=Path,required=True);p.add_argument('--proof',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    jf=json.loads(a.proof.read_text());src=Path(bpy.data.filepath)
    assert SHA(src)==jf['native_source_sha256'] and SHA(a.glb)==jf['actual_GLB_sha256']
    s=bpy.context.scene;old,oo=sample(s,SAMPLES)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.fps=30;s.render.fps_base=1.
    arg=dict(filepath=str(a.glb.resolve()),import_shading='NORMALS',bone_heuristic='BLENDER')
    names=bpy.ops.import_scene.gltf.get_rna_type().properties.keys()
    if bpy.ops.import_scene.gltf(**{k:v for k,v in arg.items()if k in names})!={'FINISHED'}:raise RuntimeError('Portable actual load failed')
    domains={a.name:tuple(a.frame_range)for a in bpy.data.actions if a.fcurves}
    zero=min(v[0]for v in domains.values());end=max(v[1]for v in domains.values())
    if abs(end-zero-600)>1e-4:raise ValueError(('20 seconds not imported',domains))
    frames=[int(round(zero))+x-1 for x in SAMPLES]
    new,nn=sample(s,frames)
    err=np.linalg.norm(old-new,axis=2);w=np.abs(oo-nn)
    im=np.unravel_index(np.argmax(err),err.shape);iw=np.unravel_index(np.argmax(w),w.shape)
    data={'actual_glb_sha256':jf['actual_GLB_sha256'],'input_blend_sha256':jf['native_source_sha256'],
       'actual_imported_blender_action_ranges':domains,'sampled_native_pose_frames_1_based':SAMPLES,
       'equivalent_actual_gltf_import_frames':frames,'all_sampled_bone_count':len(BONES),
       'spatial_max_absolute_delta_m':float(err.max()),'spatial_max_at_sample':{'native_frame':SAMPLES[im[0]],'bone':BONES[im[1]]},
       'six_face_and_two_hidden_body_keys_max_abs_diff':float(w.max()),'actual_visible_pose_key_samples':{
          'true_wink_f405': nn[SAMPLES.index(405),FK.index('Fcl_EYE_Joy_L')].item(),
          'true_natural_blink_f58': nn[SAMPLES.index(58),FK.index('Fcl_EYE_Close')].item(),
          'smile_lift_f53': nn[SAMPLES.index(53),FK.index('Fcl_EYE_Joy')].item()},
       'import_complete_clip_seconds':(end-zero)/30}
    a.out.write_text(json.dumps(data,indent=2)+'\n')
    print(data,flush=True)
    if err.max()>2e-4 or w.max()>3e-5:raise ValueError('Portable world-joint or shape-key drift')
if __name__=='__main__':main()
