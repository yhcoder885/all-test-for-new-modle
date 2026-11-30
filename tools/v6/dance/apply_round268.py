"""Two scoped polish notes, over the exact approved 26.8 WIP-B native motion."""
from __future__ import annotations
import argparse,hashlib,json,math,sys
from pathlib import Path
import bpy
from mathutils import Quaternion,Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_starlight_step import Skeleton, M, sha, signature, geom_hash, rig_hash, ch

F_SHA='43cc3c10dc7f22db5ca1d296ac9e328e004918bb893de4d447570a07ec4bca65'
# Can be rendered on another checkout if the decoded WIP-B motion and mesh
# are the verified source. The compressed Blender container need not agree.
F_CONTENT='318e357506a846a45e4e3005883e52dd80e1466e899145c8df6611855a8550d5'
HAIR_WINDOW=(165,178,195)
KNEE_WINDOW=(306,310,317)
Z=Vector((0.,0.,1.))
Y=Vector((0.,1.,0.))
X=Vector((1.,0.,0.))

def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def baseline_content(scene,rig,face):
    return digest({
      'mesh':{o.name:geom_hash(o)for o in scene.objects if o.type=='MESH'},
      'rig':rig_hash(rig),
      'actions':signature(list(bpy.data.actions)),
      'active':[rig.animation_data.action.name,face.data.shape_keys.animation_data.action.name],
      'timeline':[scene.render.fps,scene.render.fps_base,scene.frame_start,scene.frame_end],
    })

def envelope(frame,window):
    a,b,c=window
    if not a<frame<c:return 0.
    return ch.s((frame-a)/(b-a)) if frame<b else ch.s((c-frame)/(c-b))

def mat(s,n):return s[n].matrix.copy()

def delta_rotation(a,b):
    return a.normalized().rotation_difference(b.normalized())

def ankle_heading(sk,allmat,side):
    n='J_Bip_'+side+'_Foot'
    toe=(allmat[n]@sk.rest[n].inverted()).to_3x3()@Y
    toe.z=0.;toe.normalize()
    return toe,toe.cross(Z)

def frozen_knee(sk,mm,f,e):
    # F310 visual-right supporting limb has native label L. The native R
    # shoe is physically 28.78 mm in the air at the cue and is not touched.
    axis='L'
    a,b,c=[f'J_Bip_{axis}_{n}'for n in ('UpperLeg','LowerLeg','Foot')]
    h,k,foot=[mm[n].translation for n in (a,b,c)]
    toe,right=ankle_heading(sk,mm,axis)
    bone_dir=(foot-h).normalized()
    def azimuth(vec):
        q=vec-foot
        return math.degrees(math.atan2(q.dot(right),q.dot(toe)))
    angle_before=azimuth(k)
    if not e:return {},{'angle_from_toe_deg':angle_before,'shift_deg':0.}
    requested=min(6.5*e,abs(angle_before)-.4)
    if requested<=0:return {},{'angle_from_toe_deg':angle_before,'shift_deg':0.}
    goal=angle_before-math.copysign(requested,angle_before)
    def from_deg(q):
        return h+Quaternion(bone_dir,math.radians(q))@(k-h)
    probes=[(j,azimuth(from_deg(j))-goal)for j in range(-33,34)]
    brackets=sorted((abs(a+b),a,b)for (a,x),(b,y)in zip(probes,probes[1:]) if x*y<=0.)
    if not brackets:raise ValueError(f'No angle space preserving both joints, F{f}')
    _,low,high=brackets[0]
    for _ in range(23):
        p=(low+high)/2
        if (azimuth(from_deg(low))-goal)*(azimuth(from_deg(p))-goal)<=0:high=p
        else:low=p
    next_k=from_deg((low+high)/2)
    q1=delta_rotation(k-h,next_k-h)
    q2=delta_rotation(foot-k,foot-next_k)
    result={a:M(q1@mm[a].to_quaternion(),h),
            b:M(q2@mm[b].to_quaternion(),next_k),
            c:mm[c]}
    # These three signed drape roots are parented to L thigh in the legacy
    # skeleton. Compensate their parent-space curves to retain exact cloth
    # world matrices; no stylistic change or affect on another body channel.
    for n,par in sk.parents.items():
        if par==a and n.startswith('J_Sec_L_Skirt'):result[n]=mm[n]
    return result,{'before_deg':angle_before,'after_deg':azimuth(next_k),
           'shift_deg':abs(azimuth(next_k)-angle_before),'support_bone':c,
           'shifted_native_knee_mm':1000*(next_k-k).length}

def hair_sweep(sk,mm,f,e):
    if not e:return {}
    face=(mm['Root']@sk.rest['Root'].inverted()).to_quaternion()
    direction=(face@Vector((-.50,.866,0.))).normalized()
    result={}
    for chain,max_angle in ((9,10.4),(10,8.8)):
        pivot=mm[f'J_Sec_Hair1_{chain:02}'].translation
        for n,(depth,num) in sk.hair.items():
            if num!=chain:continue
            q=Quaternion(direction,math.radians(max_angle*e))
            r=Quaternion(direction,math.radians(max_angle*e*(.55 if depth==1 else 1.)))
            src=mm[n]
            result[n]=M(r@src.to_quaternion(),pivot+q@(src.translation-pivot))
    return result

