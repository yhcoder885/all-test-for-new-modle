"""Measure the real evaluated Gate 2 surfaces, in metres, without changing the asset.

Coordinates: +Y chest / toe direction, +Z up, -X anatomical left. The hair,
arms, piping, shadows and transparent board backgrounds do not count as torso.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

CANONICAL={'jacket':['Step 2A fitted short academy jacket'],
 'blouse':['Step 2A inward tucked Oxford blouse'],
 'waist_facing':['Step 2A continuous tailored waist facing'],
 'pleats':['Step 2A crisp sixteen knife pleats'],
 'ivory':['Step 2A softly scalloped ivory underskirt'],
 'sleeve_l':['Step 2A slim continuous sleeve L'],
 'sleeve_r':['Step 2A slim continuous sleeve R'],
 'stocking_l':['Step 2A second skin over-knee L'],
 'stocking_r':['Step 2A second skin over-knee R'],
 'shoe_l':['Step 2A small patent leather Mary Jane L'],
 'shoe_r':['Step 2A small patent leather Mary Jane R']}
LOCK={'capture_wh':[608,1040], 'orthographic_center_z_m':.835,
 'vertical_span_m':1.88, 'gate1_alpha_top_bottom_exclusive':[51,1000],
 'bust_height_pct':[24,31], 'waist_height_pct':[38,40],
 'torso_slice_pitch_m':.001, 'bust_fixed_section_z_m':1.220,
 'waist_fixed_section_z_m':1.014, 'shoulder_fixed_section_z_m':1.275,
 'skirt_fixed_section_z_m':.716,'hem_band_m_above_lowest_navy_mesh':.008,
 'skirt_waist_fixed_section_z_m':.988,
 'forearm_primary_fraction_elbow_to_wrist':.8, 'forearm_height_range_pct':[41,48],
 'round24_5_targets':{'waist_decrease_pct':[22,26], 'waist_y_over_bust_y':[.74,.78], 'front_waist_x_over_shoulder_x':[.68,.74], 'jacket_hem_height_pct_approx':38.5,
 'skirt_depth_expansion_pct':[70,85], 'sleeve_forearm_depth_increase_pct':[20,25], 'wrist_cuff_height_pct_approx':49.}}

def percentile_y_world(p):
    w,h=LOCK['capture_wh'];a,b=LOCK['gate1_alpha_top_bottom_exclusive']
    pix=a+(b-a)*float(p)/100.
    return LOCK['orthographic_center_z_m']+(.5-pix/h)*LOCK['vertical_span_m']

def world_to_percentile(z):
    high=percentile_y_world(0);lo=percentile_y_world(100)
    return 100*(high-z)/(high-lo)

def split_cast(parts, value, coordinate):
    """Exact intersection of each actual triangle with a plane; no voxel or nearest-ring approximation."""
    points=[]; eps=1e-9
    for name, vertices, faces in parts:
        signed=[coordinate(x)-value for x in vertices]
        for ids in faces:
            for i,j in zip(ids,(ids[1],ids[2],ids[0])):
                si=signed[i]; sj=signed[j]
                if abs(si)<eps:
                    points.append((name,vertices[i]))
                if si*sj<0 and abs(si)>eps and abs(sj)>eps:
                    k=si/(si-sj)
                    points.append((name,tuple(vertices[i][a]+(vertices[j][a]-vertices[i][a])*k for a in range(3))))
    return points

def section_span(parts, value, zaxis=2):
    p=split_cast(parts,value,lambda v:v[zaxis])
    if not p:return None
    bounds=[[min(u[a] for _,u in p),max(u[a] for _,u in p)] for a in range(3)]
    return {'section_axis_xyz':zaxis,'plane_m':value,
            'surfaces':sorted(set(n for n,_ in p)), 'bounds_xyz':bounds,
            'span_xyz':[hi-lo for lo,hi in bounds]}

def select_profile_landmarks(profile,bust_bounds,waist_bounds):
    def best(bounds,ismax):
        q=[u for u in profile if bounds[0] <= u['z_m'] <= bounds[1] and u['depth_m']>0]
        if not q:raise ValueError('No actual torso mesh found within required anatomical height range: '+str(bounds))
        return (max if ismax else min)(q,key=lambda p:p['depth_m'])
    return best(bust_bounds,True), best(waist_bounds,False)

def dot(a,b):return sum(x*y for x,y in zip(a,b))
def minus(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,b):return tuple(x*b for x in a)
def norm(a):return mul(a,1/math.sqrt(dot(a,a)))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])

def garment_mesh(o,dg):
    q=o.evaluated_get(dg); mesh=q.to_mesh()
    try:
        mesh.calc_loop_triangles()
        return o.name, [tuple(q.matrix_world@v.co)for v in mesh.vertices], [
            tuple(t.vertices)for t in mesh.loop_triangles]
    finally:
        q.to_mesh_clear()

def make_role_groups(bpy,dg,config):
    config={k:list(v) for k,v in config.items()}
    # Old approved assets have a single shoe. Revised shoes have separate
    # structural meshes. Apply the same projection metric to their union.
    for side in ('l','r'):
        k='shoe_'+side
        prefix=f'V6 Gate2 Mary Jane {side.upper()} | '
        if config[k]==CANONICAL[k] and not bpy.data.objects.get(config[k][0]):
            qa=sorted(o.name for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(prefix)
              and any(x in o.name[len(prefix):]for x in ('welt', 'low block heel', 'patent vamp','instep strap')))
            if len(qa)<3:raise ValueError('Could not identify the outer shoe meshes for '+side)
            config[k]=qa
    ro={k:[garment_mesh(bpy.data.objects[part],dg) for part in v] for k,v in config.items()}
    if any(not ro[k] for k in CANONICAL):raise ValueError('empty required garment role')
    return ro

def bone_point(rig,name):
    return tuple(rig.matrix_world @ rig.pose.bones[name].head)

def sleeve(rig,side,parts):
    elbow=bone_point(rig,f'J_Bip_{side}_LowerArm');wrist=bone_point(rig,f'J_Bip_{side}_Hand')
    vec=minus(wrist,elbow);axis=norm(vec)
    depth_axis=norm(minus((0.,1.,0.),mul(axis,axis[1])))
    side_axis=cross(depth_axis,axis)
    profile=[]
    for i in range(40,100):
        t=i/100
        part=split_cast(parts,t*math.sqrt(dot(vec,vec)),lambda p:dot(minus(p,elbow),axis))
        if not part:continue
        py=[dot(p,depth_axis)for _,p in part];px=[dot(p,side_axis) for _,p in part]
        profile.append({'t_elbow_to_wrist':t,'section_center_z_m':elbow[2]+t*vec[2],
                        'section_percent_top_foot':world_to_percentile(elbow[2]+t*vec[2]),'side_depth_m':max(py)-min(py),
                        'orthogonal_width_m':max(px)-min(px)})
    return {'elbow_xyz':elbow, 'wrist_xyz':wrist, 'section_normal_xyz':axis,
      'projected_y_cross_cut_axis_xyz':depth_axis,
      'profile':profile,
      'primary_section':next((x for x in profile if x['t_elbow_to_wrist']==LOCK['forearm_primary_fraction_elbow_to_wrist']),None)}

def leg_profile(sock,shoe):
    combo=sock+shoe
    vals=[]
    for i in range(20,181):
        z=.001*i; cur=section_span(combo,z);sock_z=section_span(sock,z);shoe_z=section_span(shoe,z)
        if cur:
            vals.append({'z_m':z,'outer_back_m':cur['bounds_xyz'][1][0],'outer_front_m':cur['bounds_xyz'][1][1],
                         'sock_y':None if sock_z is None else sock_z['bounds_xyz'][1],
                         'shoe_y':None if shoe_z is None else shoe_z['bounds_xyz'][1]})
    def deltas(seq,k):
        return [abs(r[k]-l[k])for l,r in zip(seq,seq[1:])]
    bott=[r for r in vals if .050 <= r['z_m'] <= .110]
    ylo,yhi=min(v[1]for _,vv,_ in shoe for v in vv),max(v[1]for _,vv,_ in shoe for v in vv)
    basez=min(v[2]for _,vv,_ in shoe for v in vv)
    sole=[]
    for i in range(2,99):
        t=i/100.;y=ylo+t*(yhi-ylo);sec=section_span(shoe,y,zaxis=1)
        if sec:sole.append({'sole_y_fraction_heel_to_toe':t,'y_m':y,
            'sole_bottom_from_lowest_m':sec['bounds_xyz'][2][0]-basez, 'shoe_top_from_lowest_m':sec['bounds_xyz'][2][1]-basez})
    return {'stocking_and_shoe_integrated_visible_side':vals, 'ankle_max_per_1mm_slice_forward_backward_extent_step_mm':[
      1000*max(deltas(bott,k),default=0.) for k in ('outer_front_m','outer_back_m')],
      'shoe_lowest_z_m':basez,'shoe_y_heel_toe_m':[ylo,yhi],
      'midsole_25to65pct_max_ground_gap_mm':1000*max((r['sole_bottom_from_lowest_m']for r in sole if .25<=r['sole_y_fraction_heel_to_toe']<=.65),default=0.),
      'side_sole_ground_clearance_profile':sole,
      'native_stocking_only_max_delta_per_1mm_slice_front_back_mm':[1000*max([
          abs(a['sock_y'][k]-b['sock_y'][k]) for a,b in zip(bott,bott[1:])
          if a['sock_y'] and b['sock_y']],default=0.) for k in (1,0)]}

def posture(bpy,dg,rig,roles):
    '''Physical gold cuff ring centers, jacket rear hem and relaxed arm alignment.'''
    jacket_verts=[v for _,vv,_ in roles['jacket'] for v in vv]
    posterior=[v for v in jacket_verts if v[1]<-.040 and abs(v[0])<.065]
    low=min(v[2] for v in posterior)
    floor=[v for v in posterior if v[2] <= low+.003]
    z=statistics.median(v[2]for v in floor)
    out={'jacket_center_back_hem_actual_z_m':z,
         'jacket_center_back_edge_low_high_z_m':[min(v[2]for v in floor),max(v[2]for v in floor)],
         'jacket_center_back_hem_pct':world_to_percentile(z),
         'jacket_back_hem_measurement_rule':'median of posterior x±65mm points within 3mm of lowest Z (no trim).'}
    for side in ('L','R'):
        cuff=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('Step 2A tapered double-gilt cuff '+side)]
        stable=[(min(v[2]for v in vv),max(v[2]for v in vv),name)for name,vv,_ in [garment_mesh(o,dg)for o in cuff]]
        if stable:
            a,b,c=min(stable,key=lambda p:(p[0]+p[1])/2)
            out['cuff_'+side.lower()]={'mesh':c,'center_z_m':(a+b)/2,'height_pct':world_to_percentile((a+b)/2),'z_minmax_m':[a,b]}
        sh=bone_point(rig,f'J_Bip_{side}_UpperArm');el=bone_point(rig,f'J_Bip_{side}_LowerArm');wr=bone_point(rig,f'J_Bip_{side}_Hand')
        out['wrist_arm_axis_'+side.lower()]={'shoulder_xyz_m':sh,'elbow_xyz_m':el,'wrist_xyz_m':wr,
        'wrist_height_pct':world_to_percentile(wr[2]),'signed_wrist_forward_from_shoulder_mm':1000*(wr[1]-sh[1]),
        'signed_wrist_forward_from_elbow_mm':1000*(wr[1]-el[1])}
    return out

def skirt_and_hand(bpy,dg,sk,h,sw):
    hem=h['plane_m']; waist=sw['plane_m']
    p=[]
    for i in range(round(1000*hem)+2,round(1000*waist)-2):
        z=i*.001; cc=section_span(sk,z)
        if not cc:continue
        a=(z-hem)/(waist-hem)
        line=[u+a*(v-u)for u,v in zip(h['bounds_xyz'][1],sw['bounds_xyz'][1])]
        b,f=cc['bounds_xyz'][1]
        p.append({'z_m':z,'height_pct':world_to_percentile(z),'y_back_m':b,'y_front_m':f,
          'extra_bell_front_mm_vs_linear_waist_hem':1000*(f-line[1]),
          'extra_bell_back_mm_vs_linear_waist_hem':1000*(line[0]-b)})
    # Hand position is purely optical provenance: identify native hand/finger vertex groups and evaluated world surface.
    hands={}
    obj=bpy.data.objects.get('Body')
    if obj:
        _,xyz,_=garment_mesh(obj,dg)
        if len(xyz)==len(obj.data.vertices):
            for side in ('L','R'):
                pre='J_Bip_'+side+'_'
                hand_group={g.index for g in obj.vertex_groups if g.name.startswith(pre)and any(x in g.name[len(pre):]for x in
                    ('Hand','Thumb','Index','Middle','Ring','Little'))}
                hand=[xyz[v.index]for v in obj.data.vertices if sum(g.weight for g in v.groups if g.group in hand_group)>.5]
                if hand:
                    peak=max(v[1]for v in hand)
                    hands[side]={'evaluated_hand_vertices':len(hand),'max_front_y_m':peak,'lower_z_m':min(v[2]for v in hand),
                      'hem_leads_entire_hand_front_mm':1000*(h['bounds_xyz'][1][1]-peak)}
    return {'hem_vs_waist_actual_expansion_pct':100*(h['span_xyz'][1]/sw['span_xyz'][1]-1),
      'front_and_back_navy_skirt_plane_profile':p, 'native_hand_compare':hands}

def run(bpy, config, frame, pose=None):
    scene=bpy.context.scene;scene.frame_set(frame);bpy.context.view_layer.update()
    if pose is not None:
        # Imported only for pose-aware Blender jobs. The original source is not saved.
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        from gate2_review_pose import apply_pose
        apply_pose(bpy,pose)
    dg=bpy.context.evaluated_depsgraph_get()
    roles=make_role_groups(bpy,dg,config)
    torso=roles['jacket']+roles['blouse']+roles['waist_facing']
    shoulder=roles['jacket']+roles['sleeve_l']+roles['sleeve_r']
    sk=roles['pleats'];hem=min(p[2] for _,v,_ in sk for p in v)+LOCK['hem_band_m_above_lowest_navy_mesh']
    p=[]
    for iz in range(970,1302):
        z=.001*iz;cur=section_span(torso,z)
        if not cur:continue
        p.append({'z_m':z,'depth_m':cur['span_xyz'][1],'width_m':cur['span_xyz'][0],
                  'y_back_m':cur['bounds_xyz'][1][0], 'y_front_m':cur['bounds_xyz'][1][1],
                  'surfaces':cur['surfaces']})
    b,w=select_profile_landmarks(p,tuple(sorted(percentile_y_world(x)for x in LOCK['bust_height_pct'])),
                                  tuple(sorted(percentile_y_world(x)for x in LOCK['waist_height_pct'])))
    fixed_b=section_span(torso,LOCK['bust_fixed_section_z_m'])
    fixed_w=section_span(torso,LOCK['waist_fixed_section_z_m'])
    s=section_span(shoulder,LOCK['shoulder_fixed_section_z_m'])
    h=section_span(sk,hem)
    hs=section_span(sk,LOCK['skirt_fixed_section_z_m'])
    sw=section_span(sk+roles['waist_facing'],LOCK['skirt_waist_fixed_section_z_m'])
    wb=section_span(torso,.988)
    lean=0
    if wb and b['z_m']!=.988:
        k=(w['z_m']-.988)/(b['z_m']-.988)
        base=wb['bounds_xyz'][1][0]
        lean=(w['y_back_m']- (base+(b['y_back_m']-base)*k))*1000
    if not all((fixed_b,fixed_w,s,h,sw)):
        raise ValueError('A mandatory cut cannot hit real geometry; check role mapping and world scale.')
    sec={'waist_Y_over_bust_Y':w['depth_m']/b['depth_m'],
         'waist_cut_percent':100*(1-w['depth_m']/b['depth_m']),
         'waist_X_over_shoulder_X':w['width_m']/s['span_xyz'][0],
         'skirt_hem_Y_over_waist_Y':h['span_xyz'][1]/w['depth_m'],
         'skirt_hem_expansion_percent':100*(h['span_xyz'][1]/w['depth_m']-1),
         'skirt_hem_Y_over_actual_skirt_waist_Y':h['span_xyz'][1]/sw['span_xyz'][1],
         'skirt_hem_X_over_actual_skirt_waist_X':h['span_xyz'][0]/sw['span_xyz'][0],
         'lumbar_midpoint_back_indent_mm_vs_rib_to_waistband_segment':lean,
         'fixed_waist_Y_over_fixed_bust_Y':fixed_w['span_xyz'][1]/fixed_b['span_xyz'][1],
         'fixed_waist_X_over_fixed_shoulder_X':fixed_w['span_xyz'][0]/s['span_xyz'][0],
         'fixed_hem_Y_over_fixed_waist_Y':None if not hs else hs['span_xyz'][1]/fixed_w['span_xyz'][1],
         'skirt_hem_forward_outset_from_waist_actual_mm':1000*(h['bounds_xyz'][1][1]-sw['bounds_xyz'][1][1]),
         'skirt_hem_rear_outset_from_waist_actual_mm':1000*(sw['bounds_xyz'][1][0]-h['bounds_xyz'][1][0])}
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    return {'frame':frame,'review_pose_file_sha256':None if pose is None else hashlib.sha256(pose.read_bytes()).hexdigest(),
      'preset':LOCK,'stance':posture(bpy,dg,rig,roles),'actual_skirt_depth_curve_and_hand':skirt_and_hand(bpy,dg,sk,h,sw),'role_mapping':{k:[name for name, v,f in group]for k,group in roles.items()},
      'method':'world XY intersections of evaluated triangulated wearable meshes; scan intervals defined on Gate 1 full-body anchors; no torso overlaid garment ornaments, sleeves or hair',
      'primary_ratios':sec, 'landmarks':{'bust_profile_max':b,'waist_profile_min':w,
          'fixed_bust':fixed_b,'fixed_waist':fixed_w,'fixed_shoulder':s,'hem_low_edge_plus_8mm':h,
          'fixed_hem':hs,'actual_upper_skirt_waist':sw},'all_1mm_torso_sections':p,
      'left_sleeve':sleeve(rig,'L',roles['sleeve_l']),'right_sleeve':sleeve(rig,'R',roles['sleeve_r']),
      'left_leg':leg_profile(roles['stocking_l'],roles['shoe_l']),
      'right_leg':leg_profile(roles['stocking_r'],roles['shoe_r'])}

def args_and_run():
    import bpy
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--roles',type=Path)
    p.add_argument('--compare',type=Path,help='Gate 1 independently measured JSON for sleeve and ankle delta')
    p.add_argument('--frame',type=int,default=1);p.add_argument('--pose',type=Path)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    src=Path(bpy.data.filepath);h=hashlib.sha256(src.read_bytes()).hexdigest()
    conf=CANONICAL if a.roles is None else {**CANONICAL,**json.loads(a.roles.read_text())}
    out=run(bpy,conf,a.frame,a.pose);out['blend_sha256']=h
    if a.compare:
        ref=json.loads(a.compare.read_text());d={}
        for loc in ('left','right'):
            q=out[loc+'_sleeve']['primary_section'];r=ref[loc+'_sleeve']['primary_section']
            if q and r:
                d[loc+'_sleeve_side_depth_change_percent']=100*(q['side_depth_m']/r['side_depth_m']-1)
            old={p['t_elbow_to_wrist']:p for p in ref[loc+'_sleeve']['profile']}
            delta=[]
            for u in out[loc+'_sleeve']['profile']:
                p=old.get(u['t_elbow_to_wrist'])
                if p:
                    delta.append({'t_elbow_to_wrist':u['t_elbow_to_wrist'],
                     'section_percent_top_foot':u['section_percent_top_foot'],
                     'side_depth_expansion_pct':100*(u['side_depth_m']/p['side_depth_m']-1)})
            lower=[v for v in delta if 41.<=v['section_percent_top_foot']<=48.]
            d[loc+'_sleeve_lower_pct_window_change_peak']=max(lower,key=lambda u:u['side_depth_expansion_pct'])if lower else None
            d[loc+'_sleeve_slab_expansion_from_skeleton_equal_forearm_stations']=delta
        out['comparison_to_gate1']={'sha256':ref['blend_sha256'],**d}
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
    print('GATE2_SECTIONS',h,json.dumps(out['primary_ratios']),flush=True)

if __name__=='__main__':args_and_run()
