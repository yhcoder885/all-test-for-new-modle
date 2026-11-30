"""15s original baked choreography for the signed Suzu Gate3 meshes."""
from __future__ import annotations
import argparse,hashlib,json,math,os,re,sys
from collections import defaultdict
from pathlib import Path
import bpy
from mathutils import Matrix, Quaternion, Vector

here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]
import choreography as ch
from sculpt_hair import geom_hash,rig_hash
from motion_clearance import corrective_skins,skirt_direction,world_rest_digest

INPUT='9cab3333a6a69f4fd3e6d9f3e26d9f101716878b9ea095194f0a949a7787277d'
OUT='suzu_v6_gate4'
V=Vector
Z=V((0,0,1))
Y=V((0,1,0))
X=V((1,0,0))

def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()

def qrot(ax,degree):return Quaternion(ax,math.radians(degree))
def azi(degree):return qrot(Z,degree)
def M(q,p):return Matrix.LocRotScale(p,q,(1.,1.,1.))
def dot_deg(a,b):return math.degrees(a.angle(b))
def signature(actions):
    h=hashlib.sha256()
    for a in sorted(actions,key=lambda q:q.name):
        h.update(a.name.encode())
        for f in a.fcurves:
            h.update((f.data_path+str(f.array_index)+f.extrapolation).encode())
            for k in f.keyframe_points:
                h.update(repr((k.co[:],k.handle_left[:],k.handle_right[:],k.interpolation)).encode())
    return h.hexdigest()

class Skeleton:
    def __init__(self,rig):
        self.bs=list(rig.data.bones)
        self.order=[b.name for b in self.bs]
        self.parents={b.name:(b.parent.name if b.parent else None)for b in self.bs}
        self.rest={b.name:b.matrix_local.copy()for b in self.bs}
        self.rel={b.name:(b.parent.matrix_local.inverted()@b.matrix_local if b.parent else b.matrix_local.copy())for b in self.bs}
        self.inv={k:m.inverted()for k,m in self.rel.items()}
        self.finger=[n for n in self.order if re.search('_(Index|Middle|Ring|Little|Thumb)[123]$',n)]
        self.hair={n:tuple(map(int,m.groups()))for n in self.order if (m:=re.fullmatch(r'J_Sec_Hair(\d+)_(\d+)',n))}
        self.skirt=[n for n in self.order if re.fullmatch(r'J_Sec_[LR]_Skirt(?:Front|Side|Back)(?:_end)?_01',n)]
        self.footverts={}
        for side in 'LR':
            obs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('V6 Gate2 Mary Jane '+side+' | ') and
                any(k in o.name for k in ('welt','block heel','vamp'))]
            raw=[o.matrix_world@v.co for o in obs for v in o.data.vertices]
            assert len(raw)>=1000
            self.footverts[side]=(raw,[p for p in raw if p.y>.084 and p.z<-.024])
    def bone_dist(self,a,b):return (self.rest[a].translation-self.rest[b].translation).length

class Pose:
    def __init__(self,rig):self.s=rig;self.o={}
    def world(self,name):
        if name in self.o:return self.o[name]
        p=self.s.parents[name]
        return self.world(p)@self.s.rel[name] if p else self.s.rel[name].copy()
    def at(self,n):return self.world(n).translation
    def turn(self,n,quat):
        p=self.world(n);self.o[n]=M(quat@p.to_quaternion(),p.translation);return self.o[n]
    def anat(self,n,angles,basis):
        r=(qrot(Z,angles[2])@qrot(Y,angles[1])@qrot(X,angles[0]))
        return self.turn(n,basis@r@basis.inverted())
    def aim(self,n,joint,target):
        a=self.world(n);ob=a.to_quaternion()
        local=self.s.rel[joint].translation
        rot=(ob@local).rotation_difference(target-a.translation)
        self.o[n]=M(rot@ob,a.translation)
        return self.o[n]
    def bake(self):
        g={};out={}
        for k in self.s.order:
            p=self.s.parents[k]
            rest=self.s.rel[k]
            g[k]=self.o.get(k,(g[p]@rest if p else rest))
            if k in self.o:out[k]=self.s.inv[k]@(g[p].inverted()@g[k] if p else g[k])
        return out

