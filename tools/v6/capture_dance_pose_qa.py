"""Read-only Blender-native physical scan for the material viewed in Stage 4A."""
from __future__ import annotations
import argparse, collections, hashlib, json, math, sys, time
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from physical_capture_qa import bounds, clip_overlap, mesh

TORSO=("fitted short academy jacket","slim continuous sleeve","white raised neck stand","fitted gilt jacket hem",
       "closed shoulder gusset","folded high lapel","inward tucked Oxford blouse","continuous tailored waist facing")
SKIRT=("crisp sixteen knife pleats","softly scalloped ivory underskirt","split-gold skirt rail")
EYES=("Fcl_EYE_Close","Fcl_EYE_Close_L","Fcl_EYE_Close_R","Fcl_EYE_Joy","Fcl_EYE_Joy_L","Fcl_EYE_Joy_R")

def native_frame_set(value, total):
    v=[*range(1,total+1,value)]
    if value==1:return v
    return sorted({f for f in v+[27,45,78,106,118,122,136,146,163,184,203,207,210,214,224,226,239,248,274,281,289,300,310,345,375,403,424,436,439,total] if f<=total})

def parse():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--count',type=int,default=450)
    p.add_argument('--stride',type=int,default=1)
    p.add_argument('--frames',help='optional comma/range exact Blender f1-indexed overrides, e.g. 27,270-282,310')
    p.add_argument('--source-sha',required=True)
    return p.parse_args(sys.argv[sys.argv.index('--')+1:])

def filepath_sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def category(os):
    out={'jacket':[],'skirt':[],'hair':[],'shoe_L':[],'shoe_R':[],'stocking_L':[],'stocking_R':[],'shoe_outer_L':[],'shoe_outer_R':[]}
    for o in os:
        if o.type!='MESH' or o.hide_render:continue
        n=o.name
        if n.startswith('V6 Gate2 Mary Jane '):
            side=n.split('Mary Jane ')[1][0]
            if 'heel' in n or 'welt' in n:out['shoe_'+side].append(o)
            if 'heel' in n or 'welt' in n or 'patent vamp' in n:
                out['shoe_outer_'+side].append(o)
        elif n.startswith('V6 '):
            out['hair'].append(o)
        elif 'second skin over-knee ' in n and not n.endswith(' / navy hull'):
            out['stocking_'+n.split('second skin over-knee ')[1][0]].append(o)
        elif any(k in n for k in TORSO):
            out['jacket'].append(o)
        elif any(k in n for k in SKIRT):
            out['skirt'].append(o)
    return out

def safe_world_bone(rig,key):
    names=[key]
    if not key.startswith(('J_','Root')):
        names.append('J_Bip_'+key)
    p=next((rig.pose.bones[n] for n in names if n in rig.pose.bones),None)
    if p is None:raise KeyError('/'.join(names))
    return rig.matrix_world@p.head

def wrap_angle(r):
    return (r+180)%360-180

def dir_angle(head1,mid,head2):
    return math.degrees((head1-mid).angle(head2-mid,0.))

def shell(q,fs=None,support_only=False):
    name,(vv,ff)=q
    if fs is not None:
        ff=[ff[i] for i in fs]
    if not ff:return None
    bb=bounds(vv if fs is None else [vv[i] for i in sorted({v for f in ff for v in f})])
    return (name,bb, None if support_only else BVHTree.FromPolygons(vv,ff,all_triangles=True), vv,ff)

def cluster_shells(ma,mb, threshold=None):
    summary=[]
    attempts=0
    for (n,b,v,verts,faces) in ma:
        for (n2,b2,t,verts2,faces2) in mb:
            if not clip_overlap(b,b2):continue
            attempts+=1
            q=v.overlap(t)
            if q:
                xyz=[sum((verts[k] for k in faces[h]),Vector((0,0,0)))/3 for h in sorted({i for i,_ in q})]
                if threshold is not None:
                    xyz=[p for p in xyz if p.z<threshold]
                if xyz:
                    summary.append({'part':n,'other':n2,'triangle_pairs':len(q),
                               'unique_part_triangle_centers':len(xyz),'xyz_bounds_m':bounds(xyz)})
    return attempts,summary

