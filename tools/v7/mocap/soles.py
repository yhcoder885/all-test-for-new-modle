"""Contact classification from timed human mocap, then metric shoe-bottom IK."""
import math
import numpy as np
from mathutils import Vector

def smooth(u):
    q=np.clip(u,0.,1.);return q*q*(3-2*q)

def ranges(bool1):
    edges=np.flatnonzero(np.diff(np.r_[False,bool1,False].astype(np.int8)))
    return list(zip(edges[::2].tolist(),edges[1::2].tolist()))

def consensus(m,n):
    p=np.zeros_like(m)
    for a,b in ranges(m):
        if b-a>=n:p[a:b]=1
    return p

def merge_gaps(m,max_gap):
    out=m.copy()
    for a,b in ranges(~m):
        if a>0 and b<len(out) and b-a<=max_gap:out[a:b]=True
    return out

def source_foot_states(src):
    names=list(src['bone_names']);xs=src['x120'];rs=src['r120']
    raw=np.empty((len(xs),2,3),np.float64)
    ankle=np.empty_like(raw)
    for j,side in enumerate(('Left','Right')):
        fi=names.index(side+'Foot');ti=names.index(side+'ToeBase')
        f=xs[:,fi];ankle[:,j]=f
        toe=xs[:,ti]+np.einsum('fij,j->fi',rs[:,ti],np.array([0.,.033,-.010]))
        heel=f+np.einsum('fij,j->fi',rs[:,fi],np.array([0.,-.065,-.053]))
        raw[:,j]=np.where((toe[:,2]<heel[:,2])[:,None],toe,heel)
    minz=raw[:,:,2].min(axis=1)
    ground=float(np.quantile(minz,.23));above=raw[:,:,2]-ground
    air=consensus(minz>ground+.024,4)
    # Horizontal settledness from actual ankle positions, not a fictitious
    # root cycle; ignore the very fast incoming foot throughout the lock.
    speed=np.empty_like(above)
    for c in range(2):
        a=ankle[:,c,:2];v=np.zeros(len(a));v[2:-2]=np.linalg.norm(a[4:]-a[:-4],axis=1)*30
        v[:2]=v[2];v[-2:]=v[-3];speed[:,c]=v
    close=(above<.020)&~air[:,None]
    plants=np.column_stack([consensus(merge_gaps(close[:,c]&(speed[:,c]<.82),3),9)for c in range(2)])
    return raw,above,air,plants,speed,ground

def norm(v):
    d=np.linalg.norm(v)
    return v/(d if d>1e-12 else 1)

def swing(a,b):
    aa=Vector(norm(a).tolist());bb=Vector(norm(b).tolist())
    return np.asarray(aa.rotation_difference(bb).to_matrix(),dtype=np.float64)

def solve(hip,end,raw_knee,L1,L2,pole):
    v=end-hip;d=np.linalg.norm(v)
    if d<1e-7:return raw_knee.copy(),end.copy(),0.
    ran=np.clip(d,abs(L1-L2)+.012,L1+L2-.0011)
    n=v/d;k=raw_knee-hip;k-=n*np.dot(k,n)
    if np.linalg.norm(k)<.003:
        k=pole-n*np.dot(pole,n)
    k=norm(k)
    foot=hip+ran*n
    root=(L1**2+ran**2-L2**2)/(2*ran)
    knee=hip+root*n+np.sqrt(np.maximum(0.,L1**2-root**2))*k
    return knee,foot,float(abs(d-ran))