def one_foot(sk,side,t):
    mx,my,h,yaw,roll,on,mode=ch.foot(side,t)
    pitch=qrot(X,roll);rot=azi(yaw)@pitch
    vs,fore=sk.footverts[side]
    minz=min((pitch@p).z for p in vs)
    rr=[pitch@p for p in fore]
    wz=min(p.z for p in rr)
    # The fore-sole contact follows the heel/toe roll over a real extremum
    # manifold. The chosen contact remains stationary on a plant or pivot.
    near=[(p,math.exp(-max(0.,p.z-wz)/.0009)) for p in rr if p.z-wz<.007]
    anchor=azi(yaw)@(sum((p*v for p,v in near),V())/sum(w for p,w in near))
    xyz=V((mx-anchor.x,my-anchor.y,h-minz))
    b='J_Bip_'+side+'_Foot'
    abs_mat=M(rot,xyz)@sk.rest[b]
    return abs_mat,{'planted':on,'mode':mode,'target_contact_xy_and_min_sole_z_m':[mx,my,h],
                    'heel_roll_deg':roll,'facing_deg_unwrapped':yaw,
                    'local_rolled_contact_centroid':list(anchor),'actual_min_sole_z_m':h}

def two_joint(rig,p,n0,n1,n2,end,pole,minimum_fold=.012):
    a=p.at(n0);d=V(end)-a
    L=rig.bone_dist(n0,n1);l=rig.bone_dist(n1,n2)
    raw=d.length
    cl=ch.clamp(raw,abs(L-l)+.017,L+l-minimum_fold)
    n=d.normalized()
    bend=V(pole)-n*V(pole).dot(n)
    if bend.length<.001:bend=n.cross(X if abs(n.x)<.8 else Y)
    bend.normalize()
    k=(L*L+cl*cl-l*l)/(2*cl)
    height=math.sqrt(max(0.,L*L-k*k))
    middle=a+n*k+bend*height;stop=a+cl*n
    p.aim(n0,n1,middle);p.aim(n1,n2,stop)
    return stop,middle,raw-cl

def frame_axis(direction,palm):
    x=direction.normalized()
    y=palm-y_projection(palm,x)
    if y.length<.003:y=Y-y_projection(Y,x) if abs(x.y)<.8 else Z-y_projection(Z,x)
    y.normalize();z=x.cross(y).normalized()
    y=z.cross(x).normalized()
    return Matrix((x,y,z)).transposed()
def y_projection(a,b):return b*a.dot(b)

def hinge_alignment(sk,p,b,axis,right,limit):
    # Following a world-space foot has to include anatomical shin twist,
    # not only point IK. Twist the local anatomical right around its real
    # long axis and never deflect the solved calf or change the foot target.
    w=p.world(b).to_quaternion()@sk.rest[b].to_quaternion().inverted()
    a=w@X;a-=axis*a.dot(axis)
    c=right-axis*right.dot(axis)
    if min(a.length,c.length)<.005:return
    a.normalize();c.normalize()
    t=math.degrees(math.atan2(axis.dot(a.cross(c)),a.dot(c)))
    p.turn(b,qrot(axis,ch.clamp(t,-limit,limit)))

def set_wrist(sk,p,side,wu,direction,palm,foredir):
    b='J_Bip_'+side+'_Hand';child='J_Bip_'+side+'_Middle1'
    base=((sk.rest[child].translation-sk.rest[b].translation).normalized())
    d=direction.normalized()
    lim=math.radians(31.)
    de=foredir.angle(d)
    if de>lim:d=foredir.slerp(d,lim/de)
    first=frame_axis(base,Z)
    target=frame_axis(d,palm)
    r=(target@first.transposed()).to_quaternion()
    p.o[b]=M(r@sk.rest[b].to_quaternion(),wu)

def finger_art(sk,p,side,t,star):
    sg=1 if side=='R'else-1;styles=ch.gesture(side,t)
    kstyle=dict(zip(('Thumb','Index','Middle','Ring','Little'),styles))
    written={}
    for n in sk.finger:
        if not n.startswith('J_Bip_'+side+'_'):continue
        c=re.search(r'_(Index|Middle|Ring|Little|Thumb)([123])$',n);kind,j=c[1],int(c[2])
        sn='J_Bip_'+side+'_'+kind+str(2 if j==1 else 3)
        mn='J_Bip_'+side+'_'+kind+str(j if j<3 else 2)
        d=(sk.rest[sn].translation-sk.rest[mn].translation).normalized()
        fold=V((sg*.14,-.74,-.66)) if kind=='Thumb'else -Z
        ax=d.cross(fold).normalized();b=p.world(n).to_quaternion()@sk.rest[n].to_quaternion().inverted()
        curl=kstyle[kind][j-1]+1.4*math.sin(t*5.67+j*.74+len(kind)*.40)
        spread=sg*kstyle[kind][-1] if j==1 else 0.
        p.turn(n,b@qrot(Z,spread)@qrot(ax,curl)@b.inverted());written[n]=[curl,spread]
    return written