def local_target(sk,mm,joint,delta):
    pp=sk.parents[joint]
    pose=delta.get(pp,mm[pp]) if pp else None
    return sk.inv[joint]@(pose.inverted()@delta[joint] if pose is not None else delta[joint])

def get_safe_curves(a,p,mode,dimension):
    d=p.path_from_id(mode)
    g=[a.fcurves.find(d,index=i)for i in range(dimension)]
    return d,g

def put_keys(a,d,i,curve,vals):
    if curve is None:
        if max(abs(v) for v in vals.values())<1e-6:return
        raise AssertionError(f'A new track is not an allowed operation: {d}:{i}')
    for f,k in vals.items():
        inserted=curve.keyframe_points.insert(f,k,options={'FAST'})
        inserted.interpolation='LINEAR'
    curve.update()
    assert len(set(k.co.x for k in curve.keyframe_points))==len(curve.keyframe_points),(d,i)

def build(q):
    path=Path(bpy.data.filepath)
    before=sha(path);sc=bpy.context.scene
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    face=sc.objects['Face']
    content=baseline_content(sc,rig,face)
    if q.probe:
        print('APPROVED_F_CONTENT',content,flush=True);return
    if before!=F_SHA and content!=F_CONTENT:raise ValueError(f'Unexpected WIP B: {before} / {content}')
    a=rig.animation_data.action
    assert a.name==ch.NAME and len(rig.data.bones)==186 and (sc.frame_start,sc.frame_end,sc.render.fps)==(1,450,30)
    sk=Skeleton(rig)
    mesh0={o.name:geom_hash(o)for o in sc.objects if o.type=='MESH'}
    old=signature([x for x in bpy.data.actions if x!=a])
    state={};checks={}
    # Evaluate all baseline frames before editing. Locked unrelated handles
    # are untouched, and inserted endpoints preserve the original curve.
    for window,op in [(HAIR_WINDOW,'hair'),(KNEE_WINDOW,'knee')]:
        l,_,r=window
        for f in range(l,r+1):
            e=envelope(f,window)
            sc.frame_set(f);bpy.context.view_layer.update()
            mm={n:mat(rig.pose.bones,n)for n in sk.order}
            if op=='hair':
                targets=hair_sweep(sk,mm,f,max(.000001,e))
                if e==0:targets={k:mm[k]for k in targets}
            else:
                targets,numeric=frozen_knee(sk,mm,f,max(.000001,e))
                if e==0:targets={k:mm[k]for k in targets}
                if f==310:checks['F310']=numeric
            for n in targets:
                local=local_target(sk,mm,n,targets)
                for mode,size,vector in [('rotation_quaternion',4,local.to_quaternion()),('location',3,local.translation)]:
                    d,cols=get_safe_curves(a,rig.pose.bones[n],mode,size)
                    v=tuple(k.evaluate(f)if k else (1. if mode=='rotation_quaternion' and i==0 else 0.)
                            for i,k in enumerate(cols))
                    oldq=Quaternion(v) if mode=='rotation_quaternion' else None
                    proposed=tuple(vector)
                    if oldq is not None:
                        vector.make_compatible(oldq);proposed=tuple(vector)
                    if e==0:proposed=v
                    for i,c in enumerate(cols):
                        if c is None:
                            if abs(proposed[i]-v[i])>2.5e-6:raise ValueError(f'New values on untracked {d}/{i}')
                            continue
                        k=(d,i)
                        if k not in state:
                            state[k]=[cols[i],{},[c.evaluate(kf)for kf in range(1,452)],window]
                        state[k][1][f]=proposed[i]
    for (d,i),(curve,v,baseline,window) in state.items():
        put_keys(a,d,i,curve,v)
        x0,_,x1=window
        err=max(abs(curve.evaluate(i)-baseline[i-1]) for i in range(1,452) if not x0<=i<=x1)
        if err>3e-7:raise ValueError(f'Overlay leaked out of its range {d}:{title(d)} ({err})')
    assert old==signature([x for x in bpy.data.actions if x!=a])
    assert mesh0=={o.name:geom_hash(o)for o in sc.objects if o.type=='MESH'}
    dst=Path(q.out_dir).resolve();dst.mkdir(parents=True,exist_ok=True)
    dest=dst/'suzu_v6_gate4.blend'
    bpy.context.preferences.filepaths.save_version=0
    sc.frame_set(1);bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    assert sha(path)==before
    proof={'source_approved_F_sha256':before,'source_decoded_F_content':content,
           'out_G_sha256':sha(dest),'out_bytes':dest.stat().st_size,
           'localized_review_only':True,'hair_frame_window':HAIR_WINDOW,'knee_frame_window':KNEE_WINDOW,
           'hair_sweep_additional_deg_at_F178':{'9':10.4,'10':8.8},
           'F310_support_screen_side':'right','F310_support_native_side':'L',
           'target_keeps_native_foot_matrix_and_three_left_skirt_root_global_matrices':True,
           'known_motion_edited_fcurves':sorted(set(k for k,i in state)),
           'unchanged_face_motion_and_all_58_morphs':True,
           'actual_scope':checks}
    (dst/'round268_overlay.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n')
    print('ROUND268 G READY',dest,proof['out_bytes'],proof['out_G_sha256'],proof['actual_scope'],flush=True)

def title(d):return d

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out-dir');p.add_argument('--probe',action='store_true')
    build(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
