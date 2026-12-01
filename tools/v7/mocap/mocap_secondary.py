"""Physical secondary pose layers driven by the bound human FK, not a synthetic body clip."""
from collections import Counter
import math,re
import numpy as np
from mathutils import Vector,Quaternion,Matrix
from soles import smooth,norm,ranges

Z=np.array((0.,0.,1.))
X=np.array((1.,0.,0.))
Y=np.array((0.,1.,0.))

def mat(q):
    return np.asarray(q,dtype=np.float64)

def qmat(a,rad):
    return mat(Quaternion(Vector(norm(a).tolist()),float(rad)).to_matrix())

def body(rots,poses,coords,n):
    return rots[n]@coords[n][1].T,poses[n],coords[n][2]

def yaws(q):
    return np.unwrap(np.arctan2(q[:,0,1],q[:,1,1]))

def lag(v,i,frames):
    return v[i]-v[max(0,i-frames)]

def accel(positions):
    a=np.zeros_like(positions)
    a[1:-1]=(positions[2:]-2*positions[1:-1]+positions[:-2])*900.
    a[0]=a[1];a[-1]=a[-2]
    return np.clip(a,-11.,11.)

def time_response(a,weight=.32):
    out=a.copy()
    for i in range(1,len(a)):out[i]=(1-weight)*out[i-1]+weight*a[i]
    return out

def beam_nearest(p,a,b):
    d=b-a; mag=np.dot(d,d)
    t=np.clip(np.dot(p-a,d)/max(mag,1e-12),0.,1.)
    return a+d*t
def beam_dist(p,a,b):
    return float(np.linalg.norm(p-beam_nearest(p,a,b)))

def skirt_radial(n):
    sign=1. if '_R_'in n else -1.
    if 'Front'in n:return norm(np.array([sign*.54,+.83,0.]))
    if 'Back'in n:return norm(np.array([sign*.54,-.83,0.]))
    return X*sign

def recover_local(rig,trans,new,rots,poses,coords):
    bs={}
    for n in new:
        p,R0,T0=coords[n]
        Rp,Tp=coords[p][1:]
        parent_current=rots[p]
        basis_R=(R0.T@Rp)@np.swapaxes(parent_current,1,2)@rots[n]
        basis_T=np.einsum('ab,fbc,fc->fa',R0.T@Rp,np.swapaxes(parent_current,1,2),poses[n]-poses[p])-((T0-Tp)@R0)
        out=[]
        for r in basis_R:
            q=Matrix(r.tolist()).to_quaternion()
            if out and q.dot(out[-1])<0:q.negate()
            out.append(q)
        bs[n]=(np.asarray([list(q)for q in out]),basis_T)
    return bs