def solve(sk,t):
    x,y,z,yaw,bank,pitch,twist,spot,headbank=ch.torso(t)
    face=azi(yaw)
    ft={side:one_foot(sk,side,t)for side in 'LR'}
    assert any(p[1]['planted'] for p in ft.values()),t
    speed=math.degrees((math.radians(ch.heading(t+.030))-math.radians(ch.heading(t-.030)))/.060)
    turn=ch.clamp(abs(speed)/148,0.,1.12)
    soft_lean=ch.pulse(t,5.67,.41)*4
    def structural(root_z):
        p=Pose(sk)
        p.o['Root']=M(face,V((x,y,root_z)))@sk.rest['Root']
        p.anat('J_Bip_C_Hips',(pitch*.55,bank*.67,twist*.55),face)
        p.anat('J_Bip_C_Spine',(-pitch*.31,-bank*.30,-tu*.34),face)
        p.anat('J_Bip_C_Chest',(pitch*.79+1.3, -bank*.63+soft_lean,-tu*.63),face)
        p.anat('J_Bip_C_UpperChest',(-pitch*.77,bank*.37,-twist*.34),face)
        p.anat('J_Bip_C_Neck',(2.1+.74*math.sin(t*2.9),headbank*.30,spot*.25),face)
        p.anat('J_Bip_C_Head',(-1.7+2.45*math.sin(t*2.25+.45),headbank*.70,spot*.75),face)
        return p
    tu=twist
    p=structural(0.)
    zmax=[]
    for side in 'LR':
        up,kn,fo=('J_Bip_'+side+'_'+v for v in ('UpperLeg','LowerLeg','Foot'))
        a=p.at(up);f=ft[side][0].translation
        L=sk.bone_dist(up,kn)+sk.bone_dist(kn,fo)-.010
        v=f-a
        v.z=0.
        zmax.append(f.z+math.sqrt(max(.020,L*L-v.length_squared))-a.z)
    # Only the pelvis yields when a planted contact reaches extension.
    # The sole constraints do not move or let knees hyperextend.
    pressed=min(z,*zmax)
    p=structural(pressed)
    legs={};arms={}
    for side in 'LR':
        sg=1 if side=='R'else-1
        up,kn,fo=('J_Bip_'+side+'_'+v for v in ('UpperLeg','LowerLeg','Foot'))
        fpos=ft[side][0].translation
        fq=azi(ft[side][1]['facing_deg_unwrapped'])
        pole=face@V((sg*.22,.31,-.12))+fq@V((sg*.092,1.05,0.))
        solved,knee,error=two_joint(sk,p,up,kn,fo,fpos,pole,.007)
        if (solved-fpos).length>.0020:
            raise ValueError(f'Leg reach at t={t:.4f} {side}: {(solved-fpos).length}')
        hinge_alignment(sk,p,up,(knee-p.at(up)).normalized(),fq@X,52.)
        p.aim(kn,fo,fpos)
        hinge_alignment(sk,p,kn,(fpos-knee).normalized(),fq@X,74.)
        p.o[fo]=ft[side][0]
        legs[side]={**ft[side][1],'hip':list(p.at(up)),'knee':list(knee),'ankle':list(fpos),
                    'ik_end_error_m':(fpos-solved).length,
                    'knee_bend_deg':dot_deg((knee-p.at(up)).normalized(),(fpos-knee).normalized())}
    # Six skirt roots follow pelvis, with a second layer of delayed swing;
    # unlike the raw rig parentage, rising thighs do not carry the waistband.
    center=p.world('J_Bip_C_Hips')
    warp=center@sk.rest['J_Bip_C_Hips'].inverted()
    inv=warp.inverted()
    yaw_lag=ch.heading(t)-ch.heading(t-.153)
    limb_planes=[]
    for side in 'LR':
        h,k=inv@V(legs[side]['hip']),inv@V(legs[side]['knee'])
        for at in (.722,.758,.794):
            v=h.lerp(k,ch.clamp((h.z-at)/max(.010,h.z-k.z)))
            limb_planes.append(V((v.x,v.y,0.)))
    moving_skirt={}
    for n in sk.skirt:
        ss=1 if '_R_'in n else -1
        side='R'if ss>0 else 'L'
        raw=sk.rest[n]
        vec=raw.translation-sk.rest['J_Bip_C_Hips'].translation
        radial=skirt_direction(n)
        tail='_end_'in n
        if not tail:base=warp@raw
        else:base=p.world(sk.parents[n])@sk.rel[n]
        swing=(legs[side]['target_contact_xy_and_min_sole_z_m'][2]*26)
        wobble=math.sin((t-.139)*7.9-ss*.77+(1.4 if tail else .00))
        fade=1.-ch.s((t-14.52)/.45)
        r0=V((raw.translation.x,raw.translation.y,0.)).dot(radial)
        required=max(0.,max(radial.dot(v)for v in limb_planes)+.089-r0)
        req=.028+.031*turn + min(.112,required*1.25) if tail else min(.015,required*.22)
        lift=(1.5+9.8*turn+3.8*wobble*fade+swing)*(1.17 if tail else .85)
        orient=face@qrot(V((radial.y,-radial.x,0.)),lift)@face.inverted()
        gy=azi(-yaw_lag*(.37 if tail else .18))
        fan=(face@radial)*req + Z*(.009*turn+.005*wobble*fade if tail else .001)
        p.o[n]=M(gy@orient@base.to_quaternion(),base.translation+fan)
        moving_skirt[n]=req
    for side in 'LR':
        sg=1 if side=='R'else-1
        tar,d,n,star=ch.hands(side,t)
        root_delta=V((x,y,pressed))
        target=face@V(tar)+root_delta
        up,el,ha=('J_Bip_'+side+'_'+v for v in ('UpperArm','LowerArm','Hand'))
        shoulder='J_Bip_'+side+'_Shoulder'
        shr=ch.pulse(t,1.16 if sg>0 else 2.1,.44)*4.0 + ch.pulse(t,14.38,.68)*2.55*(sg>0)
        side_push=.72+1.3*ch.s((tar[2]-1.28)/.26)
        # Elbows face down and outward, never forearm-flipped. The star hand
        # shows its palm rather than putting a forearm through the face.
        pole=face@V((sg*side_push,-.16+.32*star,-1.28))
        sol0,e0,unused=two_joint(sk,p,up,el,ha,target,pole,.029)
        elevation=dot_deg((e0-p.at(up)).normalized(),-Z)
        del p.o[up],p.o[el]
        lift=min(16.,9.5*ch.s((elevation-16.)/28.)+6.5*ch.s((elevation-44.)/49.)+shr)
        p.anat(shoulder,(-2.8*star,-sg*lift,-sg*(.23*lift+1.3*star)),face)
        solved,e,delta=two_joint(sk,p,up,el,ha,target,pole,.029)
        fwd=(solved-e).normalized()
        _,dd,nn,_=ch.hands(side,t-.091)
        raw_dir=face@V(d).lerp(V(dd),.68)
        raw_palm=face@V(n).lerp(V(nn),.65)
        ground=ch.s((tar[2]-1.018)/.41)
        palm=raw_palm.lerp(face@V((-sg*.46,.29,.12+.37*ground)),.25)
        set_wrist(sk,p,side,solved,raw_dir.lerp(fwd,.36),palm,fwd)
        digits=finger_art(sk,p,side,t,star)
        arms[side]={'actual_upper_arm_elevation_deg':dot_deg((e-p.at(up)).normalized(),-Z),
                    'clavicle_elevation_deg':lift,'shoulder':list(p.at(up)),'finger_flex_and_splay_deg':digits,
                    'elbow':list(e),'wrist':list(solved),'reach_clamp_m':delta,
                    'elbow_bend_deg':dot_deg((e-p.at(up)).normalized(),(solved-e).normalized())}
    # Hair uses differently damped chains and two delayed launches. Keep the
    # crown rigidly attached; the lower waterfall and pony independently sweep.
    neckbind=p.world('J_Bip_C_Head')@sk.rest['J_Bip_C_Head'].inverted()
    drapebind=p.world('J_Bip_C_UpperChest')@sk.rest['J_Bip_C_UpperChest'].inverted()
    chestq=drapebind.to_quaternion();headq=neckbind.to_quaternion()
    bowdelay=.164
    ease_out=1.0-ch.s((t-14.54)/.43)
    p.anat('J_Sec_Hair1_19',(4.9*ease_out*math.sin(6.15*(t-bowdelay))+6.9*turn,
              -.21*(ch.heading(t)-ch.heading(t-bowdelay)),5.2*turn),headq)
    moving_hair={}
    for n,(depth,chain) in sk.hair.items():
        if not (9<=chain<=14):continue
        hdelay=.110+.016*min(5,depth)
        sec=math.sin((t-hdelay)*7.1-depth*.67+chain*.49)
        sat=1.-ch.s((t-14.55)/.45)
        drop=ch.heading(t)-ch.heading(t-hdelay)
        scale=ch.s((depth-.10)/3.5);sg=-1 if chain<=11 else 1
        sg2=ch.s(abs(chain-11)/3)
        lag=-drop*(.47+(.14 if chain==9 else 0.))*scale
        h=sk.rest[n];pr=h.translation
        wt=(.88,.43,.15,.065,.034,.018,.010)[depth-1]
        base=(drapebind@pr).lerp(neckbind@pr,wt)
        q=(chestq.slerp(headq,wt)@h.to_quaternion())
        dz=scale*(.010*sec*sat+(.034 if chain==9 else .023)*turn)
        dy=scale*(.032+.046*turn + .010*sec*sat)+sg2*.011*ch.s((depth-1.5)/2.5)
        dx=scale*(sg*sg2*(.013+.019*turn)+.009*sec*sat)
        q=azi(lag)@face@qrot(X,-7.*turn*scale-4.3*sec*scale*sat)@qrot(Y,sg*scale*turn*9.)@face.inverted()@q
        p.o[n]=M(q,base+face@V((dx,-dy,dz)))
        moving_hair[n]=[hdelay,dx,dy,dz]
    row={'t':t,'root_xy_and_floor_offset_m':[x,y,pressed],'pelvis_bank_deg':bank,'countertwist_deg':twist,
         'yaw_degrees_unwrapped':yaw,'head_spot_in_process_deg':spot,'spin_rate_deg_s':speed,
         'legs':legs,'arms':arms,'face_weights':ch.expression(t),
         'skirt_radial_clearance_m':moving_skirt,'hair_delay_and_displacements':moving_hair,'bow_relative_delay_s':bowdelay}
    return p.bake(),row

