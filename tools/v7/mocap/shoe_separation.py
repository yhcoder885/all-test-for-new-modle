"""Preserve source contact while giving the *actual* two shoe hulls positive clearance."""
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from soles import solve,swing,smooth,norm,ranges

def signed_geometry(scene,rig):
    out=[]
    for k in 'LR':
        name=f'J_Bip_{k}_Foot';head=rig.data.bones[name].head_local
        vv=[];tt=[]
        for o in scene.objects:
            if o.type!='MESH' or not o.name.startswith('V6 Gate2 Mary Jane '+k+' | '):continue
            m=o.data;ma=o.matrix_world;m.calc_loop_triangles()
            tt.extend(tuple(p+len(vv)for p in t.vertices)for t in m.loop_triangles)
            vv.extend(tuple(ma@v.co-head)for v in m.vertices)
        assert vv and tt
        out.append((np.asarray(vv,np.float64),tt))
    return out

def intersects(aa,bb,tri_a,tri_b,tree=None,full=False):
    assert len(aa)>3 and len(bb)>3
    if np.any(aa.max(0)<bb.min(0)) or np.any(bb.max(0)<aa.min(0)):return 0
    at=BVHTree.FromPolygons(aa.tolist(),tri_a,all_triangles=True,epsilon=0)
    bt=tree if tree else BVHTree.FromPolygons(bb.tolist(),tri_b,all_triangles=True,epsilon=0)
    hits=at.overlap(bt)
    return len(hits) if full else bool(hits)

