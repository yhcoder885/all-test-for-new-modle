"""Actual baked shoe surfaces and foot contact independent of intended FK/IK ledger."""
from __future__ import annotations
import argparse,hashlib,json,math,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from choreography import FPS,foot

V=Vector
TYPES=('welt','block heel','patent vamp','instep strap')
def sha(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()

def mesh_source(o):
    m=o.data;m.calc_loop_triangles()
    return ([o.matrix_world@v.co for v in m.vertices],[tuple(t.vertices)for t in m.loop_triangles])

def pair_segment(v,base):
    x=[m@p for p in base[0] for m in [v]]
    bb=[(min(p[i]for p in x),max(p[i]for p in x))for i in range(3)]
    return x,bb

def axis_range(q,x):return (q@x).z

def angular(a,b):
    return math.degrees(a.rotation_difference(b).angle if a.dot(b)>=0. else a.rotation_difference(-b).angle)

def main(q):
    cp=Path(bpy.data.filepath);hs=sha(cp)
    sc=bpy.context.scene;rig=next(o for o in sc.objects if o.type=='ARMATURE')
    feet,geo,inv,fore={},{},{},{}
    for s in 'LR':
        n='J_Bip_'+s+'_Foot';feet[s]=rig.pose.bones[n];inv[s]=rig.data.bones[n].matrix_local.inverted()
        oo=[o for o in sc.objects if o.type=='MESH'and o.name.startswith('V6 Gate2 Mary Jane '+s+' | ')
            and any(w in o.name for w in TYPES)]
        vs=[];fs=[];fore[s]=[]
        for o in oo:
            assert {o.vertex_groups[w.group].name for x in o.data.vertices for w in x.groups if w.weight>.0001}=={n},o.name
            vv,ff=mesh_source(o);j=len(vs)
            vs+=vv;fs.extend(tuple(i+j for i in f)for f in ff)
            if 'instep strap' not in o.name:fore[s].extend(v for v in vv if v.y>.084 and v.z<-.024)
        assert len(fore[s])>10
        geo[s]=(vs,fs)
    prev={};res=[]
    for t in range(1,451):
        sc.frame_set(t);rw={s:rig.matrix_world@feet[s].matrix@inv[s]for s in 'LR'}
        pts={s:pair_segment(rw[s],geo[s])for s in 'LR'}
        poss=all(min(pts['L'][1][i][1],pts['R'][1][i][1])-max(pts['L'][1][i][0],pts['R'][1][i][0])>0. for i in range(3))
        hits=0
        if poss:
            a,b=[BVHTree.FromPolygons(pts[s][0],geo[s][1],all_triangles=True)for s in 'LR']
            hits=len(a.overlap(b))
        row={'frame':t,'shoe_pair_triangles':hits,'feet':{}}
        for s in 'LR':
            Mat=rw[s];q0=Mat.to_quaternion();z=pts[s][1][2][0]
            shoeface=q0@V((0,1,0))
            yaw=math.degrees(math.atan2(-shoeface.x,shoeface.y))
            shin=rig.pose.bones['J_Bip_'+s+'_LowerLeg']
            gl=rig.matrix_world@shin.head-rig.matrix_world@feet[s].head
            angle=math.degrees(gl.angle(q0@V((0,0,1))))  # 0 = neutral upright relative to sole plane
            under=[Mat@v for v in fore[s]];z0=min(v.z for v in under)
            nub=[(p,math.exp(-(p.z-z0)/.0009)) for p in under if p.z-z0<.007]
            p=sum((y*w for y,w in nub),V())/sum(w for _,w in nub)
            tx,ty,_,_,_,planted,kind=foot(s,(t-1)/FPS)
            row['feet'][s]={'actual_lowest_sole_z_m':z,'shin_inclination_from_sole_normal_deg':angle,
                'is_baked_foot_on_authored_support':planted,'support_mode':kind,
                'deformed_actual_ball_contact_xy_m':[p.x,p.y],
                'actual_contact_anchor_error_m': math.hypot(p.x-tx,p.y-ty) if planted else None,
                'world_shoe_facing_deg_modulo':yaw,'frame_rotation_delta_deg':angular(prev[s],q0)if s in prev else 0.}
            prev[s]=q0
        res.append(row)
    assert sha(cp)==hs
    summary={'frozen_blend_sha256':hs,'all_frames_tested':len(res),
        'shoe_intersection_frames':{r['frame']:r['shoe_pair_triangles']for r in res if r['shoe_pair_triangles']},
        'airborne_both_over_1mm_frames':[r['frame']for r in res if min(a['actual_lowest_sole_z_m']for a in r['feet'].values())>.001],
        'below_floor_1mm_frames':[r['frame']for r in res if min(a['actual_lowest_sole_z_m']for a in r['feet'].values())<-.001],
        'worst_shoe_delta_each_deg':{s:[max(res,key=lambda r:r['feet'][s]['frame_rotation_delta_deg'])['frame'],
            max(r['feet'][s]['frame_rotation_delta_deg']for r in res)]for s in 'LR'},
        'maximum_shin_inclinations_deg':{s:[max(res,key=lambda r:r['feet'][s]['shin_inclination_from_sole_normal_deg'])['frame'],
            max(r['feet'][s]['shin_inclination_from_sole_normal_deg']for r in res)]for s in 'LR'},
        'maximum_baked_actual_support_anchor_error_m':{s:max(r['feet'][s]['actual_contact_anchor_error_m']for r in res
            if r['feet'][s]['actual_contact_anchor_error_m'] is not None)for s in 'LR'}}
    q.output.write_text(json.dumps({'summary':summary,'all_450':res},indent=2)+'\n')
    print(summary,flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--output',type=Path,required=True)
    main(a.parse_args(sys.argv[sys.argv.index('--')+1:]))
