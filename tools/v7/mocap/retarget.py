"""Gate2A actor binding. Body motion is a deterministic retarget of the verified human BVH."""
from pathlib import Path
import argparse,hashlib,json,os,sys
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from soles import protect_swing
from shoe_separation import fit_gap
from types import SimpleNamespace
from body_protection import corrective_skins,stress_knee_keys
from mocap_secondary import cloth_and_hair,digits
import re
from face_layer import PATCH_SHA,apply as apply_closed_lashes,dynamic as sync_face
import numpy as np
from mathutils import Matrix,Vector,Quaternion

BASE_R305='b95865a87073b8c906684306c2733df47d37585374824c9caddca89ad0f9b68b'
BASE='fd95fe07bfcb87792e102bd9543dcf82b85e8902dbf185a75306ec8ad5211385'
SOURCE='e5db4d56e73291db9db95111ce27aa1b5176eada5e1e35f2187ae77cc576b7a2'
ARCHIVE='Suzu V7 / Human APT / 46-66s / 30Hz'
MAP={'Hips':'J_Bip_C_Hips','Spine':'J_Bip_C_Spine',
     'Spine1':'J_Bip_C_Chest','Spine2':'J_Bip_C_UpperChest',
     'Spine3':'J_Bip_C_UpperChest','Neck':'J_Bip_C_Neck','Head':'J_Bip_C_Head'}
for side,code in [('Left','L'),('Right','R')]:
    for k,v in [('Shoulder','Shoulder'),('Arm','UpperArm'),('ForeArm','LowerArm'),
                ('Hand','Hand'),('UpLeg','UpperLeg'),('Leg','LowerLeg'),
                ('Foot','Foot'),('ToeBase','ToeBase')]:
        MAP[side+k]=f'J_Bip_{code}_{v}'

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def arr(m):
    return np.asarray(m,dtype=np.float64)

def fcurve(a,path,j,timeline,series):
    c=a.fcurves.new(data_path=path,index=j)
    p=c.keyframe_points;p.add(len(timeline))
    p.foreach_set('co',np.c_[timeline,series].astype(np.float32).ravel())
    for k in p:k.interpolation='LINEAR'
    c.update()

def action_rig(rig,n):
    if rig.animation_data:
        rig.animation_data.action=None
        rig.animation_data.use_nla=False
    for p in rig.pose.bones:
        p.matrix_basis=Matrix.Identity(4)
    act=bpy.data.actions.new(n)
    act.use_fake_user=True
    a=rig.animation_data_create();a.action=act;a.use_nla=False
    return act

def rigid_face_action(face,n):
    a=face.data.shape_keys.animation_data_create()
    a.action=None;a.use_nla=False
    act=bpy.data.actions.new(n);act.use_fake_user=True
    a.action=act
    for k in face.data.shape_keys.key_blocks[1:]:k.value=0.
    return act

def shoe_samples(s,rig):
    out={}
    for k in 'LR':
        key='J_Bip_'+k+'_Foot'
        rs=rig.data.bones[key].head_local
        parts=[q for q in s.objects if q.type=='MESH' and q.name.startswith('V6 Gate2 Mary Jane '+k+' | ')]
        raw=np.array([tuple(q.matrix_world@v.co-rs)for q in parts for v in q.data.vertices])
        if not len(raw)>3:raise ValueError('Missing signed shoes')
        # Lowest points after rotation may be on different shoe edges.
        out[k]=raw[np.argsort(raw[:,2])[:1300]]
    return out