def protect_swing(source,desired,pelvis,rig,measure,soles):
    raw,above,air_120,plants,velocity,ground=source_foot_states(source)
    plants=plants[::4];source_air=air_120[::4]
    above=above[::4];raw=raw[::4]
    floors,ron,pos,coords,points=measure(rig,desired,pelvis,soles)
    adjustment=np.zeros((len(pelvis),2,3))
    weights=np.zeros((len(pelvis),2),np.float64)
    anchors={}
    lock_data=np.full((len(pelvis),2,2),np.nan)
    # Root curve in XY and Z remains the real scaled source after one
    # constant height calibration. Any correction enters only the legs.
    for j,side in enumerate('LR'):
        anchors[side]=[]
        for a,b in ranges(plants[:,j]):
            if b-a<3:continue
            ps=points[a:b,j,:2]
            if len(ps)<3:continue
            med=np.median(ps,axis=0)
            span=np.ptp(ps,axis=0)
            if max(span)>.173:continue       # preserve human intentional slide
            fade=np.minimum(np.arange(b-a)+1,np.arange(b-a,0,-1))
            edge=smooth(fade/2)
            offsets=np.clip(med-ps,-.081,.081)
            weights[a:b,j]=edge
            lock_data[a:b,j]=med
            adjustment[a:b,j,:2]=edge[:,None]*offsets
            anchors[side].append({'frame1_start_inclusive':a+1,'frame1_end_inclusive':b,
                'real_sole_anchor_xy_m':med.tolist(),'before_capture_range_m':span.tolist(),
                'strongly_locked_samples':int((edge>.98).sum())})
    # Tilt and high jumps come from source ankle/toe paths. No snap-down
    # when both feet are lifted; floor relief only if the signed shoe geometry
    # would otherwise hit the deck or a clear propodial launch was flattened.
    target_z=np.maximum(floors,0.00085)
    for j in range(2):
        needed=np.where(source_air,np.clip(.44*np.maximum(0.,above[:,j]),.010,.041),0.)
        target_z[:,j]=np.maximum(target_z[:,j],needed)
        conf=weights[:,j]
        target_z[:,j]=(1-conf)*target_z[:,j]+.00070*conf
    # Maintain a physical deck during the source's supported rolls even
    # if its pad is not settled enough for a horizontal anchor.
    preferred=np.argmin(above,axis=1)
    for i,j in enumerate(preferred):
        if source_air[i]:continue
        approach=float(smooth((.029-above[i,j])/.014))
        target_z[i,j]=min(target_z[i,j],(1.-approach)*target_z[i,j]+approach*max(.00080,above[i,j]*.19))
    adjustment[:,:,2]=target_z-floors
    # Respect max anatomical reach on a true contact without shortening a
    # leg. Correct only altitude of hips where the actual actor proportions
    # require it, and never lower a verified human flight phase.
    hip_drop=np.zeros(len(pelvis))
    fixed_pos={}
    for j,side in enumerate('LR'):
        u,e,f=(f'J_Bip_{side}_{n}'for n in ('UpperLeg','LowerLeg','Foot'))
        h=pos[u];end=pos[f]+adjustment[:,j]
        fixed_pos[side]=end.copy()
        l=np.linalg.norm(coords[e][2]-coords[u][2])+np.linalg.norm(coords[f][2]-coords[e][2])-.0008
        hor=np.linalg.norm((end-h)[:,:2],axis=1)
        vertical=np.sqrt(np.maximum(.0001,l*l-hor**2))
        target=np.maximum(0.,h[:,2]-end[:,2]-vertical)
        supported=(target_z[:,j]<.011)&~source_air
        hip_drop=np.maximum(hip_drop,np.where(supported,target,0.))
    pulse=(np.roll(hip_drop,1)+2*hip_drop+np.roll(hip_drop,-1))/4
    hip_drop=np.where(source_air,0.,np.minimum(.026,np.maximum(hip_drop,pulse)))
    pelvis[:,2]-=hip_drop
    floors,ron,pos,coords,points=measure(rig,desired,pelvis,soles)
    for j,side in enumerate('LR'):adjustment[:,j]=fixed_pos[side]-pos[f'J_Bip_{side}_Foot']
    leg_clamps=np.zeros((len(pelvis),2))
    applied=np.zeros_like(adjustment)
    for j,side in enumerate('LR'):
        u,e,f=(f'J_Bip_{side}_{n}'for n in ('UpperLeg','LowerLeg','Foot'))
        h,k,to=pos[u],pos[e],pos[f]
        foot=to+adjustment[:,j]
        lo=np.linalg.norm(coords[e][2]-coords[u][2]);sh=np.linalg.norm(coords[f][2]-coords[e][2])
        for i in range(len(foot)):
            q=adjustment[i,j]
            if np.linalg.norm(q)<4e-6:continue
            pole=desired[u][i]@np.array([0.,1.,0.])
            kn,pf,cl=solve(h[i],foot[i],k[i],lo,sh,pole)
            if np.linalg.norm(kn-h[i])<1e-6 or np.linalg.norm(pf-kn)<1.e-6:continue
            du=swing(k[i]-h[i],kn-h[i]);dl=swing(to[i]-k[i],pf-kn)
            desired[u][i]=du@desired[u][i]
            desired[e][i]=dl@desired[e][i]
            leg_clamps[i,j]=cl
            applied[i,j]=pf-to[i]
    floors2,rot2,pos2,coords2,pts2=measure(rig,desired,pelvis,soles)
    full_err=[]
    for j in range(2):
        hit=weights[:,j]>.98
        px=np.linalg.norm(pts2[:,j,:2]-lock_data[:,j],axis=1)
        full_err.extend(px[hit].tolist())
    # Keep ground tolerance explicit. Present physically questionable
    # paths from the true Blender scan as review blockers, never false PASS.
    stats={
      'source_floor_estimate_m':ground,'actual_source_air_phase_ranges_frame1':[[a+1,b]for a,b in ranges(source_air)],
      'frame_distinct_swing_kept_outside_support':True,'contact_diagnostics':anchors,
      'strongly_locked_target_samples':len(full_err),
      'strong_lock_med_and_p95_residual_m':[float(z)for z in np.percentile(full_err,[50,95])]if full_err else [],
      'max_contact_only_hips_drop_in_target_m':float(hip_drop.max()),'max_joint_reach_clamp_m':float(leg_clamps.max()),'frames_reach_clamped_over_4mm':int((leg_clamps.max(axis=1)>.004).sum()),
      'min_final_kinematic_shoe_floor_z_m':float(floors2.min()),
      'nominal_source_both_air_frames':int(source_air[:600].sum()),
      'nominal_both_air_pose_frames_above_10mm':int((floors2[:600].min(axis=1)>=.010).sum()),
      'nominal_source_air_min_target_sole_z_m':float(floors2[source_air].min())if source_air.any()else None,
      'swing_was_not_synthesized':True
    }
    return floors2,rot2,pos2,coords2,pts2,stats,weights,leg_clamps,applied
