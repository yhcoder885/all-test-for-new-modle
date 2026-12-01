"""Read exact approved source channels and extract the 120->30 Hz half-open slice."""
import argparse,dataclasses,hashlib,json,re
from pathlib import Path
import numpy as np

SOURCE_SHA='e5db4d56e73291db9db95111ce27aa1b5176eada5e1e35f2187ae77cc576b7a2'
EXPECTED=(8561,.00833333)
SAMPLE=np.arange(5520,7920+1,4)
AXIS=np.array([[-1,0,0],[0,0,1],[0,1,0]],np.float64)

@dataclasses.dataclass
class Joint:
    name:str
    parent:int
    offset:object=None
    channels:tuple=()
    col:int=0
    end:object=None

def rot(theta,axis):
    theta=np.radians(theta);c=np.cos(theta);s=np.sin(theta);L=len(c)
    out=np.zeros((L,3,3),np.float64);out[:,axis,axis]=1
    p=(axis+1)%3;q=(axis+2)%3
    out[:,p,p]=c;out[:,q,q]=c;out[:,p,q]=-s;out[:,q,p]=s
    return out

def parse(path):
    raw=Path(path).read_bytes()
    hash=hashlib.sha256(raw).hexdigest()
    if hash!=SOURCE_SHA:raise ValueError(f'Wrong original BVH source: {hash}')
    head,tail=raw.decode('ascii').split('MOTION',1)
    lex=re.findall(r'[{}]|[^\s{}]+',head);it=iter(lex)
    assert next(it)=='HIERARCHY'
    joints=[];col=0
    def v():
        return np.asarray([float(next(it))for _ in range(3)],np.float64)
    def node(klass,parent):
        nonlocal col
        if klass not in ('JOINT','ROOT'):raise ValueError(klass)
        name=next(it);assert next(it)=='{'
        i=len(joints);q=Joint(name,parent);joints.append(q)
        while (w:=next(it))!='}':
            if w=='OFFSET':q.offset=v()
            elif w=='CHANNELS':
                types=tuple(next(it)for _ in range(int(next(it))))
                q.channels=types;q.col=col;col+=len(types)
            elif w=='JOINT':node(w,i)
            elif w=='End':
                assert (next(it),next(it),next(it))==('Site','{','OFFSET')
                q.end=v();assert next(it)=='}'
            else:raise ValueError(w)
    node(next(it),-1);assert next(it,None) is None
    lines=[x.strip()for x in tail.splitlines()if x.strip()]
    nf=int(lines[0].split(':')[-1]);seconds=float(lines[1].split(':')[-1])
    a=np.fromstring(' '.join(lines[2:]),sep=' ',dtype=np.float64).reshape(nf,col)
    if (nf,seconds)!=EXPECTED or (len(joints),col)!=(23,72) or not np.isfinite(a).all():raise ValueError((nf,seconds,len(joints),col,a.shape))
    return head,joints,a,seconds

def fk(joints,frames):
    n=len(frames)
    R=np.empty((n,len(joints),3,3),np.float64);X=np.empty((n,len(joints),3),np.float64)
    local_R=np.empty_like(R);local_X=np.empty_like(X)
    for i,q in enumerate(joints):
        M=np.tile(np.eye(3,dtype=np.float64),(n,1,1))
        P=np.tile(q.offset,(n,1))
        for j,ch in enumerate(q.channels):
            axis='XYZ'.index(ch[0])
            u=frames[:,q.col+j]
            if ch.endswith('rotation'):M=M@rot(u,axis)
            elif ch.endswith('position'):P[:,axis]+=u
            else:raise ValueError(ch)
        local_R[:,i]=M;local_X[:,i]=P
        if q.parent>=0:
            Q=R[:,q.parent];R[:,i]=Q@M
            X[:,i]=X[:,q.parent]+np.einsum('fij,fj->fi',Q,P)
        else:R[:,i]=M;X[:,i]=P
    return X,R,local_X,local_R