def cloth_and_hair(rig,rotation,position,coords):
    """Compute absolute authored secondary fields on physical points then bake to existing bones."""
    R=rotation.copy();P=position.copy();F=len(P['J_Bip_C_Hips'])
    sec=[]
    torso,pel,rel=body(R,P,coords,'J_Bip_C_Hips')
    chest,pc,ch0=body(R,P,coords,'J_Bip_C_UpperChest')
    head,ph,hd0=body(R,P,coords,'J_Bip_C_Head')
    theta=yaws(torso);neck_yaw=yaws(head)
    push=time_response(accel(pel),.48)
    whip=time_response(accel(ph),.36)
    skirt=sorted([b.name for b in rig.data.bones if re.fullmatch(r'J_Sec_[LR]_Skirt(?:Back|Front|Side)(?:_end)?_01',b.name)],
        key=lambda n:('_end' in n,n))
    hair=sorted([(b.name,*map(int,h.groups()))for b in rig.data.bones if (h:=re.fullmatch(r'J_Sec_Hair(\d+)_(\d+)',b.name)) and 9<=int(h.group(2))<=19],
      key=lambda v:(v[1],v[2]))
    lengths={'skirts':{},'hair':{}}
    for n in skirt:
        ps=np.empty((F,3));rs=np.empty((F,3,3));m=[]
        parent,Q,T=coords[n];tail='_end_'in n
        rad=skirt_radial(n);nom=float(rad@T)
        for f in range(F):
            w=torso[f];lat=w@rad
            limbs=[];front=[]
            for side in 'LR':
                s=P[f'J_Bip_{side}_UpperLeg'][f];e=P[f'J_Bip_{side}_LowerLeg'][f]
                q=w.T@(e-pel[f])+rel
                front.append(float(smooth((q[1]-.186)/.112)*smooth((q[2]-.555)/.11)))
                for frac in (.18,.32,.48,.63,.78,.94):
                    p=w.T@(s+frac*(e-s)-pel[f])+rel
                    if .60<p[2]<.900 and (rad@p)>nom*.25:
                        limbs.append(float(rad@p)+(.069 if frac<.47 else .060))
            required=max(0.,(max(limbs)-nom)if limbs else 0.)
            turn=float(np.clip(abs(lag(theta,f,4))*1.75,0.,1.))
            inertia=float(np.clip(-(lat@push[max(0,f-2)])*.005,-.025,.032))
            depth=(np.clip(required*1.11+.023+.023*turn+inertia,.008,.197)
              if tail else np.clip(required*.36+.008+.012*turn+.3*inertia,.004,.067))
            if 'Front' in n:
                depth+=max(front)*(.089 if tail else .029)
            force=np.clip(required*.93+turn*.21+.018,.01,.40)*(1. if tail else .52)
            local=qmat(np.cross(rad,Z),force)
            yaw=qmat(Z,np.clip(-lag(theta,f,4)*(.25 if tail else .12),-.135,.135))
            root=pel[f]+w@(T-rel)
            if tail:
                _,P_q,P_t=coords[parent]
                root=P[parent][f]+R[parent][f]@(P_q.T@(T-P_t))
            p=root+lat*depth+Z*(.010*turn+.065*required if tail else .012*required)
            Rf=w@yaw@local@Q
            ps[f]=p;rs[f]=Rf;m.append(float(depth))
        R[n]=rs;P[n]=ps;sec.append(n)
        lengths['skirts'][n]={'max_tail_radial_displacement_mm':1000*max(m)}
    for n,depth,chain in hair:
        p0,Q,T=coords[n]
        rs=np.empty((F,3,3));ps=np.empty((F,3))
        moved=[]
        # Crown/root stays head-attached; the moving body of the hair starts
        # at subsequent existing bones. Distinct delays preserve inertia.
        delay=min(6,2+depth)
        kind=1 if 9<=chain<=14 else (2 if chain in (18,19) else 0)
        coeff=float(smooth((depth-.60)/3.40))
        # The forehead arcs and main crown are not deformed; long side locks
        # use their original head axis but the lower sweep follows outer arm.
        if chain==17:continue
        side=-1. if T[0]<0 else 1.
        whead=(1.,.61,.30,.15,.10,.08,.065)[min(depth-1,6)] if kind==1 else max(.22,1.-.18*(depth-1))
        if kind==0:whead=1.
        for f in range(F):
            w=chest[f];h=head[f]
            head_origin=ph[f]+h@(T-hd0)
            chest_origin=pc[f]+w@(T-ch0)
            pose=(1-whead)*chest_origin+whead*head_origin
            wc=Matrix(w.tolist()).to_quaternion().slerp(Matrix(h.tolist()).to_quaternion(),float(whead))
            # Force terms are only lower-bone refinements: the true actor's
            # abrupt hand/torso motion remains at the human time samples.
            yaw_rate=lag(neck_yaw,f,delay)
            off= -w.T@whip[max(0,f-delay)] * .0039 * coeff
            off=np.clip(off,-.031,.031)
            off[2]*=.48
            if kind==1:
                off[1]-=coeff*(.029+.035*min(1.,abs(yaw_rate)*1.55))
                off[0]+=side*coeff*(.012+.017*abs(yaw_rate))
            if kind==2:
                off[0]+=side*coeff*(.012+.028*min(1.,abs(yaw_rate)))
                off[1]-=.031*coeff
            probe=pose+w@off
            if chain==9 and depth>=2:
                # The model's left lower pinna bridge sits forward of the
                # helper centreline. Test the actual geometric neighborhood.
                a,b,c=(P[f'J_Bip_L_{x}'][f]for x in ('UpperArm','LowerArm','Hand'))
                near=probe+w@np.array([-.006,+.045,+.034])
                risk=min(beam_dist(near,a,b),beam_dist(near,b,c))
                lift=float(smooth((.164-risk)/.121))
                # Airborne cross steps raise the sleeve into the previously
                # unweighted pony outer lock. Let the lower knot body lag to
                # the outside as the real arm crosses, not through its fabric.
                fore=beam_dist(probe+w@np.array([-.036,+.047,-.011]),a,b)
                slip=float(smooth((.134-fore)/.103))
                off[1]-=(.028+.079*lift)*coeff
                off[0]-=(.042*lift+.047*slip)*coeff
                probe=pose+w@off
            if depth>=2:
                for lid in 'LR':
                    a,b,c=(P[f'J_Bip_{lid}_{x}'][f]for x in ('UpperArm','LowerArm','Hand'))
                    dist=min(beam_dist(probe,a,b)-.075,beam_dist(probe,b,c)-.057,
                             float(np.linalg.norm(probe-c))-.053)
                    if dist<.032:
                        extra=float(np.clip((.032-dist)*coeff,0.,.076))
                        if kind:
                            off[1]-=.82*extra;off[0]+=side*.43*extra
                        else:
                            off[0]+=side*.79*extra;off[1]+=.51*extra
            ps[f]=pose+w@off
            arc=qmat(Z,np.clip(-yaw_rate*coeff*(.65 if kind else .21),-.35,.35))
            curve=qmat(X,np.clip(off[1]*5.0,-.29,.20))
            rs[f]=mat(wc.to_matrix())@arc@curve@Q
            if chain==9 and depth in (6,7):
                # Real leading lower overpass tip is >20cm from the original
                # bone head. Use its observed V6 rest world coordinates,
                # not the invisible end-bone position as the collision proxy.
                probe_rest=np.array([-.218,-.105,1.274],np.float64)
                test=ps[f]+rs[f]@Q.T@(probe_rest-T)
                a,b,c=(P[f'J_Bip_L_{x}'][f]for x in ('UpperArm','LowerArm','Hand'))
                nearby=min((beam_nearest(test,a,b),beam_nearest(test,b,c)),
                            key=lambda p:float(np.linalg.norm(test-p)))
                margin=test-nearby
                d=float(np.linalg.norm(margin))
                if d<.127:
                    goal=float(np.clip((.112-d)*1.18,0.,.067))
                    amount=goal*float(smooth((.127-d)/.052))
                    direction=norm(margin)
                    ps[f]+=amount*direction
            if chain in (13,14) and depth in (5,6):
                # Three independently read real skirt-length hair vertices,
                # from the signed right-hand waterfall/filigree shell.
                points=([(.184,-.140,1.115)] if chain==13 else [(.174,-.136,1.134),(.159,-.135,1.175)])
                a,b,c=(P[f'J_Bip_R_{x}'][f]for x in ('UpperArm','LowerArm','Hand'))
                prs=[]
                for rr in points:
                    ww=ps[f]+rs[f]@Q.T@(np.array(rr,np.float64)-T)
                    near=min((beam_nearest(ww,a,b),beam_nearest(ww,b,c)),
                             key=lambda p:float(np.linalg.norm(ww-p)))
                    dvec=ww-near
                    dis=float(np.linalg.norm(dvec))
                    if dis<.135:
                        amount=float(np.clip((.110-dis)*1.25,0.,.074))*float(smooth((.135-dis)/.054))
                        prs.append((amount,dvec))
                if prs:
                    amount,dv=max(prs,key=lambda p:p[0]);ps[f]+=amount*norm(dv)
            moved.append(float(np.linalg.norm(off)))
        R[n]=rs;P[n]=ps;sec.append(n)
        lengths['hair'][n]= {'source_inertial_lag_frames':delay,'maximum_role_local_displacement_mm':max(moved)*1000}
    return recover_local(rig,R,sec,R,P,coords),lengths