def compose_positions(rig,desired,hips):
    names=list(desired)
    F=len(hips)
    span_to={
        b.name:(b.parent.name if b.parent else None,arr(b.matrix_local.to_3x3()),arr(b.head_local))
        for b in rig.data.bones
    }
    bones=set(names);bones.add('Root')
    for name in list(bones):
        b=rig.data.bones[name]
        while b.parent:
            b=b.parent;bones.add(b.name)
    pos={};rot={}
    q_order=sorted(bones,key=lambda n:len(rig.data.bones[n].parent_recursive))
    for n in q_order:
        p,R0,T=span_to[n]
        if p is None:
            rot[n]=np.tile(R0,(F,1,1));pos[n]=np.tile(T,(F,1))
        else:
            _,Rp,Tp=span_to[p]
            if n=='J_Bip_C_Hips':pos[n]=hips
            else:pos[n]=pos[p]+np.einsum('nij,j->ni',rot[p],Rp.T@(T-Tp))
            rot[n]=desired[n]@R0 if n in desired else rot[p]@(Rp.T@R0)
    return rot,pos,span_to

def floor_estimate(rig,desired,hips,soles):
    rot,pos,coords=compose_positions(rig,desired,hips)
    z=np.empty((len(hips),2),np.float64)
    contact_pts=[]
    for si,k in enumerate('LR'):
        bn=f'J_Bip_{k}_Foot'
        W=rot[bn]@coords[bn][1].T
        # Correct orient and true evaluable base-pose shoe vertices.
        pv=np.einsum('fij,pj->fpi',W,soles[k])+pos[bn][:,None,:]
        idx=pv[:,:,2].argmin(axis=1)
        pick=pv[np.arange(len(hips)),idx]
        z[:,si]=pick[:,2];contact_pts.append(pick)
    return z,rot,pos,coords,np.stack(contact_pts,axis=1)

def basis_quats(rig,rot,hmap,coord):
    result={}
    for n in hmap:
        p,R0,_=coord[n]
        Rp=coord[p][1];delta=(R0.T@Rp)@np.swapaxes(rot[p],1,2)@rot[n]
        sq=[]
        for mat in delta:
            q=Matrix(mat.tolist()).to_quaternion()
            if sq and q.dot(sq[-1])<0:q.negate()
            sq.append(q)
        result[n]=np.asarray([list(q)for q in sq])
    return result

def windows(src):
    q=src['r120'][::4]
    x=src['x120'][::4]
    ind=list(src['bone_names'])
    k1,k2=[ind.index(n)for n in ('LeftHand','RightHand')]
    rest=(x[:,0,:]-x[:,0,:].mean(axis=0))
    hands=np.stack([x[:,k1],x[:,k2]],axis=1)
    feet=np.stack([x[:,ind.index(n)]for n in ('LeftToeBase','RightToeBase')],axis=1)
    wrist_from_hip=hands-rest[:,None,:]
    # Candidate review frames derive from real movement, not authored
    # symbolic replicas; values listed for external reproduction.
    raw_v=np.linalg.norm(np.diff(hands,axis=0,prepend=hands[:1]),axis=2)*30
    air=feet[:,:,2].max(axis=1)
    kick=np.argmax(air)
    cross_distance=np.linalg.norm((feet[:,0]-feet[:,1])[:,:2],axis=1)
    cross_gate=(np.arange(len(feet))>50)&(np.arange(len(feet))<520)&(air<.185)
    cross=int(np.argmin(np.where(cross_gate,cross_distance,1000)))
    return {'kick_frame1':int(kick)+1,'cross_candidate_frame1':cross+1,
            'upper_body_fastest_wrist_frame1':int(raw_v.max(axis=1).argmax())+1,
            'left_wrist_height_peak_frame1':int(hands[:,0,2].argmax())+1,
            'right_wrist_height_peak_frame1':int(hands[:,1,2].argmax())+1,
            'floor_to_raw_source_toe_kick_m':float(air[kick])}