def sweep(q):
    return np.round(np.ptp(q,axis=0),6).tolist()

def main():
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('--cache',type=Path,required=True)
    p.add_argument('--audit',type=Path,required=True);p.add_argument('--short-bvh',type=Path)
    a=p.parse_args()
    head,joints,raw,dt=parse(a.source)
    # Full [5520,7920] 120Hz evidence, direct every fourth frame for actual play;
    # the right endpoint is a single audit pose, not a 601st playback sample.
    segment=raw[SAMPLE[0]:SAMPLE[-1]+1]
    PX,PR,PL,PM=fk(joints,segment)
    X=(PX@AXIS.T)*.01;R=AXIS@PR@AXIS.T
    point=[q.name for q in joints]
    idx=point.index
    a.cache.parent.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(a.cache,x120=X,r120=R,source_levels120=segment,t120=np.arange(2401)/120,
            source_indices=SAMPLE, bone_names=point,source_parents=[q.parent for q in joints],
            source_rest_cm=[q.offset for q in joints],raw_channels=[list(q.channels)+['']*(6-len(q.channels))for q in joints])
    if a.short_bvh:
        # Debug Blender scene import input only. Never copied to repo.
        with a.short_bvh.open('w')as f:
            f.write(head+'MOTION\nFrames: '+str(len(segment))+'\nFrame Time: 0.00833333\n')
            np.savetxt(f,segment,fmt='%.12g')
    r=np.empty((len(segment),2),np.float64)
    sp=[]
    for si,side in enumerate(('Left','Right')):
        t=X[:,idx(side+'ToeBase'),:];f=X[:,idx(side+'Foot'),:]
        frc=R[:,idx(side+'Foot'),:]
        toe_fore=t+.035*R[:,idx(side+'ToeBase'),:,1]
        heel=f+np.einsum('fij,j->fi',frc,np.array([0,-.039,-.066]))
        r[:,si]=np.minimum(toe_fore[:,2],heel[:,2])
        wrist=X[:,idx(side+'Hand')];h=120*np.linalg.norm(np.diff(wrist,axis=0),axis=1)
        sp.append({'side':side,'wrist_peak_speed_mps':float(h.max()),
           'peak_wrist_source_index':int(h.argmax()+5521),
           'raw_toe_m_min_max':np.c_[t.min(axis=0),t.max(axis=0)].tolist()})
    r30=r[::4]
    both_min=r30.min(axis=1)
    report={'source_sha256':SOURCE_SHA,'source_frame_count':len(raw),'source_frame_time_s_reported':dt,
      'source_sample_rate_contract_hz':120,'selected_times_s_half_open':[46,66],
      'source_first_last_playback_index0':[int(SAMPLE[0]),int(SAMPLE[-2])],'stride120_to30':4,'source_frames_30':600,
      'additional_witness_at_20s_source_index0':int(SAMPLE[-1]),'axis_xyz_conversion':AXIS.tolist(),
      'unit':'BVH cm to metres','source_joints':point,'native_op_unchanged_unfiltered_sample_indices':SAMPLE[:600].tolist(),
      'root_center_cm_xyz_before_stage_offset':(X[:,0].mean(axis=0)*100).tolist(),
      'full_source_playback_hips_aabb_span_m':sweep(X[:-1,0,:]),
      'brace_feet_cue_world_floor_percentiles_m':np.percentile(both_min,[0.,1.,5.,20.,40.,60.,80.,90.,100.]).tolist(),
      'nominal_foot_contact_probes_left_and_right':sp,
      'local_source_only':True}
    a.audit.write_text(json.dumps(report,indent=2)+'\n')
    print('120Hz exact source',report['source_sha256'],report['full_source_playback_hips_aabb_span_m'],report['brace_feet_cue_world_floor_percentiles_m'])
if __name__=='__main__':main()
