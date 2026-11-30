"""Read-only mild bend/twist audit on native V6 bones. Does not add actions or save an asset."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import os
import statistics
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from gate2_sections import CANONICAL, garment_mesh
from render_hair import VIEWS, SPAN_M, CENTER_Z_M, aim, configure, span_camera, studio

VERSION='gate2-waist-shell-poses-v1'
CASES=(
 ('neutral',0.,0.),('bend_3',3.,0.),('bend_6',6.,0.),('straight_back_4',-4.,0.),
 ('twist_left_4',0.,4.),('twist_left_8',0.,8.),('twist_right_4',0.,-4.),('twist_right_8',0.,-8.),
 ('bend_5_twist_left_6',5.,6.),('bend_5_twist_right_6',5.,-6.))
DIRECTIONS={'front':(0,1,0),'back':(0,-1,0),'left':(-1,0,0),'right':(1,0,0),
            'front_left':(-1,1,0),'front_right':(1,1,0),'back_left':(-1,-1,0),'back_right':(1,-1,0)}
ROTATIONS=(('J_Bip_C_Spine',.66,.60),('J_Bip_C_Chest',.24,.30),('J_Bip_C_UpperChest',.10,.10))
FOREGROUND_Z=(.934,1.155)
XY_CROP=.182

def short_sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def rotate_world(bpy, rig, pose, axis, angle):
    from mathutils import Quaternion, Vector
    center_q=(rig.matrix_world @ pose.matrix).to_quaternion()
    axis_local=center_q.inverted()@Vector(axis)
    pose.rotation_mode='QUATERNION'
    pose.rotation_quaternion=pose.rotation_quaternion @ Quaternion(axis_local,math.radians(angle))
    bpy.context.view_layer.update()

def union(parts):
    from mathutils.bvhtree import BVHTree
    base=0; vv=[]; ff=[]; nodes=[]
    for role,x in parts.items():
        for n,v,f in x:
            vv+=v
            ff.extend(tuple(i+base for i in tri)for tri in f)
            nodes.extend((role,n)for _ in f)
            base+=len(v)
    return BVHTree.FromPolygons(vv,ff,all_triangles=True),nodes

def pair_summary(a,b):
    if not a or not b:return {'triangle_pairs':0}
    m,ma=union({'a':a});n,mb=union({'b':b});coll=m.overlap(n)
    if not coll:return {'triangle_pairs':0}
    tri_centers=[]
    flata=[(v,q)for _,v,f in a for q in f]
    for hit,_ in coll:
        vv,tri=flata[hit]
        tri_centers.append(tuple(sum(vv[k][d]for k in tri)/3 for d in range(3)))
    return {'triangle_pairs':len(coll), 'shell_intersection_triangle_centroid_aabb_xyz_m':[
      [min(x[d]for x in tri_centers),max(x[d]for x in tri_centers)]for d in range(3)]}

def shell_rays(roles):
    from mathutils import Vector
    b,map_nodes=union(roles)
    out={}; pitch=.0025
    for direction,v in DIRECTIONS.items():
        n=Vector(v).normalized(); forward=-n; h=Vector((-n.y,n.x,0));vis={}; bad=[]
        count=0
        for i in range(round(-XY_CROP/pitch),round(XY_CROP/pitch)+1):
            u=i*pitch
            for z in range(round(FOREGROUND_Z[0]/pitch),round(FOREGROUND_Z[1]/pitch)+1):
                p=n*3+h*u+Vector((0,0,z*pitch))
                hit,_,ix,_=b.ray_cast(p,forward,7)
                if hit is None:continue
                count+=1
                role,name=map_nodes[ix]
                vis[role]=vis.get(role,0)+1
                x,y,zz=hit
                # Ignore the normal gap between arms and jacket and the intended front placket.
                flags=[]
                if role=='skin_body' and abs(x)<.090 and abs(y)<.182 and .976 <= zz <= 1.125:
                    flags.append('skin_between_skirt_and_jacket')
                if role=='blouse' and y < -.007 and abs(x) < .125:
                    flags.append('white_shirt_through_back')
                if role=='blouse' and zz < .985 and abs(x) < .085:
                    flags.append('white_shirt_below_skirt_waist_seam')
                if flags:bad.append((flags,[round(float(q),6)for q in hit],name))
        out[direction]={'raster_rays':count, 'visible_frontmost_triangle_hits':vis,'central_exterior_skin_or_wrong_side_shirt_rays':len(bad),
                        'max_first_8_hits_are_world_coordinates':bad[:8]}
    return out

def strain(poses,base):
    from mathutils import Vector
    out={}
    for role,g in poses.items():
        if role=='skin_body':continue
        ratios=[]
        for (name,cur,ft),(oname,original,faces) in zip(g,base[role]):
            if name!=oname or ft!=faces:raise RuntimeError('Same asset changes triangle layout during the test: '+name)
            edges=sorted(set(tuple(sorted((t[i],t[(i+1)%3])))for t in faces for i in range(3)))
            for a,b in edges:
                if not .955 <= (.5*(original[a][2]+original[b][2])) <= 1.137:continue
                length=math.dist(original[a],original[b])
                if length<.003:continue
                ratios.append(math.dist(cur[a],cur[b])/length)
        rr=sorted(ratios)
        out[role]={'test_edge_count':len(rr), 'length_ratio_p01_p50_p99':[
         rr[int((len(rr)-1)*q)] for q in (.01,.50,.99)] if rr else [],
         'max_abs_change_fraction':max((abs(q-1)for q in rr),default=0.)}
    return out

def main():
    import bpy
    from mathutils import Vector
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--roles',type=Path)
    p.add_argument('--renders',type=Path,help='Optional: true same-scale static stress sample PNGs, no saved poses')
    p.add_argument('--render-cases',default='neutral,bend_6,twist_left_8,twist_right_8,bend_5_twist_left_6,bend_5_twist_right_6')
    p.add_argument('--render-views',default='left,left_3q')
    p.add_argument('--samples',type=int,default=16)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    c=CANONICAL if a.roles is None else {**CANONICAL,**json.loads(a.roles.read_text())}
    src=Path(bpy.data.filepath);hh=short_sha(src);mt=src.stat().st_mtime_ns
    S=bpy.context.scene;S.frame_set(1);bpy.context.view_layer.update()
    r=next(o for o in S.objects if o.type=='ARMATURE')
    held={b.name:(b.matrix_basis.copy(),b.rotation_mode)for b in r.pose.bones}
    # Only the loaded audit memory is changed. Exact frame 1 animation pose is retained below.
    if r.animation_data:
        r.animation_data.use_nla=False
        r.animation_data.action=None
    def reset():
        for b in r.pose.bones:
            m,md=held[b.name];b.rotation_mode=md;b.matrix_basis=m
        bpy.context.view_layer.update()
    reset()
    def snapshot():
        dg=bpy.context.evaluated_depsgraph_get()
        rmap={k:[garment_mesh(bpy.data.objects[x],dg)for x in c[k]]
                 for k in ('jacket','blouse','waist_facing','pleats','ivory','sleeve_l','sleeve_r')}
        rmap['skin_body']=[garment_mesh(bpy.data.objects['Body'],dg)]
        return rmap
    baseline=snapshot()
    P=('J_Bip_C_Hips','J_Bip_C_Spine','J_Bip_C_Chest','J_Bip_C_UpperChest','J_Bip_C_Neck','J_Bip_L_Foot','J_Bip_R_Foot')
    def positions():return {k:list(r.matrix_world @ r.pose.bones[k].head)for k in P}
    bn=positions()
    result={'protocol':VERSION,'asset_sha256':hh,'fixture_source_action_frame':1,
      'test_waist_angular_distribution':[{'bone':a,'bend':b,'twist':t}for a,b,t in ROTATIONS],
      'fixed_hips_and_feet':True,'visible_rays_pitch_m':.0025,'rays_waist_z_range_m':FOREGROUND_Z,
      'diagnosis':'Overlap counts include intentional inner seams; use exterior rays and same-angle actual stress renders to distinguish new skin or white cloth through the back, tears, or new unnaturally broad overlap.',
      'poses':{},'capture_renders':[]}
    if a.renders:
        a.renders.mkdir(parents=True,exist_ok=True)
        cam=bpy.data.cameras.new('WaistAuditCamera');cam.type='ORTHO';cam.clip_start=.01;cam.clip_end=25.
        co=bpy.data.objects.new(cam.name,cam);S.collection.objects.link(co);S.camera=co
        light=studio(S);configure(S,608,1040,'CYCLES',a.samples);vs,hs=span_camera(cam,S,SPAN_M)
        result['capture_render_lock']={'wh':[608,1040],'camera_center_world_z_m':CENTER_Z_M,
           'ortho_vertical_span_m':vs,'axes_match_static_review':True,'studio':light,'cycles_samples':a.samples}
    for name,bend,twist in CASES:
        reset()
        for bone,b,t in ROTATIONS:
            if bend:rotate_world(bpy,r,r.pose.bones[bone],(1,0,0),-bend*b)
            if twist:rotate_world(bpy,r,r.pose.bones[bone],(0,0,1),twist*t)
        pp=positions();g=snapshot()
        assert all(math.dist(pp[x],bn[x])<=.000002 for x in ('J_Bip_C_Hips','J_Bip_L_Foot','J_Bip_R_Foot')), 'The stress fixture moved a locked leg anchor'
        pairs=[('jacket','blouse'),('jacket','waist_facing'),('jacket','pleats'),('blouse','waist_facing'),
               ('blouse','pleats'),('waist_facing','pleats'),('pleats','ivory')]
        q={'bend_deg':bend,'twist_deg':twist,'bone_heads_xyz_m':pp,
         'ordered_pairs_probe':{k+'__'+j:pair_summary(g[k],g[j])for k,j in pairs},
         'actual_frontmost_visible_waist':shell_rays(g), 'waist_fabric_edges_vs_neutral':strain(g,baseline)}
        result['poses'][name]=q
        print('POSE',name, 'upperchest delta_m',round(math.dist(pp['J_Bip_C_UpperChest'],bn['J_Bip_C_UpperChest']),6),
          'pair_hits',{k:x['triangle_pairs']for k,x in q['ordered_pairs_probe'].items()},
          'suspect_rays',sum(x['central_exterior_skin_or_wrong_side_shirt_rays']for x in q['actual_frontmost_visible_waist'].values()),flush=True)
        if a.renders and name in a.render_cases.split(','):
            for view in a.render_views.split(','):
                _,ang,d=VIEWS[view]; target=Vector((0.,0.,CENTER_Z_M));co.location=target+5*Vector(d);aim(co,target)
                save=a.renders/(name+'__'+view+'.png');temp=save.with_suffix('.pending.png');S.render.filepath=str(temp.resolve())
                bpy.ops.render.render(write_still=True)
                os.replace(temp,save)
                result['capture_renders'].append({'case':name,'view':view,'axis':d,'name':save.name,'sha256':short_sha(save)})
    assert src.stat().st_mtime_ns==mt and short_sha(src)==hh,'The audit did not have a frozen input.'
    a.out.parent.mkdir(parents=True,exist_ok=True)
    pending=a.out.with_suffix('.pending.json');pending.write_text(json.dumps(result,indent=2)+'\n');os.replace(pending,a.out)

if __name__=='__main__':main()
