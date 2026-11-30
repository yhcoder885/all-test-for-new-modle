"""Cold round-trip proof: compare every evaluated joint and expression F→G."""
from __future__ import annotations
import argparse,json,math,sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from apply_round268 import baseline_content, F_CONTENT, HAIR_WINDOW, KNEE_WINDOW, sha

def read(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    s=bpy.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE')
    f=s.objects['Face'];frames=range(1,451)
    bones=[p.name for p in r.pose.bones]
    x=np.empty((450,len(bones),4,4),dtype=np.float64);y=np.empty((450,58),dtype=np.float64)
    vals=list(f.data.shape_keys.key_blocks)
    assert len(bones)==186 and len(vals)==58
    rigworld=r.matrix_world.copy()
    for i in frames:
        s.frame_set(i)
        for j,k in enumerate(r.pose.bones):
            x[i-1,j]=np.array(rigworld@k.matrix)
        y[i-1]=[g.value for g in vals]
    bound=set()
    for o in s.objects:
        if o.hide_render:continue
        if o.parent==r and o.parent_type=='BONE':bound.add(o.parent_bone)
        if o.type=='MESH' and any(m.type=='ARMATURE' and m.show_render and m.object==r for m in o.modifiers):
            vg=[v.name for v in o.vertex_groups]
            bound.update(vg[g.group]for v in o.data.vertices for g in v.groups if g.weight>1e-10)
    return bones,x,y,[r.data.bones[n].matrix_local.copy()for n in bones],baseline_content(s,r,f),bound

def compute(q):
    a,x,f,rest,base,bound_f=read(q.approved_F);b,y,g,rt,_,bound_g=read(q.polished_G)
    assert base==F_CONTENT
    assert a==b and all(i==o for i,o in zip(rest,rt))
    if (f!=g).any():raise AssertionError('A locked face track changed')
    d=np.max(np.abs(x-y),axis=(2,3))
    report={'source_F_sha256':sha(q.approved_F),'source_G_sha256':sha(q.polished_G),'samples':450,
            'joint_count':len(a),'face_maxtuple_abs_drift':0.0,'windows':{},
            'locked_world_matrix_max_abs_delta_outside_overlays':0.0}
    allowed=np.zeros(d.shape,dtype=np.bool_)
    hair_area=[n for n in a if n.startswith('J_Sec_Hair')and n.rsplit('_',1)[-1] in ('09','10')]
    knee_area=[n for n in a if n in ('J_Bip_L_UpperLeg','J_Bip_L_LowerLeg')]
    for name,keys,window in (('hair',hair_area,HAIR_WINDOW),('support_knee',knee_area,KNEE_WINDOW)):
        l,p,r=window
        idx=[a.index(n)for n in keys]
        allowed[l:r-1,idx]=True
        report['windows'][name]={'active_frames':[l+1,r-1],'peak_frame':p,'actual_moved_world_bones':keys,
          'peak_translation_m':float(np.max(np.linalg.norm(x[p-1,idx,:3,3]-y[p-1,idx,:3,3],axis=-1)))}
    assert bound_f==bound_g
    orphan=[]
    for i,n in enumerate(a):
        if n.startswith('J_Sec_L_CoatSkirt')and n not in bound_f and np.max(d[:,i])>2.5e-6:
            l,p,r=KNEE_WINDOW
            assert np.max(d[:l,i])<2.5e-6 and np.max(d[r-1:,i])<2.5e-6
            allowed[l:r-1,i]=True;orphan.append(n)
    report['unweighted_unattached_legacy_coat_helpers_follow_thigh_parent_without_render_effect']=orphan
    maxdiff=float(d[~allowed].max())
    report['locked_world_matrix_max_abs_delta_outside_overlays']=maxdiff
    if maxdiff>2.5e-6:
        which=np.unravel_index(np.argmax(np.where(allowed,0.,d)),d.shape)
        raise ValueError(f'F{which[0]+1} {a[which[1]]} world lock drift {maxdiff:.8g}')
    fi=a.index('J_Bip_L_Foot');li=a.index('J_Bip_L_LowerLeg')
    toe=Vector((0.,1.,0.));z=Vector((0.,0.,1.))
    def read_support(m):
        fw=(Matrix(m[fi])@rest[fi].inverted()).to_3x3()@toe
        fw.z=0.;fw.normalize()
        d=Vector(m[li,:3,3]-m[fi,:3,3])
        return math.degrees(math.atan2(d.dot(fw.cross(z)),d.dot(fw)))
    p,m=read_support(x[309]),read_support(y[309])
    assert 5.<=abs(p-m)<=8.
    report['cold_F310_toe_alignment']=[p,m,abs(p-m)]
    report['true_shoe_max_world_matrix_abs_drift_each']={
        side:float(d[:,a.index(f'J_Bip_{side}_Foot')].max())for side in 'LR'}
    for k in (9,10):
        own=[n for n in hair_area if n.endswith(f'_{k:02}')];own.sort(key=lambda n:int(n.split('_')[2].removeprefix('Hair')) if n.count('_')>2 else n)
        i,j=[a.index(n)for n in (own[0],own[-1])]
        u=Vector(x[177,j,:3,3]-x[177,i,:3,3]);v=Vector(y[177,j,:3,3]-y[177,i,:3,3])
        report['windows']['hair'][f'chain_{k}_actual_root_to_distal_angle_deg']=math.degrees(u.angle(v))
    q.output.write_text(json.dumps(report,indent=2)+'\n');print(report,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--approved-F',type=Path,required=True);p.add_argument('--polished-G',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    compute(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
