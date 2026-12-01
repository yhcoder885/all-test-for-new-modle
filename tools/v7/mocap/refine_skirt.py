"""Constrained short garment follow-through on the signed H dance, no primary actor change."""
from pathlib import Path
import argparse,hashlib,json,re,sys,os
import bpy
import numpy as np
from mathutils import Matrix,Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from actor_fingerprint import equivalent_content_sha256,APPROVED_H_CONTENT_SHA

H_SHA='8c334ce74cdd14cd9fb733323c8a28d7274934f6c3f781c8f08d97c81aaff553'
FIELDS=('location','rotation_quaternion')

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def ease(u):
    u=max(0.,min(1.,u));return u*u*(3.-2.*u)

def local_rot_interp(data,weights):
    n=data[2];nn=np.array(list(n))
    buf=np.zeros(4)
    for q,w in zip(data,weights):
        xx=np.array(list(q))
        buf+=w*xx*(1. if np.dot(nn,xx)>=0 else -1.)
    from mathutils import Quaternion
    return Quaternion((buf/np.linalg.norm(buf)).tolist())

def jerk(x):
    return float(np.sqrt(np.mean(np.diff(x,n=3,axis=0)**2)))

def blend_poses(rig,sc,names):
    motion={}
    for f in range(386,430):
        sc.frame_set(f);bpy.context.view_layer.update()
        H=rig.pose.bones['J_Bip_C_Hips'].matrix.copy()
        rel={n:H.inverted()@rig.pose.bones[n].matrix.copy()for n in names}
        P={rig.data.bones[n].parent.name:rig.pose.bones[rig.data.bones[n].parent.name].matrix.copy()for n in names}
        motion[f]=(H,rel,P)
    return motion

def apply(a,motion,names,rig,strength=.72):
    edited={}
    for f in range(394,421):
        H,rel,orig_parent=motion[f]
        w=strength*min(ease((f-393)/4.),ease((421-f)/4.))
        if w<=0.:continue
        blended={}
        for n in names:
            position=np.asarray(rel[n].translation,dtype=np.float64)
            Q=rel[n].to_quaternion()
            weight=np.array([1.,4.,6.,4.,1.])/16.
            comp=[motion[g][1][n]for g in range(f-2,f+3)]
            X=np.array([tuple(r.translation)for r in comp],np.float64)
            delta=(weight@X-position)*w
            rest=rig.data.bones[n].head_local
            radial=np.array([rest.x,rest.y,0.],np.float64);radial/=np.linalg.norm(radial)
            # Smoothing never consumes verified radial clearance, crucial
            # at F404 and the neighboring deeply raised thigh.
            inward=float(delta@radial)
            if inward<0:delta-=radial*inward
            amp=np.linalg.norm(delta);m=.0095 if '_end_'in n else .0042
            if amp>m:delta*=m/amp
            if delta[2]<-.002:delta[2]=-.002
            q2=local_rot_interp([m.to_quaternion()for m in comp],weight)
            theta=Q.rotation_difference(q2).angle
            if theta>np.pi:theta=2*np.pi-theta
            scale=w if theta*w<=.021 else .021/max(theta,1e-10)
            s=Q.slerp(q2,scale)
            blended[n]=H@Matrix.LocRotScale(Vector((position+delta).tolist()),s,(1.,1.,1.))
        for n in names:
            b=rig.data.bones[n];p=b.parent.name
            L=b.parent.matrix_local.inverted()@b.matrix_local
            current=blended[p]if p in blended else orig_parent[p]
            basis=L.inverted()@current.inverted()@blended[n]
            editing=edited.setdefault(n,{})
            xyz=basis.to_translation();Q=basis.to_quaternion()
            # Keep the sign of canonical quaternions for interpolation.
            existing=[next(c for c in a.fcurves if c.data_path==rig.pose.bones[n].path_from_id('rotation_quaternion') and c.array_index==j)
                      .keyframe_points[f-1].co.y for j in range(4)]
            if sum(x*y for x,y in zip(existing,Q))<0:Q.negate()
            editing[f]={'location':tuple(xyz),'rotation_quaternion':tuple(Q)}
    for n,row in edited.items():
        pose=rig.pose.bones[n]
        for field in FIELDS:
            for j in range(3 if field=='location'else 4):
                c=next(c for c in a.fcurves if c.data_path==pose.path_from_id(field) and c.array_index==j)
                for f,r in row.items():c.keyframe_points[f-1].co.y=r[field][j]
                c.update()
    return edited

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--proof',type=Path,required=True)
    p.add_argument('--strength',type=float,default=.72);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    inp=Path(bpy.data.filepath)
    observed=sha(inp)
    if observed!=H_SHA and equivalent_content_sha256()!=APPROVED_H_CONTENT_SHA:
        raise ValueError('The native container must be signed H or a numerically identical rebuild.')
    sc=bpy.context.scene;rig=bpy.data.objects['Armature'];act=rig.animation_data.action
    names=sorted([b.name for b in rig.data.bones if re.fullmatch(r'J_Sec_[LR]_Skirt(?:Back|Front|Side)(?:_end)?_01',b.name)])
    old=blend_poses(rig,sc,names)
    ed=apply(act,old,names,rig,a.strength)if a.strength>0 else {}
    new=blend_poses(rig,sc,names)
    keys=range(395,421)
    after=np.array([[tuple(new[f][1][n].translation)for n in names if '_end_'in n]for f in keys])
    before=np.array([[tuple(old[f][1][n].translation)for n in names if '_end_'in n]for f in keys])
    relief=float(np.max(np.linalg.norm(after-before,axis=2)))*1000
    a.out.parent.mkdir(parents=True,exist_ok=True)
    sc.frame_set(1);bpy.context.view_layer.update()
    temp=a.out.with_name(a.out.stem+'.pending.blend');bpy.context.preferences.filepaths.save_version=0
    if bpy.ops.wm.save_as_mainfile(filepath=str(temp.resolve()),compress=True)!={'FINISHED'}:raise RuntimeError('Unable to save')
    os.replace(temp,a.out)
    proof={'canonical_candidate_sha256':sha(a.out),'source_approved_h_sha256':H_SHA,'observed_h_equivalent_container_sha256':observed,
           'signed_h_geometry_costume_actions_semantic_sha256':APPROVED_H_CONTENT_SHA,'changed_native_skirt_bone_count':len(ed),
           'only_curves_changed':'existing skirt location & rotations; no key time, original torso/arm/legs/face changes',
           'only_sample_span_1_based':[394,420],'max_hem_tip_center_change_mm':relief,
           'RMS_third_difference_mm_at_native_30Hz':{'H':jerk(before)*1000,'B':jerk(after)*1000},
           'uniform_duration_rule':'keep 600 image frames and original separately pinned endpoint',
           'individual_cloth_nodes':names}
    a.proof.write_text(json.dumps(proof,indent=2)+'\n')
    print(proof,flush=True)
if __name__=='__main__':main()
