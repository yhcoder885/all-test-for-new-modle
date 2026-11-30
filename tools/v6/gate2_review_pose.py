"""Load an explicit native arm-pose fixture in Blender memory, preserving rest and actions on disk."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

ALLOW={'J_Bip_'+s+'_'+p for s in ('L','R')for p in ('Shoulder','UpperArm','LowerArm','Hand')}

def read_fixture(scene, source):
    if str(source)=='embedded':
        raw=scene.get('suzu_gate2_review_pose_json')
        if not isinstance(raw,str):raise ValueError('No suzu_gate2_review_pose_json in the source scene.')
        raw=raw.encode('utf-8')
    else:
        raw=Path(source).read_bytes()
    return json.loads(raw),hashlib.sha256(raw).hexdigest()

def apply_pose(bpy, source):
    from mathutils import Matrix,Quaternion,Vector
    s=bpy.context.scene;t,h=read_fixture(s,source)
    frame=int(t.get('base_action_frame',t.get('pose_frame',1)))
    if s.frame_current!=frame:
        s.frame_set(frame);bpy.context.view_layer.update()
    rig=next(o for o in s.objects if o.type=='ARMATURE')
    d=t.get('bones',t.get('matrix_basis'))
    exact=t.get('arm_world_matrices_review_only')
    if exact:
        orig=t.get('native_blend_sha256')
        if orig and hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()!=orig:
            raise ValueError('World arm fixture does not belong to this source asset.')
        before=t['arm_world_matrices_before_only']
        if before.keys()!=exact.keys():raise ValueError('Different before and inspected arm set.')
        for name,x in before.items():
            real=rig.matrix_world @ rig.pose.bones[name].matrix
            if max(abs(a-b)for r,k in zip(real,x)for a,b in zip(r,k))>1e-5:
                raise ValueError('Arm fixture input is not the original pose for '+name)
        d={k:{'world_matrix_after':v}for k,v in exact.items()}
    if not isinstance(d,dict)or not d or not set(d)<=ALLOW:
        raise ValueError('The review fixture must list actual left/right arm/hand channels, not body transforms.')
    # Baseline inherited original animation evaluation; freeze the native
    # evaluated pose locally, then replace only audited arm rotations.
    held={b.name:(b.matrix_basis.copy(),b.rotation_mode)for b in rig.pose.bones}
    if rig.animation_data:
        rig.animation_data.use_nla=False
        rig.animation_data.action=None
    for b in rig.pose.bones:
        x,m=held[b.name];b.rotation_mode=m;b.matrix_basis=x
    bpy.context.view_layer.update()
    order={'Shoulder':0,'UpperArm':1,'LowerArm':2,'Hand':3}
    for name,v in sorted(d.items(),key=lambda item:order[item[0].rsplit('_',1)[-1]]):
        b=rig.pose.bones[name]
        old=held[name][0]
        if isinstance(v,list):
            v={'matrix_basis':v} if len(v)==4 and isinstance(v[0],list) else {'rotation_local_quaternion_wxyz':v}
        if 'world_matrix_after' in v:
            b.matrix=rig.matrix_world.inverted_safe() @ Matrix(v['world_matrix_after'])
            bpy.context.view_layer.update()
        elif 'delta_local_quaternion_wxyz' in v:
            b.rotation_mode='QUATERNION'
            b.rotation_quaternion=(old.to_quaternion()@Quaternion(v['delta_local_quaternion_wxyz']).normalized()).normalized()
        elif 'rotation_local_quaternion_wxyz' in v:
            b.rotation_mode='QUATERNION'
            b.rotation_quaternion=Quaternion(v['rotation_local_quaternion_wxyz']).normalized()
        elif 'matrix_basis' in v:
            a=Matrix(v['matrix_basis'])
            if (a.translation-old.translation).length>1e-5 or (a.to_scale()-old.to_scale()).length>1e-5:
                raise ValueError('Pose fixture must not rescale or translate the rig: '+name)
            b.matrix_basis=a
        else:raise ValueError('Expected explicit local native rotation '+name)
    bpy.context.view_layer.update()
    for name, (m,mode) in held.items():
        b=rig.pose.bones[name]
        after=b.matrix_basis
        if (after.translation-m.translation).length>1e-5 or (after.to_scale()-m.to_scale()).length>1e-5:
            raise ValueError('Native review changed scale or translation '+name)
        if name not in d and max(abs(x-y) for rr,ss in zip(m,after)for x,y in zip(rr,ss))>1e-5:
            raise ValueError('Unexpected native rotation outside the review fixture '+name)
    if exact:
        for name,x in exact.items():
            real=rig.matrix_world@rig.pose.bones[name].matrix
            if max(abs(a-b)for r,k in zip(real,x)for a,b in zip(r,k))>1e-5:
                raise ValueError('Replay did not attain cited target native joint '+name)
    return {'review_pose_sha256':h,'base_action_frame':frame,
            'changed_native_bones':sorted(d.keys()),'original_animation_data_unchanged_on_disk':True,
            'measured_wrist_positions_xyz_m':{b:list(rig.matrix_world@rig.pose.bones[b].head)
                for b in ('J_Bip_L_Hand','J_Bip_R_Hand')}}
