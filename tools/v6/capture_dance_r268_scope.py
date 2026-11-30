"""Compare the full native Round 26.8 correction against the exact approved WIP B scene."""
from __future__ import annotations
import argparse, hashlib, json, math, struct, sys
from array import array
from pathlib import Path
from collections import defaultdict
import bpy
import numpy as np
from mathutils import Vector

DEFAULT_CLIP='Suzu V6 | Starlight Step'
WORLD_LOCK_NAMES=('J_Bip_L_Foot','J_Bip_L_ToeBase','J_Sec_L_SkirtBack_01','J_Sec_L_SkirtFront_01','J_Sec_L_SkirtSide_01')

def hashfile(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def ramp_deg(a,b):
    x,y=np.asarray(a,np.float64),np.asarray(b,np.float64)
    # Action quaternions are sign-equivalent. atan2 of normalized chord is
    # well-conditioned near zero and avoids spurious acos noise in float32.
    x=x/np.linalg.norm(x);y=y/np.linalg.norm(y)
    if np.dot(x,y)<0:y=-y
    return math.degrees(4*math.atan2(np.linalg.norm(x-y),np.linalg.norm(x+y)))

def fptext(h,x):
    p=str(x).encode('utf-8');h.update(struct.pack('<I',len(p)));h.update(p)

def mesh_hash(o):
    g=o.data;h=hashlib.sha256()
    pos=array('f',[0.0])*(3*len(g.vertices));g.vertices.foreach_get('co',pos);h.update(pos)
    for p in g.polygons:h.update(array('I',[p.material_index,len(p.vertices),*p.vertices]))
    for ll in g.uv_layers:
        fptext(h,ll.name)
        z=array('f',[0.0])*(2*len(ll.data));ll.data.foreach_get('uv',z);h.update(z)
    for m in g.materials:fptext(h,m.name if m else '')
    for k in (g.shape_keys.key_blocks if g.shape_keys else ()):
        fptext(h,k.name);k.data.foreach_get('co',pos);h.update(pos)
    for group in o.vertex_groups:fptext(h,group.name)
    for v in g.vertices:
        h.update(struct.pack('<I',len(v.groups)))
        for w in sorted(v.groups,key=lambda e:e.group):h.update(struct.pack('<If',w.group,w.weight))
    for row in o.matrix_parent_inverse: h.update(array('f',row))
    for row in o.matrix_basis: h.update(array('f',row))
    for a in o.modifiers:
        fptext(h,(a.name,a.type,getattr(getattr(a,'object',None),'name','')))
    return h.hexdigest()

def rig_hash(rig):
    h=hashlib.sha256()
    for b in sorted(rig.data.bones,key=lambda x:x.name):
        fptext(h,b.name);fptext(h,b.parent.name if b.parent else '')
        for r in b.matrix_local:h.update(array('f',r))
        h.update(array('f',(*b.head_local,*b.tail_local)))
        fptext(h,(b.use_deform,b.use_inherit_rotation,b.inherit_scale,b.use_local_location))
    return h.hexdigest()

def texture_fp():
    ex={}
    for i in bpy.data.images:
        if i.packed_file:
            ex[i.name]=hashlib.sha256(i.packed_file.data).hexdigest()
    return ex

def signed_knee_toe(sc,rig,side):
    ankle,knee,toe=(rig.matrix_world@rig.pose.bones['J_Bip_'+side+'_'+b].head
                    for b in ('Foot','LowerLeg','ToeBase'))
    knee_planar=(knee-ankle).xy;toe_planar=(toe-ankle).xy
    if min(knee_planar.length,toe_planar.length)<1e-8:return None
    a=math.degrees(math.atan2(toe_planar.x*knee_planar.y-toe_planar.y*knee_planar.x,
                      toe_planar.dot(knee_planar)))
    return {"signed_planar_knee_offset_from_shoe_toe_deg":a,
            "signed_lateral_knee_from_shoe_axis_mm":1000*(toe_planar.x*knee_planar.y-toe_planar.y*knee_planar.x)/toe_planar.length,
            "world_xyz_m":{"ankle":list(ankle),"knee":list(knee),"toe":list(toe)}}

def snapshot(asset,expected):
    h=hashfile(asset)
    if h!=expected:raise ValueError(f'unexpected native source bytes: {asset} {h}')
    bpy.ops.wm.open_mainfile(filepath=str(Path(asset).resolve()))
    sc=bpy.context.scene;rig=next(o for o in sc.objects if o.type=='ARMATURE')
    if (sc.frame_start,sc.frame_end,sc.render.fps,sc.render.fps_base)!=(1,450,30,1.0):
        raise ValueError('source does not match verified choreography length')
    if rig.animation_data.action.name!=DEFAULT_CLIP:raise ValueError('this is not the approved new body tape')
    names=sorted(b.name for b in rig.pose.bones);bones=[rig.pose.bones[n] for n in names]
    f=bpy.data.objects['Face'].data.shape_keys;faces=sorted(q.name for q in f.key_blocks)
    m={o.name:mesh_hash(o) for o in sc.objects if o.type=='MESH'}
    packed=texture_fp();bind=rig_hash(rig)
    mats=np.empty((450,len(bones),16),np.float32); quats=np.empty((450,len(bones),4),np.float32)
    curves=np.empty((450,len(faces)),np.float32); knee={}
    world_basis={n:np.empty((450,4,4),np.float32) for n in WORLD_LOCK_NAMES}
    for fidx in range(1,451):
        sc.frame_set(fidx);row=fidx-1
        for j,b in enumerate(bones):
            matrix=b.matrix_basis
            mats[row,j]=[n for r in matrix for n in r]
            quats[row,j]=tuple(matrix.to_quaternion())
        curves[row]=[f.key_blocks[n].value for n in faces]
        for n in WORLD_LOCK_NAMES:
            world_basis[n][row]=np.array([*map(list,rig.matrix_world@rig.pose.bones[n].matrix)],np.float32)
        if fidx in (295,304,310,316,325):
            knee[fidx]={side:signed_knee_toe(sc,rig,side) for side in ('L','R')}
    if hashfile(asset)!=h:raise ValueError('source changed during audit')
    print('R268_READ',h,len(m),len(names),len(faces),len(packed),flush=True)
    return {"sha":h,"bone_names":names,"face_names":faces,"mesh":m,"textures":packed,"rig_fingerprint":bind,
            "pose":mats,"rotation":quats,"face_weights":curves,"knee_at_anchors":knee,"world_anchor_pose":world_basis}

def csv(x):
    return set(x.split(',')) if x else set()

def frame_bounds(x):
    s=tuple(map(int,x.split(':')))
    if len(s)!=2 or s[0]<1 or s[1]>450 or s[1]<s[0]:raise ValueError('invalid allowed inclusive window '+x)
    return s

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for a in ('baseline','baseline-sha','candidate','candidate-sha','out'):p.add_argument('--'+a,required=True)
    p.add_argument('--hair-bones');p.add_argument('--knee-bones')
    p.add_argument('--hair-window',default='165:195');p.add_argument('--knee-window',default='290:330')
    q=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    baseline=snapshot(q.baseline,q.baseline_sha);cand=snapshot(q.candidate,q.candidate_sha)
    for k in ('bone_names','face_names'):
        if baseline[k]!=cand[k]:raise ValueError('rig topology or 58 face names changed: '+k)
    mesh_bad=sorted([k for k in set(baseline["mesh"])|set(cand["mesh"]) if baseline["mesh"].get(k)!=cand["mesh"].get(k)])
    textures_bad=sorted([k for k in set(baseline["textures"])|set(cand["textures"]) if baseline["textures"].get(k)!=cand["textures"].get(k)])
    md=np.abs(baseline["pose"]-cand["pose"]).max(axis=2);fd=np.abs(baseline["face_weights"]-cand["face_weights"])
    hor,kno=frame_bounds(q.hair_window),frame_bounds(q.knee_window)
    hb,kb=csv(q.hair_bones),csv(q.knee_bones);bad=defaultdict(list);change={}
    for j,n in enumerate(baseline["bone_names"]):
        f0=np.flatnonzero(md[:,j]>5e-7)
        if not len(f0):continue
        hs=(n in hb) if hb else n.startswith('J_Sec_Hair')
        ks=(n in kb) if kb else n in ('J_Bip_L_UpperLeg','J_Bip_L_LowerLeg','J_Bip_R_UpperLeg','J_Bip_R_LowerLeg',
                                     'J_Bip_L_Foot','J_Bip_R_Foot')
        frames=[int(i+1) for i in f0]
        a=max((ramp_deg(baseline["rotation"][i,j],cand["rotation"][i,j]),int(i+1)) for i in f0)
        change[n]={"frames":frames,"max_local_rotation_difference_deg":a[0],"max_at_frame":a[1],
                   "max_matrix_element_difference":float(md[:,j].max()),"group":("hair" if hs else "knee" if ks else "unscoped")}
        for f in frames:
            if not (hs and hor[0]<=f<=hor[1] or ks and kno[0]<=f<=kno[1]):
                bad[n].append(f)
    world_lock={}
    for k in WORLD_LOCK_NAMES:
        a,b=baseline["world_anchor_pose"][k],cand["world_anchor_pose"][k]
        world_lock[k]={'max_abs_full_matrix_component_difference':float(np.max(np.abs(a-b))),
                       'maximum_world_position_shift_mm':float(np.linalg.norm(a[:,:3,3]-b[:,:3,3],axis=1).max()*1000)}
    report={"schema":"suzu_v6_gate4a_r268_f_to_g_scope","reviewed_WIP_B_native_sha256":baseline["sha"],
      "candidate_native_sha256":cand["sha"],"body_armature_rest_exact":baseline["rig_fingerprint"]==cand["rig_fingerprint"],
      "mesh_rest_coordinates_topology_weights_uv_material_assignment_and_58_shape_vectors_changed":mesh_bad,
      "all_packed_texture_bytes_changed":textures_bad,"full_face_key_animation_max_weight_difference":float(fd.max()),
      "raw_pose_matrix_max_difference":float(md.max()),"unscoped_pose_frames_by_bone":bad,
      "native_frames_compared":450,"changed_pose_bones":change,
      "world_stability_of_support_foot_toe_and_three_skirt_roots_all450":world_lock,"explicit_allowed_native_windows":{"hair":hor,"knee":kno},
      "F_and_G_native_knee_to_toe_anchors":{"reviewed_F":baseline["knee_at_anchors"],"candidate_G":cand["knee_at_anchors"]}}
    report["only_specified_pose_tweaks"]=bool(not bad and not mesh_bad and not textures_bad and report["body_armature_rest_exact"] and report["full_face_key_animation_max_weight_difference"]==0 and {x["group"]for x in change.values()}=={'hair','knee'}
      and all(x['max_abs_full_matrix_component_difference']<3e-6 for x in world_lock.values()))
    out=Path(q.out);out.parent.mkdir(parents=True,exist_ok=True)
    tmp=out.with_suffix('.pending');tmp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');tmp.replace(out)
    print('R268_SCOPE',report["only_specified_pose_tweaks"], {n:(x["frames"][0],x["frames"][-1],round(x["max_local_rotation_difference_deg"],3),x['group']) for n,x in change.items()}, 'unscoped',dict(bad),'mesh',mesh_bad,flush=True)

if __name__=='__main__':main()