def reduction(vectors,tolerance):
    # Shared quaternion sample times preserve rotation continuity. Animated
    # native vertices are still independently evaluated at every one of 450
    # source frames; the file skips the redundant mathematically close knots.
    ready={0,len(vectors)-1}; stack=[(0,len(vectors)-1)]
    eps=tolerance*tolerance
    while stack:
        l,r=stack.pop()
        a,b=vectors[l],vectors[r]
        j=-1;best=eps
        for i in range(l+1,r):
            m=(i-l)/(r-l)
            d=sum((c-(av+(bv-av)*m))**2 for c,av,bv in zip(vectors[i],a,b))
            if d>best:best=d;j=i
        if j>=0:
            stack.extend(((l,j),(j,r)));ready.add(j)
    return sorted(ready)

def curve(action,channel,index,vec,retain):
    fc=action.fcurves.new(data_path=channel,index=index)
    fc.keyframe_points.add(len(retain))
    vals=[v for i in retain for v in (float(i+1),vec[i])]
    fc.keyframe_points.foreach_set('co',vals)
    for k in fc.keyframe_points:k.interpolation='LINEAR'
    fc.update()

def create_actions(rig,sk,face):
    a=bpy.data.actions.new(ch.NAME);b=bpy.data.actions.new(ch.FACE_NAME)
    a.use_fake_user=True;b.use_fake_user=True
    track=defaultdict(list);old={};rows=[];morph=defaultdict(list)
    for f in range(1,ch.SAMPLES+2):
        # Frame451 is a duration-encoding endpoint only; display frames 1..450.
        t=min(f-1,ch.SAMPLES-1)/ch.FPS
        output,row=solve(sk,t);row['blender_frame']=f
        if f<=ch.SAMPLES:rows.append(row)
        for name,off in output.items():
            q=off.to_quaternion()
            if name in old:q.make_compatible(old[name])
            old[name]=q.copy()
            track[(name,'rotation_quaternion')].append(tuple(q))
            track[(name,'location')].append(tuple(off.translation))
        for key,w in row['face_weights'].items():morph[key].append(w)
    location_allow={'Root',*sk.skirt,*sk.hair}
    for (name,chtype),vv in track.items():
        assert len(vv)==ch.SAMPLES+1,(name,chtype,len(vv))
        pbone=rig.pose.bones[name];pbone.rotation_mode='QUATERNION'
        if chtype=='location' and name not in location_allow:
            tol=max(V(v).length for v in vv)
            assert tol<.000035,(name,tol)
            continue
        limited=reduction(vv,.00010 if chtype=='location'else .00034)
        for i,v in enumerate(zip(*vv)):curve(a,pbone.path_from_id(chtype),i,list(v),limited)
    for key,v in sorted(morph.items()):
        p=face.data.shape_keys.key_blocks[key].path_from_id('value')
        curve(b,p,0,v,reduction([(x,)for x in v],.0010))
    rig.animation_data.action=a
    face.data.shape_keys.animation_data.action=b
    return a,b,rows