def native_polys_by_limb(obj):
    # With original/source indices (the stock Body keeps topology after arming).
    groups=[g.name for g in obj.vertex_groups]
    body=obj.data;body.calc_loop_triangles()
    sub={}
    for label,terms in {'legs':('UpperLeg','LowerLeg'),'arms':('UpperArm','LowerArm'),
                         'hands':('_Hand','Thumb','Index','Middle','Ring','Little')}.items():
        supported=[sum(g.weight for g in v.groups if any(k in groups[g.group] for k in terms))>=.24
                   for v in body.vertices]
        lines=[i for i,t in enumerate(body.loop_triangles) if sum(supported[j] for j in t.vertices)>=2]
        sub[label]=lines
    return sub

def foot_support(shards):
    points=[q for _,_,_,vs,_ in shards for q in vs]
    minz=min(d.z for d in points)
    contact=[p for p in points if p.z<=minz+.0015]
    return {'min_sole_z_m':minz,'sole_contact_xy_m':[sum(q[k] for q in contact)/len(contact) for k in (0,1)],
            'near_low_point_vertices':len(contact),'supports_at_ground_within_4mm': -.004<=minz<=.004}

def range_summary(samples):
    cols=lambda name,key=lambda r:r: [key(t[name]) for t in samples]
    rng=lambda x:[min(x),max(x)]
    sums={"sole_z_range_m":{s:rng(cols('shoes',lambda q:q[s]['min_sole_z_m'])) for s in ('L','R')}}
    sums.update({
        'frames_either_sole_below_minus_4mm':[r['frame'] for r in samples if
                min(q['min_sole_z_m'] for q in r['shoes'].values())<-.004],
        'frames_both_soles_above_6mm':[r['frame'] for r in samples if
                min(q['min_sole_z_m'] for q in r['shoes'].values())>.006],
        'true_hip_heading_travel_deg':samples[-1]["hip_heading_unwrapped_deg"]-samples[0]["hip_heading_unwrapped_deg"],
        'root_pose_horizontal_bounds_m':[[min(r['hip_xyz_m'][n] for r in samples),max(r['hip_xyz_m'][n] for r in samples)] for n in (0,1)],
        'unfiltered_potential_collision_frames_count':{k:sum(bool(r['possible_triangle_contacts'][k]) for r in samples)
                                                   for k in samples[0]['possible_triangle_contacts']},
    })
    return sums