def fit_gap(scene,rig,desired,pelvis,measure,soles,floors,rot,pos,coords,pads,weights):
    full=signed_geometry(scene,rig)
    points=[]
    for i,k in enumerate('LR'):
        b=f'J_Bip_{k}_Foot';W=rot[b]@coords[b][1].T
        points.append(np.einsum('fij,pj->fpi',W,full[i][0])+pos[b][:,None,:])
    p0=np.stack([np.min(p,axis=1)for p in points],axis=1)
    p1=np.stack([np.max(p,axis=1)for p in points],axis=1)
    N=len(pelvis); offsets=np.zeros((N,2,3))
    tr=[b for a,b in full]
    contact_runs=[ranges(weights[:,i]>.55) for i in range(2)]
    def support(f,side):
        return next((r for r in contact_runs[side]if r[0]<=f<r[1]),None)
    def queries(f,i):
        r=support(f,i)
        # Hard planted lock if anything persists; adjustment covers the
        # entire plateaux at one corrected world position.
        if r:
            lo,hi=r;span=np.arange(max(0,lo-4),min(N,hi+4))
            mask=np.where(span<lo,smooth((span-lo+4)/4),
                np.where(span>=hi,smooth((hi+3-span)/4),1.))
            return span,mask,r
        # Only moving feet inherit a short, eased path deviation.
        span=np.arange(max(0,f-4),min(N,f+5))
        return span,smooth((4.-np.abs(span-f))/4),None
    def overlap(f):
        if np.any(p1[f,0]+offsets[f,0]<p0[f,1]+offsets[f,1]) or np.any(p1[f,1]+offsets[f,1]<p0[f,0]+offsets[f,0]):return 0
        return intersects(points[0][f]+offsets[f,0],points[1][f]+offsets[f,1],tr[0],tr[1],full=True)
    def trial(f,a):
        j=1-a;A=points[a][f]+offsets[f,a];B=points[j][f]+offsets[f,j]
        ba=BVHTree.FromPolygons(B.tolist(),tr[j],all_triangles=True,epsilon=0)
        gap=A.mean(0)-B.mean(0);gap[2]=0.
        if np.linalg.norm(gap)<1.e-5:gap=np.array([-1. if a==0 else 1.,0.,0.])
        g=norm(gap)
        directions=[]
        # Search exact triangles, not a radius-only foot approximation.
        for deg in (0,30,-30,60,-60,90,-90,128,-128):
            r=math.radians(deg);c,s=math.cos(r),math.sin(r)
            directions.append(np.array([g[0]*c-g[1]*s,g[0]*s+g[1]*c,0.]))
        best=None
        for dr in directions:
            prev=0.
            for high in (.009,.017,.027,.043,.064,.090,.127):
                if best is not None and prev>np.linalg.norm(best):break
                if intersects(A+dr*high,B,tr[a],tr[j],tree=ba):
                    prev=high;continue
                # Bisection picks a conservative gap at the first physical
                # clear interval along a single signed swing direction.
                lo,hi=prev,high
                for _ in range(5):
                    q=(lo+hi)/2
                    if intersects(A+dr*q,B,tr[a],tr[j],tree=ba):lo=q
                    else:hi=q
                u=(hi+.0016)*dr
                if best is None or np.linalg.norm(u)<np.linalg.norm(best):best=u
                break
        return best
    before={i+1:k for i in range(N)if (k:=overlap(i))}
    events=[]
    # Address larger heel passages first, then thin margins. New contact
    # plateaus are visible to the next pass; no blind per-frame nudges.
    for round in range(5):
        coll=sorted(((i,k)for i in range(N)if (k:=overlap(i))),key=lambda q:-q[1])
        if not coll:break
        for i,old in coll:
            old=overlap(i)
            if not old:continue
            both=[support(i,j)for j in range(2)]
            if both[0] and both[1]:
                # Preserve the already-established older foot plant.
                basepref=[0,1]if both[0][0]>both[1][0]else [1,0]
            elif both[0] or both[1]:
                basepref=[1,0]if both[0]else [0,1]
            else:
                r=int(np.argmax(floors[i]))
                basepref=[r,1-r]
            found=[]
            for j in basepref:
                vv=trial(i,j)
                if vv is None:continue
                support_own=both[j]
                score=float(np.linalg.norm(vv)) + (.016 if support_own else 0.) + (.005 if j!=basepref[0]else 0.)
                found.append((score,j,vv))
                if j==basepref[0] and score<.022:break
            if not found:continue
            _,j,m=min(found,key=lambda v:v[0])
            span,win,patch=queries(i,j)
            offsets[span,j]+=win[:,None]*m
            events.append({'trigger_frame1':i+1,'opposite_shoe_pairs_at_entry':old,'moved_side':'LR'[j],
               'magnitude_mm':float(np.linalg.norm(m))*1000.,'adjusted_entire_plant_frame1':list(map(int,(patch[0]+1,patch[1])))if patch else None})
    before_ik={i+1:k for i in range(N)if (k:=overlap(i))}
    body_correction=np.zeros(N)
    ankle_world=[]
    for j,k in enumerate('LR'):
        up,kn,ft=(f'J_Bip_{k}_{q}'for q in ('UpperLeg','LowerLeg','Foot'))
        end=pos[ft]+offsets[:,j];ankle_world.append(end.copy())
        if not np.any(offsets[:,j]):continue
        h=pos[up];length=sum(np.linalg.norm(coords[a][2]-coords[b][2])for a,b in ((up,kn),(kn,ft)))-.001
        xy=np.linalg.norm((h-end)[:,:2],axis=1)
        z=np.sqrt(np.maximum(.0001,length**2-xy**2));needed=np.maximum(0.,h[:,2]-end[:,2]-z)
        body_correction=np.maximum(body_correction,np.where(np.linalg.norm(offsets[:,j],axis=1)>1e-5,needed,0.))
    # Act only at an impossible physical reach; leave original XY and foot
    # roll intact. The released foot still travels the recorded path.
    body_correction=np.clip(body_correction,0.,.018)
    pelvis[:,2]-=body_correction
    fl,ro,po,co,pl=measure(rig,desired,pelvis,soles)
    for j,k in enumerate('LR'):
        up,kn,ft=(f'J_Bip_{k}_{q}'for q in ('UpperLeg','LowerLeg','Foot'))
        l1,l2=(np.linalg.norm(co[a][2]-co[b][2])for a,b in ((up,kn),(kn,ft)))
        d=ankle_world[j]-po[ft]
        for i in np.flatnonzero(np.linalg.norm(d,axis=1)>2.e-6):
            h,m,u=(po[x][i]for x in (up,kn,ft))
            raw=desired[up][i]@np.array([0.,1.,0.])
            knee,foot,_=solve(h,ankle_world[j][i],m,l1,l2,raw)
            desired[up][i]=swing(m-h,knee-h)@desired[up][i]
            desired[kn][i]=swing(u-m,foot-knee)@desired[kn][i]
    fl,ro,po,co,pl=measure(rig,desired,pelvis,soles)
    # Actual transformed shoe triangles after the applied IK, not the trial
    # offsets which would be false evidence if the max reach clamped.
    for i,k in enumerate('LR'):
        b=f'J_Bip_{k}_Foot';W=ro[b]@co[b][1].T
        points[i]=np.einsum('fij,pj->fpi',W,full[i][0])+po[b][:,None,:]
    p0=np.stack([np.min(p,axis=1)for p in points],axis=1);p1=np.stack([np.max(p,axis=1)for p in points],axis=1)
    real=np.asarray(offsets)
    offsets=np.zeros_like(real)
    after={i+1:k for i in range(N)if (k:=overlap(i))}
    movement=np.linalg.norm(real,axis=2)
    info={'original_evaluated_shoes_clash_frames':before,
          'remaining_pose_pair_clash_after_horizontal_probes_before_ik':before_ik,
          'actual_actor_sole_hull_intersections_after_solving_pose':after,
          'practically_grounded_min_sole_mm':float(fl.min()*1000),
          'changed_contact_cues_only_frames':int((movement[:600].max(axis=1)>.001).sum()),
          'maximum_local_xy_reach_revision_mm':float(movement.max()*1000.),
          'max_extra_contact_height_adjustment_mm':float(body_correction.max()*1000.),
          'events':events,'held_contact_reanchors_positions_not_per_frame_slip':True}
    return fl,ro,po,co,pl,info,real
