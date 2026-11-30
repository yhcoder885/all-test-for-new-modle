"""Measure actual Blender-frame joint world coordinates, without modifying or rendering the asset."""
import argparse
import hashlib
import json
import sys
import math
import re
from pathlib import Path
import bpy

WITNESSES=('C_Hips','C_Head','C_Chest','L_UpperLeg','R_UpperLeg','L_Foot','R_Foot',
           'L_ToeBase','R_ToeBase','L_UpperArm','R_UpperArm','L_Hand','R_Hand')
POSE_MORPHS=('Fcl_EYE_Close','Fcl_EYE_Close_L','Fcl_EYE_Close_R','Fcl_EYE_Joy','Fcl_EYE_Joy_L','Fcl_EYE_Joy_R',
             'Fcl_MTH_Up','Fcl_MTH_Fun','Fcl_MTH_A','Fcl_MTH_Joy')
CLIP='Suzu V6 | Starlight Step'

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source-sha',required=True);ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    p=Path(bpy.data.filepath);h=sha(p)
    if h!=a.source_sha:raise ValueError(f'Wrong source bytes: {h}')
    s=bpy.context.scene
    rig=next(o for o in s.objects if o.type=='ARMATURE')
    rig_action=rig.animation_data.action.name
    face=bpy.data.objects['Face'].data.shape_keys
    if rig_action!=CLIP or not (420<=s.frame_end<=480) or s.frame_start!=1 or (s.render.fps,s.render.fps_base)!=(30,1.0):
        raise ValueError('This is not the exact new authored Stage 4A tape')
    bones_local={b.name:b for b in rig.pose.bones
             if re.fullmatch(r"J_Bip_[LR]_(Thumb|Index|Middle|Ring|Little)[123]",b.name)
             or re.fullmatch(r"J_Bip_[LR]_Shoulder",b.name)
             or (b.name.startswith('J_Sec_') and any(x in b.name for x in ('Hair','Skirt','Bust','Ribbon','Bow')))}
    p0={};amplitude={k:0.0 for k in bones_local};peak={k:None for k in bones_local}
    trace={k:[] for k in bones_local}
    records=[]
    joints={name:rig.pose.bones['J_Bip_'+name] for name in WITNESSES}
    for f in range(s.frame_start,s.frame_end+1):
        s.frame_set(f)
        for n,b in bones_local.items():
            q=b.matrix_basis.to_quaternion()
            if f==s.frame_start:p0[n]=q.copy()
            a0=2*math.degrees(math.acos(max(0.,min(1.,abs(p0[n].dot(q))))))
            trace[n].append(a0)
            if a0>amplitude[n]:amplitude[n]=a0;peak[n]=f
        records.append({'frame':f-1,'native_blender_frame':f,'joint_world_blender_m':
            {n:list(rig.matrix_world@b.head) for n,b in joints.items()},'face_morph_weights':
            {name:face.key_blocks[name].value for name in POSE_MORPHS if name in face.key_blocks}})
    if sha(p)!=h:raise RuntimeError('source changed')
    a.out.parent.mkdir(parents=True,exist_ok=True)
    temp=a.out.with_suffix('.pending');temp.write_text(json.dumps({'schema':'suzu_v6_gate4a_blender_joint_witness_v1',
        'blend_sha256':h,'animation':rig_action,'face_animation':face.animation_data.action.name,
        'fps':30,'native_start':s.frame_start,'native_end':s.frame_end,'sample_count':len(records),
        'local_joint_angular_excursion_from_native_f1_deg':{
            n:{'max_delta_degrees':amplitude[n],'max_at_native_frame':peak[n],
               'old_review_anchors':{str(f):trace[n][f-1] for f in (27,90,146,274,310,439)}} for n in bones_local},
        'samples':records},separators=(',',':'))+'\n');temp.replace(a.out)
    print('EXACT_NATIVE_DANCE_WITNESSES',len(records),h,a.out,flush=True)

if __name__=='__main__':main()