def build(args):
    src=Path(args.input).resolve()
    if sha(src)!=INPUT:raise ValueError('Stage4A begins only on signed Gate3')
    bpy.ops.wm.open_mainfile(filepath=str(src))
    s=bpy.context.scene;s.frame_set(1)
    rig=next(o for o in s.objects if o.type=='ARMATURE');face=s.objects['Face']
    assert len(rig.data.bones)==186 and len(face.data.shape_keys.key_blocks)==58
    before={o.name:geom_hash(o)for o in s.objects if o.type=='MESH'}
    rest={o.name:world_rest_digest(o)for o in s.objects if o.type=='MESH'}
    old=list(bpy.data.actions);old_hash=signature(old);r_hash=rig_hash(rig)
    for a in old:a.use_fake_user=True
    rig.animation_data.action=None;face.data.shape_keys.animation_data.action=None
    for n in (rig,face.data.shape_keys):
        if n.animation_data:
            for tr in n.animation_data.nla_tracks:tr.mute=True
    for n in rig.pose.bones:n.matrix_basis.identity()
    for k in face.data.shape_keys.key_blocks:k.value=0.0
    s.render.fps=ch.FPS;s.render.fps_base=1.0
    s.frame_start=1;s.frame_end=ch.SAMPLES
    sk=Skeleton(rig)
    fit=corrective_skins(s,sk)
    a,b,ledger=create_actions(rig,sk,face)
    assert signature(old)==old_hash and rig_hash(rig)==r_hash
    dirty={n for n,x in before.items()if x!=geom_hash(s.objects[n])}
    edited_rest={n for n,i in fit['concealed_upper_thigh_extension'].items()if i}|{'Body'}
    assert dirty==(edited_rest|set(fit['hair_lower_skin_vertex_counts'])|set(fit['skirt_skinned_vertex_counts'])|
                   set(fit['bow_weighted_tips_vertex_counts']))
    assert {n for n,x in rest.items()if x!=world_rest_digest(s.objects[n])}==edited_rest
    assert geom_hash(face)==before['Face']
    s.frame_set(1);bpy.context.view_layer.update()
    ds={'stage':'4A','clip_name':ch.NAME,'signed_Gate3_sha256':INPUT,'fps':ch.FPS,
        'visible_native_range':[1,ch.SAMPLES],'zero_based_sample_range':[0,ch.SAMPLES-1],
        'duration_seconds':15.0,'artist_phrase_sections':ch.PHRASES,'suggested_hero_native_frames':ch.HERO,
        'face_4167_and_58_morph_mesh_and_weights_locked':True,'unchanged_old_action_signature':old_hash,
        'native_meshes_unchanged_rest_surface_count':len(rest)-len(edited_rest),
        'only_covered_knee_heel_skin_and_concealed_top_thigh_lining_surfaces_repaired':sorted(edited_rest),
        'localized_dynamic_skinning_repairs':fit,
        'locked_all_186_joint_bind_signature':r_hash,
        'quaternion_component_error_max':.00034,'location_world_scale_m_error_max':.0001,
        'all_450_frames':ledger}
    dest=Path(args.out_dir).resolve();dest.mkdir(parents=True,exist_ok=True)
    (dest/'motion_pose_ledger.json').write_text(json.dumps(ds,indent=2,ensure_ascii=False)+'\n')
    bpy.context.preferences.filepaths.save_version=0
    out=dest/(OUT+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    print('STAGE4A NATIVE READY',out,sha(out),len(a.fcurves),len(b.fcurves),flush=True)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--input',required=True);a.add_argument('--out-dir',required=True)
    build(a.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []))