def main():
    args=parse();sc=bpy.context.scene
    asset=Path(bpy.data.filepath)
    check_source=filepath_sha(asset)
    if check_source!=args.source_sha:raise RuntimeError(f'unexpected blend bytes {check_source}')
    if sc.frame_end!=args.count or sc.frame_start!=1 or sc.render.fps!=30 or sc.render.fps_base!=1:
        raise RuntimeError('Not exact authored Gate 4A native time interval')
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    body=bpy.data.objects['Body'];face=bpy.data.objects['Face']
    areas=category(sc.objects)
    limb_faces=native_polys_by_limb(body)
    if not all(areas.values()) or not all(limb_faces.values()):raise RuntimeError('missing intended mesh subgroup')
    if args.frames:
        groups=[tuple(map(int,x.split('-'))) for x in args.frames.split(',')]
        if any(len(x)>2 or min(x)<1 or max(x)>args.count or x[0]>x[-1] for x in groups):
            raise ValueError('frame override outside the actual Blender interval')
        allframes=sorted({n for pair in groups for n in range(pair[0],pair[-1]+1)})
    else:
        allframes=native_frame_set(args.stride,args.count)
    seen=[];started=time.monotonic();pair_counts=collections.Counter()
    last_yaw=None;angle=0.
    def in_world(s):return safe_world_bone(rig,s)
    for f in allframes:
        sc.frame_set(f);bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        def collect(o):return o.name,mesh(o,dg)
        shape_map={name:[shell(collect(o),support_only=name in ('shoe_L','shoe_R')) for o in li] for name,li in areas.items()}
        body_geo=collect(body)
        if len(body_geo[1][1])!=len(body.data.loop_triangles):raise RuntimeError('body evaluated topology differs from native labels')
        parts={n:[shell((n,body_geo[1]),ids)] for n,ids in limb_faces.items()}
        feet={s:foot_support(shape_map['shoe_'+s]) for s in ('L','R')}
        hip,hl,hr=in_world('C_Hips'),in_world('L_UpperLeg'),in_world('R_UpperLeg')
        d=hr-hl;yaw=math.degrees(math.atan2(d.y,d.x))
        if last_yaw is None:angle=yaw
        else:angle+=wrap_angle(yaw-last_yaw)
        last_yaw=yaw
        contacts={}
        for k,grpA,grpB,zmax in (
            ('hair_vs_jacket','hair','jacket',None),('hair_vs_hands','hair','hands',None),
            ('arms_vs_jacket','arms','jacket',None),('leg_vs_skirt','legs','skirt',hip.z+.025),
            ('opposed_solid_mary_janes','shoe_outer_L','shoe_outer_R',None),
            # A legitimately open boundary at the very top is allowed. Hits
            # >32mm below the highest actual sock vertex are the knee leak sentinel.
            ('leg_vs_left_sock_below_opening','legs','stocking_L',
             max(p[1][2][1] for p in shape_map['stocking_L'])-.032),
            ('leg_vs_right_sock_below_opening','legs','stocking_R',
             max(p[1][2][1] for p in shape_map['stocking_R'])-.032)):
            left=(shape_map if grpA in shape_map else parts)[grpA]
            right=(shape_map if grpB in shape_map else parts)[grpB]
            n,finds=cluster_shells(left,right,zmax)
            pair_counts[k]+=n;contacts[k]=finds
        row={'frame':f,'render_sample':f-1,'time':(f-1)/30,'hip_xyz_m':list(hip),'hip_heading_unwrapped_deg':angle,
             'shoes':feet,'possible_triangle_contacts':contacts,
             'eye_morph_values':{n:face.data.shape_keys.key_blocks[n].value for n in EYES if n in face.data.shape_keys.key_blocks}}
        for side in ('L','R'):
            row[side+'_elbow_angle_deg']=dir_angle(*(in_world(side+'_'+x) for x in ('UpperArm','LowerArm','Hand')))
            row[side+'_knee_angle_deg']=dir_angle(*(in_world(side+'_'+x) for x in ('UpperLeg','LowerLeg','Foot')))
        seen.append(row)
        if f==1 or f%30==1 or f==allframes[-1]:
            print('G4A_NATIVE_TRIANGLE_SCAN',f,{k:len(v) for k,v in contacts.items()},
                  {k:round(v['min_sole_z_m']*1000,2) for k,v in feet.items()},round(time.monotonic()-started,1),flush=True)
    if filepath_sha(asset)!=check_source:raise RuntimeError('source modified during optical QA')
    report={'schema':'suzu_gate4a_native_physics_qa_v1','sha256_blend':check_source,
            'scope':'Conservative world-space evaluated triangle candidates; authored internal seams or tangent contact can intersect. Requires actual camera adjudication.',
            'candidates_are_not_automatically_visible_penetrations':True,
            'tested_frames':allframes,'fps':30,'triangles_by_Body_part':{k:len(v) for k,v in limb_faces.items()},
            'physical_meshes':{k:[o.name for o in q] for k,q in areas.items()},
            'broadphase_attempts_by_pair':dict(pair_counts),'summary':range_summary(seen),'samples':seen}
    args.out.parent.mkdir(parents=True,exist_ok=True)
    tmp=args.out.with_suffix('.partial');tmp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');tmp.replace(args.out)
    print('G4A_NATIVE_TRIANGLE_FINAL',report['summary'],args.out,flush=True)

if __name__=='__main__':main()