def digits(rig,rots,poses,coords):
    out={};proof={}
    ps=poses['J_Bip_C_Hips'];head=poses['J_Bip_C_Head']
    F=len(ps)
    roles=('Thumb','Index','Middle','Ring','Little')
    degrees={
       'spread':[9,8,8,12,17],
       'fist':[34,72,77,81,84],
       'point':[37,0,69,73,76],
       'hip':[22,27,28,39,49],
       'vee':[23,0,3,67,73]}
    for side in 'LR':
        pre=f'J_Bip_{side}_';wrist=poses[pre+'Hand'];elbow=poses[pre+'LowerArm'];shoulder=poses[pre+'UpperArm']
        v=np.linalg.norm(np.gradient(wrist,axis=0)*30.,axis=1)
        rel=wrist-ps
        ext=np.linalg.norm(wrist-shoulder,axis=1)
        fisty=smooth((time_response(v,.49)-1.30)/1.74)
        hip=smooth((.303-np.linalg.norm(rel,axis=1))/.101)
        above=smooth((wrist[:,2]-head[:,2]+.112)/.184)
        point=above*smooth((ext-.265)/.147)*smooth((2.39-v)/1.45)
        d=np.linalg.norm((wrist-head)[:,:2],axis=1)
        vee=smooth((.26-d)/.19)*above*.74
        true_crest=int(np.argmax(wrist[:,2]-ps[:,2]))
        authored_vee=smooth((11.0-np.abs(np.arange(F)-true_crest))/8.0)
        vee=np.maximum(vee,authored_vee*.93)
        # Distinguish authored fingers on source-driven arm hits. Clip has
        # no source finger track; styles and their semantic predicates are disclosed.
        B=np.vstack([np.ones(F)*.44,fisty*(1-hip),point*(1-vee),hip*1.70,vee*1.38]).T
        B=B/(B.sum(axis=1,keepdims=True));roleName=np.asarray(list(degrees))
        labels=roleName[B.argmax(axis=1)]
        proof[side]={'source_has_no_finger_dofs':True,
           'human_gesture_response_curve_frame_counts':dict(Counter(str(k)for k in labels)),
           'dominant_style_ranges_frame1':{str(k):[[a+1,b]for a,b in ranges(labels==k)]for k in roleName}}
        for i,role in enumerate(roles):
            for h in (1,2,3):
                n=pre+role+str(h)
                _par,rest,Q0=coords[n]
                if h<3:
                    long=norm(coords[pre+role+str(h+1)][2]-Q0)
                else:long=norm(Q0-coords[pre+role+'2'][2])
                axis=np.cross(long,-Z)
                if role=='Thumb':axis=np.cross(long,norm(np.array([0.,-.15,-1.])))
                axis=rest.T@norm(axis)
                twist=([.70,.88,.57]if role=='Thumb' else [.61,1.01,.69])[h-1]
                mix=B@np.asarray([degrees[k][i]for k in degrees])*twist*math.pi/180
                quats=np.asarray([list(Quaternion(Vector(axis.tolist()),float(p)))for p in mix])
                out[n]=(quats,np.zeros((F,3)))
    return out,proof
