"""R33.8: native, cross-engine morphs built from actual LBS-to-DQ geometry.
Bake the measured real 601 poses without replacing the signed body action.
"""
from pathlib import Path
import sys,argparse,hashlib,json,math
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
import bpy
from mathutils import Vector,Quaternion
from psd_math import normalize,smooth,psd_weight,axis_angle,fit_correction,cap_norm

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--out',type=Path,required=True);ap.add_argument('--proof',type=Path,required=True)
ap.add_argument('--input-sha256',required=True);ap.add_argument('--delta-npz',type=Path)
ap.add_argument('--style',choices=('calibrated-a','rounded-b','matched-c'),default='matched-c')
A=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hh(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def points(v):
    z=np.empty(len(v)*3,np.float32);v.foreach_get('co',z);return z.reshape(-1,3).astype(np.float64)
def data_hash(o):
    m=o.data.shape_keys
    return {'rest':hh(points(o.data.vertices)),'shapes':{k.name:hh(points(k.data)) for k in m.key_blocks}if m else {},
       'materials':[x.name if x else None for x in o.data.materials]}
def fc_repr(a):
    if not a:return {}
    return {f.data_path+' / '+str(f.array_index):
       hh(np.asarray([[*p.co,*p.handle_left,*p.handle_right]for p in f.keyframe_points],dtype=np.float64))for f in a.fcurves}
def check(ok,m):
    if not ok:raise ValueError(m)
def stage():
    bpy.context.view_layer.update();return bpy.context.evaluated_depsgraph_get()
def coord_restore(o):
    M=np.asarray(o.matrix_world,dtype=np.float64)
    return points(o.data.vertices)@M[:3,:3].T+M[:3,3]
def evalpts(o,m=None):
    d=stage();e=o.evaluated_get(d)
    return points(e.data.vertices) 
def measure_at(obj,flag):
    m=arm_mod(obj);last=m.use_deform_preserve_volume
    try:
        m.use_deform_preserve_volume=flag;obj.update_tag()
        return evalpts(obj)
    finally:
        m.use_deform_preserve_volume=last;obj.update_tag()
def arm_mod(o):
    mm=[m for m in o.modifiers if m.type=='ARMATURE']
    check(len(mm)==1 and mm[0].object==rig and mm[0].use_vertex_groups,'unexpected skin source '+o.name)
    return mm[0]
def nearest(a,b):
    # For this ~4,000-vertex gate mesh, deterministic short blocks are ample.
    ids=[];md=[]
    for i in range(0,len(a),64):
        e=((a[i:i+64,None,:]-b[None,:,:])**2).sum(axis=-1)
        k=e.argmin(axis=1);ids.extend(k.tolist());md.extend(np.sqrt(e[np.arange(len(k)),k]).tolist())
    return np.asarray(ids),np.asarray(md)
def weight_map(obj):
    lookup={a.index:a.name for a in obj.vertex_groups};v=obj.data.vertices
    registered=[a.name for a in rig.data.bones if a.use_deform]
    idx={a:i for i,a in enumerate(registered)};X=np.zeros((len(v),len(idx)),np.float64)
    for p in v:
        for g in p.groups:
            n=lookup[g.group]
            if n in idx:X[p.index,idx[n]]=g.weight
    return X,registered,idx
def group_members(obj):
    look={g.index:g.name for g in obj.vertex_groups}
    return [{look[g.group]:g.weight for g in v.groups} for v in obj.data.vertices]
def geometric_region(o,d,width_add=0.):
    c=d['kind'];w={'Knee':.080,'Ankle':.061,'Elbow':.066}[c]+width_add
    R=coord_restore(o); along=(R-d['rest_pivot'])@d['rest_long']
    rad=np.linalg.norm(R-d['rest_pivot']-along[:,None]*d['rest_long'],axis=1)
    rr={'Knee':.080,'Ankle':.067,'Elbow':.062}[c]+width_add*.3
    a=smooth((w-np.abs(along))/(max(.014,w*.53)))
    b=smooth((rr-rad)/.016)
    return a*b,along

def region(o,d,wt,gdx,width_add=0.):
    vg=d['vg'];p=wt[:,gdx[vg[0]]];q=wt[:,gdx[vg[1]]]
    a,_=geometric_region(o,d,width_add)
    return a*((p+q>.52)&(p>.003)&(q>.003))

def ankle_visible_width(o,d):
    return .044 if (A.style!='calibrated-a' and d['kind']=='Ankle' and
      ('second skin over-knee ' in o.name or (o.name=='Body' and A.style=='matched-c')))else 0.

def foot_ring_distal(s):
    return .74*smooth((s+.095)/.133)
def adjacent(obj,sel,ratio):
    f=np.zeros(len(sel));g=np.zeros(len(sel))
    for e in obj.data.edges:
        a,b=e.vertices
        if sel[a]>.025 and sel[b]>.025:
           f[a]+=ratio[b];f[b]+=ratio[a];g[a]+=1;g[b]+=1
    return np.where(g>0,f/np.maximum(g,1),ratio)
def change_weights(o,d,master=False,map_back=None,donor_weights=None):
    w,n,ix=weight_map(o)
    if any(k not in ix for k in d['vg']):return None
    a,b=[ix[k]for k in d['vg']]; extra=ankle_visible_width(o,d);sel=region(o,d,w,ix,extra)
    before=w[:,[a,b]].copy(); m=before.sum(1)
    p=before[:,1]/np.maximum(m,1e-14)
    if master:
        # The stock mesh is Leg-only all the way into the shoe. Introduce
        # a physically symmetric, compact C1 blend at the true ankle, rather
        # than driving a nonzero morph below the prescribed 25-degree cutoff.
        if d['kind']=='Ankle' and o.name.startswith('Step 2A second skin over-knee '):
            g,along=geometric_region(o,d,extra)
            width,reach,amount=(.095,.133,.74) if A.style!='calibrated-a' else (.052,.085,.42)
            foot=amount*smooth((along+width)/reach)
            affected=(m>.89)&(g>.005)&(along>-width)
            p=np.where(affected,np.maximum(p,foot),p)
            neww=w.copy();neww[:,a]=m*(1-p);neww[:,b]=m*p
            sel=region(o,d,neww,ix,extra)
        elif d['kind']=='Ankle' and o.name=='Body' and A.style=='matched-c':
            # The two physical skin layers overlap in rest space. The wider
            # sock blend must not rotate one tube through the other. Use the
            # same anatomical armature-coordinate ring for the contained skin,
            # restoring its original ratios gradually well above the cuff.
            g,along=geometric_region(o,d,extra)
            msk=(m>.82)&(g>.001)
            obey=smooth((along+.145)/.05)*msk
            p=p*(1.-obey)+foot_ring_distal(along)*obey
            neww=w.copy();neww[:,a]=m*(1-p);neww[:,b]=m*p
            sel=region(o,d,neww,ix,extra)
        y=adjacent(o,sel,p)
        # De-noise the ring along surface adjacency, with a small continuous
        # sigmoid sharpening so each adjacent bone holds its anatomical side.
        C=.28 if d['kind']=='Ankle' else .18
        p2=np.clip(p+sel*(.30*(y-p)+C*(smooth(p)-p)),0.,1.)
        f=p2*m
        work=np.where((sel>.014)&(np.abs(f-before[:,1])>2e-6))[0]
        goal=np.stack([m-f,f],1)
    else:
        nearest_index,distance=map_back
        gd,_=geometric_region(o,d,extra)
        valid=(m>.52)&(gd>.012)&(distance<.018)
        p2=donor_weights['p'][nearest_index]
        goal=np.stack([m*(1-p2),m*p2],1)
        work=np.where(valid&donor_weights['mask'][nearest_index]&(np.abs(goal[:,1]-before[:,1])>2e-6))[0]
    goal=np.clip(goal,0.,1.)
    if len(work):
        for k,vname in enumerate(d['vg']):
            G=o.vertex_groups.get(vname) or o.vertex_groups.new(name=vname)
            for i in work.tolist():G.add([i],float(goal[i,k]),'REPLACE')
        o.data.update();o.update_tag()
    mask=np.zeros(len(w),bool);mask[work]=True
    return {'p':goal[:,1]/np.maximum(goal.sum(1),1e-14),'sel':sel,'mask':mask,
            'max_delta':float(np.abs(goal[work]-before[work]).max())if len(work)else 0.,'vertex_count':int(len(work))}
def rest_mats(registered):
    return np.stack([np.asarray(rig.data.bones[n].matrix_local,dtype=np.float64)for n in registered])
def sk_lin(o,wt,registered,rest_inv):
    M=np.asarray(o.matrix_world,dtype=np.float64); R=np.asarray(rig.matrix_world,dtype=np.float64); Z=np.linalg.inv(M)@R
    P=np.stack([np.asarray(rig.pose.bones[k].matrix,dtype=np.float64) for k in registered])
    T=(Z@P@rest_inv@np.linalg.inv(Z))[:,:3,:3]
    W=wt/np.maximum(wt.sum(1,keepdims=True),1e-12)
    lin=np.einsum('ni,ijk->njk',W,T)
    lin[wt.sum(1)<1e-8]=np.eye(3)
    return lin

def rounded_knee_target(o,d,posed_dq,flexion):
    """Blend actual successive sock rings at the bend, not just a tip inflation.

    The inner negative-space cusp and angular outer rim are both softened
    along the piece's original matched axial generator. The pole is computed
    from evaluated femur + shin for each calibration pose. No rest vertex
    changes, no chosen animation timestamp is modified, and the same named
    morph is later applied as the original single 25–90 weight law.
    """
    if A.style=='calibrated-a' or d['kind']!='Knee' or not o.name.startswith('Step 2A second skin over-knee '):
        return np.zeros_like(posed_dq)
    rest=coord_restore(o).reshape(35,64,3)
    check(float(np.ptp(rest[:,:,2],axis=1).max())<1e-5 and (np.diff(rest[:,0,2])>.015).all(),
          'genuine consecutive stocking rings changed')
    P=posed_dq.reshape(35,64,3)
    knee_center=(P.mean(1))
    radial=normalize(P-knee_center[:,None,:])
    U,K,F=[np.asarray(group(q).head,dtype=np.float64)for q in d['chain']]
    # All local mesh rest/pose coordinates in this asset are already in its
    # canonical Blender mesh orientation. Map armature vector into this mesh.
    H=np.asarray(o.matrix_world.inverted()@rig.matrix_world,dtype=np.float64)[:3,:3]
    inner=normalize(H@normalize(normalize(F-K)-normalize(K-U)))
    facing=np.sum(radial*inner,axis=-1)
    sagittal_gain=.34+.62*smooth((facing+.28)/.96)+.13*smooth((-facing-.25)/.65)
    # 8-ring approximately 132 mm patch, C1 tapered both ends. Gaussian
    # curvature filter on homologous surface flow lines, not across pleats.
    k=(rest[:,:,2]-d['rest_pivot'][2])
    tail=smooth((.083-np.abs(k))/.061)
    T=P.copy()
    for _ in range(3):
        G=T.copy()
        G[1:-1]=.27*T[:-2]+.46*T[1:-1]+.27*T[2:]
        T=G
    delta=cap_norm((T-P).reshape(-1,3),.011).reshape(35,64,3)
    return (delta*(tail*sagittal_gain*smooth((flexion-30.)/46.))[:,:,None]).reshape(-1,3)
def group(name):return rig.pose.bones[name]
def raw_poses(ds):
    ret=[]
    for d in ds:
        a,b,c=[group(k).head.copy()for k in d['chain']]
        p=np.array(a);q=np.array(b);r=np.array(c)
        if d['kind']!='Ankle':
            # Actual flexion of adjacent long bones, minus relaxed bend.
            m=np.clip(float(normalize(q-p)@normalize(r-q)),-1.,1.)
            v=max(0.,np.degrees(np.arccos(m))-d['relaxed_bend'])
        else:
            # Sagittal angle of observed forefoot against the neutral forefoot
            # carried by the current shin. No axial roll/yaw inflation.
            T=np.asarray(group(d['chain'][0]).matrix.to_3x3(),dtype=np.float64)@d['rest_prox_inv']
            v=axis_angle(T@d['distal_rest'],r-q,T@d['hinge_axis'])
        g=group(d['chain'][1]).matrix_basis.to_quaternion()
        ret.append([float(v),float(np.degrees(min(g.angle,2*np.pi-g.angle)))])
    return ret
def make_joint(k,c,stride):
    z=[f'J_Bip_{k}_{q}'for q in stride]
    a,b,h=[np.array(rig.data.bones[n].head_local,dtype=np.float64) for n in z]
    delta=normalize(h-b)
    ph=normalize(b-a)
    axis=normalize(np.cross(ph,delta))
    return {'name':f'Corrective_{c}_{k}','kind':c,'side':k,'chain':z,'vg':z[:2],
       'rest_pivot':b,'rest_long':ph if c=='Ankle' else normalize(ph+delta),
       'distal_rest':delta,'hinge_axis':axis,'rest_prox_inv':np.asarray(rig.data.bones[z[0]].matrix_local.to_3x3(),dtype=np.float64).T,
       'relaxed_bend':float(np.degrees(np.arccos(np.clip(ph@delta,-1.,1.))))}
def begin_diagnostic_pose(d,sample_frame,theta):
    # Explicit diagnostic PSD calibration only, never written to an action.
    # Hold all pose-basis changes other than the selected joint exactly.
    s.frame_set(int(sample_frame));stage()
    a=rig.animation_data;clip=a.action
    held={b.name:b.matrix_basis.copy()for b in rig.pose.bones}
    a.action=None
    for p in rig.pose.bones:p.matrix_basis=held[p.name]
    stage()
    parent=rig.pose.bones[d['chain'][0]]; ch=rig.pose.bones[d['chain'][1]]
    ori=parent.matrix @ parent.bone.matrix_local.inverted() @ ch.bone.matrix_local
    axis=normalize(np.asarray(parent.matrix.to_3x3(),dtype=np.float64) @ d['rest_prox_inv'] @ d['hinge_axis'])
    M=Quaternion(Vector(axis.tolist()),math.radians(float(theta))).to_matrix().to_4x4()@ori
    M.translation=ori.translation
    ch.matrix=M
    stage()
    return clip
def finish_diagnostic(clip,f):
    rig.animation_data.action=clip
    s.frame_set(int(f));stage()
def curves(obj):
    a=obj.data.shape_keys
    return (getattr(a.animation_data,'action',None)if a and a.animation_data else None)
def local_curve(data,key,vals):
    anim=data.animation_data_create()
    if anim.action is None:
        anim.action=bpy.data.actions.new(rig.animation_data.action.name+' / PSD / '+data.name)
    act=anim.action
    path=key.path_from_id('value')
    check(act.fcurves.find(path,index=0) is None,'existing PSD curve: '+path)
    f=act.fcurves.new(data_path=path,index=0,action_group='R33.8 Native joint PSD')
    q=f.keyframe_points
    q.add(601);q.foreach_set('co',np.stack((np.arange(1,602),vals),axis=-1).astype(np.float32).ravel())
    for t in q:t.interpolation='LINEAR'
    f.update()
    # Exact 601 closed witness domain, playback remains only F1..F600.
    qout=np.array([f.evaluate(i)for i in range(1,602)])
    check(np.max(np.abs(qout-vals))<1e-7,'wrong PSD native lane')
    return {'curve_weight_float32_sha256':hh(qout.astype('<f4')),'actual_F404':float(qout[403]),'actual_F405':float(qout[404]),
            'true_peak':float(qout.max()),'native_601_keyframes':len(q)}

f=Path(bpy.data.filepath);Y=sha(f);check(Y==A.input_sha256,'wrong exact production driver')
check(not A.out.exists() and not A.proof.exists(),'output clone only')
s=bpy.context.scene;rig=s.objects['Armature'];face=s.objects['Face'];body=s.objects['Body'];hull=s.objects['Step 2A exposed neck, hands and legs warm hull']
check((s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,600,30,1.) and len(rig.data.bones)==186,'wrong Gate1 action scene')
check((len(body.data.vertices),len(hull.data.vertices))==(4007,2046),'wrong inspected original mesh')
scene_keep=(s.frame_current,s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)
socks={k:s.objects['Step 2A second skin over-knee '+k]for k in 'LR'}
sock_outline={k:s.objects['Step 2A second skin over-knee '+k+' / navy hull']for k in 'LR'}
sleeves={k:s.objects['Step 2A slim continuous sleeve '+k]for k in 'LR'}
sleeve_outline={k:s.objects['Step 2A slim continuous sleeve '+k+' / navy hull']for k in 'LR'}
all_obj=[body,hull,*socks.values(),*sock_outline.values(),*sleeves.values(),*sleeve_outline.values()]

def role_objects(d):
    k=d['side']
    if d['kind']=='Elbow':
        return [body,sleeves[k]],[(hull,body),(sleeve_outline[k],sleeves[k])]
    return [body,socks[k]],[(hull,body),(sock_outline[k],socks[k])]

original_modifier_flags={q.name:bool(arm_mod(q).use_deform_preserve_volume)for q in all_obj}
# Browser skinning ignores Blender's preserve-volume option entirely. Compare to
# that true uncorrected LBS state; calibrated DQ remains a transient target.
for q in all_obj:arm_mod(q).use_deform_preserve_volume=False
basis_before={o.name:data_hash(o)for o in [*all_obj,face]}
fcl=fc_repr(curves(face));rig_copy=fc_repr(rig.animation_data.action);bc=fc_repr(curves(body))
ds=[make_joint(k,c,z)for c,z in [('Knee',('UpperLeg','LowerLeg','Foot')),('Ankle',('LowerLeg','Foot','ToeBase')),('Elbow',('UpperArm','LowerArm','Hand'))] for k in 'LR']
fixpoints=[404,405]
angles=[]
for i in range(1,602):
    s.frame_set(i)
    angles.append(raw_poses(ds))
    if i in (404,405)or i%150==0:print('measured real posture',i,angles[-1],flush=True)
a=np.asarray(angles);w=psd_weight(a[:,:,0])
refs_by={}
for j,d in enumerate(ds):
    p={'Knee':[65.,80.,90.,102.],'Ankle':[30.,42.,54.,65.],'Elbow':[66,82,100,111]}[d['kind']]
    if A.style!='calibrated-a' and d['kind']=='Knee':p=[60.,69.,73.,80.,90.,102.,110.]
    theta=a[:,j,0]
    ids=sorted(set(int(np.argmin(np.abs(theta-des)))+1 for des in p))
    ids=[i for i in ids if w[i-1,j]>.006]
    if len(ids)<2:
       ids=[int(i)+1 for i in np.argsort(w[:,j])[-4:] if w[i,j]>.00001]
    requested={'Knee':[90.],'Ankle':[30.,49.,66.],'Elbow':[100.]}[d['kind']]
    # Explicit R33.8 design calibrations (knee 90°, ankle 30°, elbow 100°),
    # and extra ankle samples because the 25° threshold makes the first tiny.
    refs_by[d['name']]=[{'native_frame':i,'calibration_only_degrees':None}for i in ids]+[
       {'native_frame':int(np.argmin(np.abs(theta-t)))+1,'calibration_only_degrees':t}for t in requested]
print('Selected actual DQ calibration frames',refs_by,flush=True)
s.frame_set(1)
pairs={}
for o,ref in [(hull,body),*((sock_outline[k],socks[k])for k in 'LR'),*((sleeve_outline[k],sleeves[k])for k in 'LR')]:
    m,e=nearest(coord_restore(o),coord_restore(ref))
    pairs[o.name]=(ref,m,e)
# Record staged true neutral alternatives, then make symmetric subtle LBS weight adjustments.
before={}
for ff in fixpoints:
    s.frame_set(ff);before[ff]={o.name:evalpts(o)for o in all_obj}
s.frame_set(1)
ring={};delta_keys={o.name:{}for o in all_obj};rigid_cache={}
for j,d in enumerate(ds):
    name=d['name'];primary,follow=role_objects(d)
    rr={o.name:change_weights(o,d,True)for o in primary}
    for o,src in follow:rr[o.name]=change_weights(o,d,False,pairs[o.name][1:],rr[src.name])
    ring[name]=rr
for o in all_obj:
    W,n,ix=weight_map(o);rigid_cache[o.name]=(W,n,np.linalg.inv(rest_mats(n)))
after_weights={}
for ff in fixpoints:
    s.frame_set(ff);after_weights[ff]={o.name:evalpts(o)for o in all_obj}
local_data={}
for j,d in enumerate(ds):
    name=d['name'];c=d['kind'];k=d['side']
    primary,follow=role_objects(d)
    ass={o.name:{'M':[],'diff':[],'round':[]}for o in primary}
    fs=refs_by[name]
    weights_ref=[]
    for case in fs:
        f1=case['native_frame']; probe=case['calibration_only_degrees']
        s.frame_set(f1);stage()
        active=None
        if probe is not None:active=begin_diagnostic_pose(d,f1,probe)
        measured=raw_poses(ds)[j][0]
        case['actual_pose_flexion_deg']=float(measured)
        weights_ref.append(float(psd_weight(measured)))
        for o in primary:
            x=measure_at(o,False);y=measure_at(o,True)
            W,n,I=rigid_cache[o.name]
            ass[o.name]['M'].append(sk_lin(o,W,n,I))
            r=rounded_knee_target(o,d,y,measured)
            ass[o.name]['diff'].append(y+r-x)
            ass[o.name]['round'].append(float(np.linalg.norm(r,axis=-1).max()*1000))
        if active:finish_diagnostic(active,f1)
    for o in primary:
        z=ass[o.name]
        M=np.asarray(z['M']);df=np.asarray(z['diff'])
        ww=np.asarray(weights_ref)
        val=fit_correction(M,df,ww,.01)
        sz={'Knee':.028,'Ankle':.019,'Elbow':.023}[c]
        sel=ring[name][o.name]['sel']
        val=cap_norm(val,sz)*sel[:,None]
        # Shape lobe should decay softly on the real vertex ring, while its
        # sign/direction comes from the measured volume-preserving target.
        delta_keys[o.name][name]=val
        opts=np.linalg.norm(val,axis=-1)>1e-6
        err0=np.linalg.norm(df[:,opts],axis=-1) if opts.any()else np.array([0.])
        err1=np.linalg.norm((df-np.einsum('fnij,nj,f->fni',M,val,ww))[:,opts],axis=-1)if opts.any()else np.array([0.])
        local_data.setdefault(name,{})[o.name]={'vertices_in_delta':int(opts.sum()),'math_target_DQ_error_rms_m_before':float(np.sqrt(np.mean(err0*err0))),
            'math_target_DQ_error_rms_m_after':float(np.sqrt(np.mean(err1*err1))), 'rest_lobe_max_mm':float(np.linalg.norm(val,axis=-1).max()*1000),
            'additional_actual_sagittal_curve_filter_peak_mm':float(max(z['round']))}
    for o,src in follow:
        B=np.asarray(src.matrix_world,dtype=np.float64)[:3,:3]
        C=np.asarray(o.matrix_world,dtype=np.float64)[:3,:3]
        idx,dist=pairs[o.name][1:]
        g,_=geometric_region(o,d,ankle_visible_width(o,d))
        vv=delta_keys[src.name][name][idx]@B.T@np.linalg.inv(C).T
        vv[np.logical_or(dist>.018,g<=.012)]=0.
        delta_keys[o.name][name]=vv
    print('real LBS-to-DQ local solve',name,{key:(z['vertices_in_delta'],round(z['rest_lobe_max_mm'],2))for key,z in local_data[name].items()},flush=True)
result={}; registered_no_surface={}
for o in all_obj:
    vals={}
    if not o.data.shape_keys:o.shape_key_add(name='Basis',from_mix=False)
    basis=points(o.data.shape_keys.key_blocks[0].data)
    for name,j in [(d['name'],j)for j,d in enumerate(ds)if d['name']in delta_keys[o.name]]:
        q=delta_keys[o.name][name]
        if not np.count_nonzero(np.linalg.norm(q,axis=-1)>1e-7):
            g,_=geometric_region(o,ds[j]); nearby=np.count_nonzero(g>.012)
            # The protected Body has no skin vertices at the elbow; the
            # protected body outline has no bottom-leg/elbow geometry. Keep
            # the standardized names+weights, and actually correct the four
            # visible authored cover meshes. No placeholder on those meshes.
            check(o in (body,hull) and (nearby==0 or (o==hull and ds[j]['kind']=='Knee')),
                  f'dead target on available geometric support {o.name} {name} ({nearby})')
            registered_no_surface.setdefault(o.name,{})[name]={'native_vertices_in_soft_geometric_region':int(nearby),
                'meaning':'the corresponding visible sleeve/sock has actual PSD offsets; no phantom skin is added'}
        check(o.data.shape_keys.key_blocks.get(name)is None,'already patched '+o.name)
        k=o.shape_key_add(name=name,from_mix=False)
        k.slider_min=0.;k.slider_max=1.;k.value=0.;k.data.foreach_set('co',np.asarray(basis+q,dtype=np.float32).ravel())
        vals[name]=local_curve(o.data.shape_keys,k,w[:,j])
    o.data.update();o.update_tag()
    result[o.name]=vals
comparison={}
for f1 in fixpoints:
    s.frame_set(f1)
    xi={}
    for o in all_obj:
        now=evalpts(o);base=before[f1][o.name];we=after_weights[f1][o.name]
        h=lambda z:float(np.linalg.norm(z,axis=-1).max()*1000.)
        xi[o.name]={'true_max_deform_delta_mm':h(now-base),'only_weight_ring_delta_mm':h(we-base),'active_PSD_delta_mm':h(now-we)}
    comparison[int(f1)]=xi
for o in [*all_obj,face]:
    old=basis_before[o.name];n=data_hash(o)
    check(n['rest']==old['rest']and n['materials']==old['materials']and all(n['shapes'].get(k)==v for k,v in old['shapes'].items()),'protected kernel changed '+o.name)
check(fc_repr(rig.animation_data.action)==rig_copy,'altered actual retarget tracks')
check(fc_repr(curves(face))==fcl,'Face action changed unexpectedly')
bnew=fc_repr(curves(body));check(all(bnew.get(k)==v for k,v in bc.items()),'old protective cloth clearance altered')
check(s.frame_start==1 and s.frame_end==600 and s.render.fps==30,'playback changed')
for o in all_obj:check(not arm_mod(o).use_deform_preserve_volume,'runtime DQ escaped the calibration: '+o.name)
if A.delta_npz:
    bag={'angle_deg':a,'weights':w,'labels':np.array([d['name']for d in ds]),'frames1':np.arange(1,602)}
    for i,o in enumerate(all_obj):
        for k,v in delta_keys[o.name].items():bag[str(i)+'_'+k]=v
    np.savez_compressed(A.delta_npz,**bag)
s.frame_set(scene_keep[0])
A.out.parent.mkdir(parents=True,exist_ok=True)
temp=A.out.with_name(A.out.stem+'.part.blend')
q=bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True,copy=True,relative_remap=False)
check(q=={'FINISHED'},'native clone failed'); temp.replace(A.out)
proof={'native_input_sha256':Y,'native_out_sha256':sha(A.out),'style':A.style,'pose_curves_and_hierarchy_not_modified':True,
       'old_direct_face_and_protective_body_curves_exact':True,'waist_skirt_hair_not_modified':True,
       'all_shipping_modifiers_remain_linear_blend':True,'original_DQ_modifier_flags_by_role':original_modifier_flags,'601_exact_native_weight_lattice_no_motion_override':True,
       'runtime_formula':'weight = smoothstep(clamp((anatomical flexion_deg-25)/65)) ; 1..600 playback; F601 separate',
       'knee_elbow_metric':'true angle between adjacent positive segment directions minus neutral residual bend',
       'ankle_metric':'sagittal forefoot angle relative to neutral direction carried by the native shin',
       'calibration_target':'measured same-pose Blender DQ (plus a bounded sagittal flowline softening for the visible stocking knee B) minus LBS, inverse solve neutral mesh offsets; DQ is not enabled in shipped asset',
       'registered_shape_keys_without_underlying_skin_support':registered_no_surface,
       'main_Body_to_Hull_correspondence_peak_nearest_mm':float(max(pairs[hull.name][2])*1000.),
       'affected_pose_angles_and_weights_F404_F405':{f1:{d['name']:{'actual_flexion_deg':a[f1-1,j,0],
         'local_basis_geodesic_deg':a[f1-1,j,1],'actual_blend_weight':w[f1-1,j]}for j,d in enumerate(ds)}for f1 in fixpoints},
       'gate_angular_sample_min_max_deg':{d['name']:[float(a[:,j,0].min()),float(a[:,j,0].max())]for j,d in enumerate(ds)},
       'selected_calibration_actual_source_frames':refs_by,
       'dqs_targets_actual_mesh_error_per_role':local_data,
       'skin_preserved_ring_changes':{key:{n:{'vertex_count':q['vertex_count'],'peak_weight_delta':q['max_delta']}for n,q in vals.items()}for key,vals in ring.items()},
       'effect_native_before_after_F404_405':comparison,
       'baked_native_runtime_curves':result,
       'next_required_gates':'independent actual stockings intersection, matched visual, portable GLB verification'}
temp=A.proof.with_name(A.proof.name+'.part');temp.write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n');temp.replace(A.proof)
print('PSD CLONE',proof['native_out_sha256'],A.out,flush=True)