def build(args):
    source=Path(bpy.data.filepath);input_sha=digest(source)
    if input_sha not in (BASE,BASE_R305):raise ValueError(f'Wrong approved starting asset {input_sha}')
    if input_sha==BASE_R305 and args.face_patch:raise ValueError('Do not apply the face patch twice')
    f=Path(args.cache);src=np.load(f,allow_pickle=False)
    audit=json.loads(Path(args.source_audit).read_text())
    if audit['source_sha256']!=SOURCE:raise ValueError('Wrong authorized source fingerprint')
    s=bpy.context.scene;s.frame_set(1);r=bpy.data.objects['Armature'];face=bpy.data.objects['Face']
    patchsha=(PATCH_SHA if input_sha==BASE_R305 else apply_closed_lashes(face,args.face_patch)if args.face_patch else None)
    names=list(src['bone_names'])
    if set(names)!=set(MAP):raise ValueError(names)
    x=src['x120'][::4];q=src['r120'][::4]
    actual=src['source_indices']
    if x.shape!=(601,23,3) or not np.array_equal(actual,np.arange(5520,7921,4)):raise ValueError(actual)
    rest_m=r.data.bones;sole=shoe_samples(s,r)
    for a in bpy.data.actions:a.use_fake_user=True
    signed_leg=[sum((rest_m[f'J_Bip_{k}_{j}'].head_local-rest_m[f'J_Bip_{k}_{i}'].head_local).length
      for i,j in [('UpperLeg','LowerLeg'),('LowerLeg','Foot')])for k in 'LR']
    source_leg=sum(np.linalg.norm(src['source_rest_cm'][names.index('Left'+part)]*.01)for part in ('Leg','Foot'))
    scale=float(np.mean(signed_leg)/source_leg)
    # Stage centering is a single translation. No yaw, XY amplitude,
    # source-frame timing, playback acceleration or wrist smoothing.
    pelvis=x[:,names.index('Hips')]*scale
    center=pelvis[:600,:].mean(axis=0)
    pelvis[:,:2]-=center[None,:2]
    pelvis[:,2]+=r.data.bones['J_Bip_C_Hips'].head_local.z-center[2]
    # All 23 influence the rig. Source Spine2 and Spine3 are collapsed
    # onto the single signed upper-chest skeleton segment by global FK.
    desired={}
    for j in names:
        desired[MAP[j]]=q[:,names.index(j)].copy()
    floors,ro,po,co,pts=floor_estimate(r,desired,pelvis,sole)
    # First WIP: calibrate floor on the measured shoe; avoid downward
    # penetration without squashing airborne peaks. Detailed phase ankle
    # hold is a separate pass applied only to supported intervals.
    floor_bias=float(np.quantile(floors[:600].min(axis=1),.40))
    pelvis[:,2]-=floor_bias
    low=np.minimum(floors.min(axis=1)-floor_bias,0.)
    if args.pass_name=='scout':
        pelvis[:,2]-=low
        floors,ro,po,co,pts=floor_estimate(r,desired,pelvis,sole)
        support_ledger={};support_weights=np.zeros((601,2));reach=np.zeros((601,2));applied=np.zeros((601,2,3))
    else:
        floors,ro,po,co,pts,support_ledger,support_weights,reach,applied=protect_swing(src,desired,pelvis,r,floor_estimate,sole)
    separation_ledger={};shift=np.zeros((601,2,3))
    if args.pass_name=='refined':
        floors,ro,po,co,pts,separation_ledger,shift=fit_gap(s,r,desired,pelvis,floor_estimate,sole,floors,ro,po,co,pts,support_weights)
    act=action_rig(r,ARCHIVE)
    face_act=rigid_face_action(face,ARCHIVE+' / Face preview')
    timeline=np.arange(1,601)
    endpoint_bones={};endpoint_shapes={}
    quat=basis_quats(r,ro,desired,co)
    for bone_name,val in quat.items():
        pb=r.pose.bones[bone_name];pb.rotation_mode='QUATERNION'
        for j in range(4):fcurve(act,pb.path_from_id('rotation_quaternion'),j,timeline,val[:600,j])
        endpoint_bones[bone_name]={'quaternion':val[-1].tolist()}
    bk=r.pose.bones['J_Bip_C_Hips']
    hips_cur=(pelvis-co[bk.name][2])@co[bk.name][1]
    for j in range(3):fcurve(act,bk.path_from_id('location'),j,timeline,hips_cur[:600,j])
    endpoint_bones[bk.name]['location']=hips_cur[-1].tolist()
    refinement={}; secondary={}
    if args.pass_name=='refined':
        for n in ro:
            if n not in po:raise RuntimeError('Unexpected actor retarget pose')
        # Rest-coordinate interventions only on the known invisible thigh /
        # stockings interior. Dresses and hair get weights, not rest geometry.
        helper_list=[b.name for b in r.data.bones if re.fullmatch(r'J_Sec_[LR]_Skirt(?:Back|Front|Side)(?:_end)?_01',b.name)]
        protection=corrective_skins(s,SimpleNamespace(skirt=helper_list))
        if not protection['knee_interior']['L']['modifications'] or not protection['knee_interior']['R']['modifications']:
            raise ValueError('V6 hidden knee protection was not inherited')
        layers,sec_log=cloth_and_hair(r,ro,po,co)
        digits_tracks,gestures=digits(r,ro,po,co)
        secondary={**layers,**digits_tracks}
        for n,(qs,ps) in secondary.items():
            pb=r.pose.bones[n];pb.rotation_mode='QUATERNION'
            for j in range(4):fcurve(act,pb.path_from_id('rotation_quaternion'),j,timeline,qs[:600,j])
            endpoint_bones[n]={'quaternion':qs[-1].tolist()}
            if np.max(np.abs(ps))>1.e-7:
                for j in range(3):fcurve(act,pb.path_from_id('location'),j,timeline,ps[:600,j])
                endpoint_bones[n]['location']=ps[-1].tolist()
        body,bodyk=stress_knee_keys(s,po)
        bka=body.data.shape_keys.animation_data_create()
        bka.use_nla=False
        bka.action=bpy.data.actions.new(ARCHIVE+' / hidden high-flex stocking geometry')
        bka.action.use_fake_user=True
        for name,v in bodyk.items():
            fcurve(bka.action,body.data.shape_keys.key_blocks[name].path_from_id('value'),0,timeline,v['weights'][:600])
        endpoint_shapes['Body']={k:float(v['weights'][-1])for k,v in bodyk.items()}
        body_guard={k:{n:j for n,j in v.items()if n!='weights'}for k,v in bodyk.items()}
        refinement={'source_shapes_lock':'The only actor rest coordinate edits are listed invisible knee/heel/thigh interior; animated secondary bone list below.',
                    'existing_rig_dynamic_helpers':len(layers),'real_finger_bones':len(digits_tracks),
                    'physical_layers':sec_log,'style_response_from_real_arm_and_hand_motion':gestures,
                    'inherited_interior_protection':protection,'high_flex_hidden_skin_only_local_shapes':body_guard}
    key=face.data.shape_keys.key_blocks
    # First portrait carries a static signed natural expression; authored
    # accent poses tied to actual mocap peaks come in the refinement pass.
    w={'Fcl_MTH_Up':.473,'Fcl_MTH_Fun':.17,'Fcl_EYE_Joy':.075,'Fcl_BRW_Fun':.125}
    expression_proof={}
    if patchsha:
        w,expression_proof=sync_face(src,len(pelvis))
        for k,values in w.items():fcurve(face_act,key[k].path_from_id('value'),0,timeline,values[:600])
        endpoint_shapes['Face']={k:float(v[-1])for k,v in w.items()}
    else:
        for k in w:fcurve(face_act,key[k].path_from_id('value'),0,np.array([1,600]),np.array([w[k],w[k]]))
        endpoint_shapes['Face']=w
    for ac in (act,face_act):
        ac.use_frame_range=True;ac.frame_start=1.;ac.frame_end=600.
    s.render.fps=30;s.render.fps_base=1.;s.frame_start=1;s.frame_end=600
    s.frame_set(1);bpy.context.view_layer.update()
    err=(np.array(r.pose.bones['J_Bip_C_Hips'].head)-pelvis[0])
    if np.linalg.norm(err)>3e-5:raise ValueError(('actual Blender sampling diverged',err.tolist(),r.pose.bones['J_Bip_C_Hips'].head[:],pelvis[0].tolist()))
    args.output.parent.mkdir(parents=True,exist_ok=True);bpy.context.preferences.filepaths.save_version=0
    temp=args.output.with_name(args.output.stem+'.pending.blend')
    if bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True)!={'FINISHED'}:raise RuntimeError('No saved retarget')
    os.replace(temp,args.output)
    report={'source_bvh_sha256':SOURCE,'source_sha256_signed_model':input_sha,
      'asset_sha256':digest(args.output),'asset_size':args.output.stat().st_size,
      'pose_native_action_name':act.name,'face_action_name':face_act.name,
      'source_joint_count':len(MAP),'actual_target_main_joint_count':len(desired),
      'native_joint_map':MAP,'spine_fold_note':'Spine2 & Spine3 cumulative orientation steer the signed single UpperChest; 23 inputs, 22 actor outputs.',
      'playback_frame1_inclusive':[1,600],'audit_only_endpoint_frame':601,
      'playback_rate_fps':30,'playback_time_s':20.,'sequence_source_first_last_index0':[5520,7916],
      'audit_end_source_index0':7920,'axis_mapping':audit['axis_xyz_conversion'],'real_rotation_channels_no_synthetic_body_cycles':True,
      'single_anthropometry_scale':scale,'source_stage_offset_before_calibration_m':center.tolist(),'floor_bias_m':floor_bias,
      'min_predicted_real_shoe_vertices_z_m':float(floors.min()),
      'frames_both_shoes_predicted_gt_12mm':int((floors[:600].min(axis=1)>.012).sum()),
      'raw_proportional_source_hips_and_real_retarget_shoes_range':[[float(z.min()),float(z.max())]for z in floors.T],
      'rough_pass_only':args.pass_name=='scout','portrait_patch_r30_5_sha256':patchsha,'native_facial_accent_delivery':expression_proof,'physical_support_and_flight':support_ledger,'true_shoe_hull_contact_guard':separation_ledger,'secondary_and_protection':refinement,**windows(src)}
    report['action_sample_frame_count']=len(timeline)
    report['end_pose_only_external_witness_not_in_scene_keyframes']=True
    args.proof.write_text(json.dumps(report,indent=2)+'\n')
    args.proof.with_suffix('.endpoint.json').write_text(json.dumps({'bound_model_sha256':report['asset_sha256'],
        'only_independent_documentation_pose_frame1':601,'independent_source_index0':7920,
        'not_in_actor_action_frame_range':True,'bones':endpoint_bones,'shape_keys':endpoint_shapes},indent=2)+'\n')
    np.savez_compressed(args.proof.with_suffix('.npz'),frame1=np.arange(1,602),pelvis_m=pelvis,actual_source_indices=actual,
     mocs_m=x,hips_rotation_q=quat['J_Bip_C_Hips'],sole_lowest_m_z=floors,
     target_heads_m=np.stack(list(po.values()),axis=1),target_joint_labels=list(po),
     metric_support_contact_weights=support_weights,metric_reach_clamp_m=reach,true_ankle_position_adjustments_m=applied,post_collision_fit_sole_xy_world_m=shift,
     secondary_names=list(secondary),secondary_pose_quats=np.stack([q for q,p in secondary.values()],axis=1)if secondary else np.empty((len(pelvis),0,4)))
    print('FIRST REAL HUMAN MOTION',args.output, report['asset_sha256'], json.dumps(windows(src)),flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--source-audit',type=Path,required=True)
    p.add_argument('--face-patch',type=Path);p.add_argument('--pass-name',choices=['scout','floor','refined'],default='scout');p.add_argument('--output',type=Path,required=True);p.add_argument('--proof',type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);build(a)
if __name__=='__main__':main()
