"""Read-only, evaluated-mesh Gate 1 orthographic diagnostics; no material or asset writes."""
import argparse, collections, hashlib, json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def mesh(obj,dg):
    q=obj.evaluated_get(dg)
    geo=q.to_mesh()
    try:
        geo.calc_loop_triangles()
        return ([q.matrix_world@v.co for v in geo.vertices],[tuple(t.vertices) for t in geo.loop_triangles])
    finally:
        q.to_mesh_clear()

def union(tables):
    vertices=[];faces=[];labels=[]
    for name,(vv,ff) in tables.items():
        n=len(vertices)
        vertices.extend(vv)
        faces.extend(tuple(n+i for i in row) for row in ff)
        labels.extend([name]*len(ff))
    return BVHTree.FromPolygons(vertices,faces,all_triangles=True),labels

def bounds(vv):
    return [(min(v[k] for v in vv),max(v[k] for v in vv)) for k in range(3)]

def clip_overlap(a,b):
    return all(max(a[k][0],b[k][0])<=min(a[k][1],b[k][1]) for k in range(3))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    src=Path(bpy.data.filepath);sh=hashlib.sha256(src.read_bytes()).hexdigest();mt=src.stat().st_mtime_ns
    scene=bpy.context.scene;scene.frame_set(1);bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    all_geo={o.name:mesh(o,dg) for o in scene.objects if o.type=='MESH' and not o.hide_render and
             not any(m in o.name.lower() for m in ('| ink backfaces','/ navy hull','/ cold contour',' bow loop outline'))}
    all_geo={k:v for k,v in all_geo.items() if all(v)}
    hair={k:v for k,v in all_geo.items() if k.startswith('V6 ')}
    jacket={k:v for k,v in all_geo.items() if k.startswith(('Step 2A fitted short academy jacket','Step 2A slim continuous sleeve',
                         'Step 2A inward tucked Oxford blouse','Step 2A white raised neck stand','Step 2A folded high lapel'))}
    stock={k:bounds(v[0]) for k,v in {**hair,**jacket}.items()}
    overlaps=[];pair_candidates=0
    h_bvh={k:union({k:v})[0] for k,v in hair.items()}
    j_bvh={k:union({k:v})[0] for k,v in jacket.items()}
    for k,t in h_bvh.items():
        for j,u in j_bvh.items():
            if not clip_overlap(stock[k],stock[j]):continue
            pair_candidates+=1;hits=t.overlap(u)
            if hits:
                z=[float(sum(hair[k][0][vi].z for vi in hair[k][1][ht])/3) for ht,jt in hits]
                overlaps.append({'hair':k,'garment':j,'overlaps':len(hits),'hair_triangle_centroid_z_m':[min(z),max(z)]})
    full,labels=union(all_geo)
    bb,_=union({'Body':all_geo['Body']})
    hb,hl=union(hair)
    f=1.88/620
    probe=[]
    for theta in range(-100,101,10):
        cc=math.radians(theta); normal=Vector((math.sin(cc),-math.cos(cc),0))
        h=Vector((-normal.y,normal.x,0)); target=-normal
        total=on=0; examples=[]
        for sx in range(-40,41):
            for iz in range(64):
                z=1.461+iz*.00215
                start=normal*4+h*sx*.00205+Vector((0,0,z))
                b,_,__,bd=bb.ray_cast(start,target,9)
                if b is None or b.y>-.015: continue
                total+=1
                w,wn,wi,wd=hb.ray_cast(start,target,9)
                if w is None or wd>bd-1e-5:
                    g,gn,gi,gd=full.ray_cast(start,target,9)
                    if g is not None and labels[gi]=='Body':
                        on+=1
                        if len(examples)<3:examples.append([round(float(q),6) for q in b])
        probe.append({'degrees_from_back_towards_positive_x':theta,'body_rear_projection_rays':total,
                      'visible_body_first_intersections':on,'samples_world_m':examples})
    crescent='V5 relief-beveled gilt crescent'
    b=bounds(all_geo[crescent][0]);native,pixels={},{}
    for name,theta in (('left_true',-90),('left_rear_45',-45),('left_front_45',-135),('true_front',180)):
        cc=math.radians(theta);normal=Vector((math.sin(cc),-math.cos(cc),0))
        h=Vector((-normal.y,normal.x,0));direct=-normal
        verts=all_geo[crescent][0]
        xx=[v.dot(h) for v in verts];yy=[v.z for v in verts]
        lx,hx=min(xx),max(xx);ly,hy=min(yy),max(yy)
        quant=.00035
        vv=[];grid=collections.Counter()
        for i in range(round((hx-lx)/quant)+1):
            for j in range(round((hy-ly)/quant)+1):
                uu,z=lx+i*quant,ly+j*quant
                pt=normal*4+h*uu+Vector((0,0,z))
                hit,_,ix,_=full.ray_cast(pt,direct,9)
                if hit is not None:
                    grid[labels[ix]]+=1
                    if labels[ix]==crescent: vv.append((uu,z))
        vis=([max(v[0] for v in vv)-min(v[0] for v in vv),max(v[1] for v in vv)-min(v[1] for v in vv)] if vv else [0,0])
        native[name]={'entire_width_height_mm':[(hx-lx)*1000,(hy-ly)*1000],'actual_frontmost_visible_extent_mm':[x*1000 for x in vis],
                      'actual_visible_width_height_eq_wip_px':[x/f for x in vis],'ray_pitch_mm':quant*1000,
                      'first_hit_ray_counts':dict(grid),'gold_frontmost':len(vv)}
    out={'blend_sha256':sh,'frame':int(scene.frame_current),'candidate_hair_mesh_count':len(hair),
         'evaluated_wardrobe_candidate_meshes':list(jacket),'surface_collision_pair_candidates':pair_candidates,
         'hair_wardrobe_triangle_intersections':overlaps,'crescent_evaluated_world_aabb_m':b,
         'crescent_exact_projection_and_occlusion':native,'scalp_audit_region_m':{'rear_z':[1.461,1.461+63*.00215],
            'selected_body_hit_world_y_max':-.015,'view_plane_width':.164,'pitch':[.00205,.00215]},
         'hemi_side_sweep_scalp_priority':probe}
    assert src.stat().st_mtime_ns==mt and hashlib.sha256(src.read_bytes()).hexdigest()==sh
    a.out.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
    print('GATE1_PHYS',sh,'hair',len(hair),'intersection',overlaps,'scalp',[r['visible_body_first_intersections'] for r in probe],
          'crescent left',native['left_true'])
if __name__=='__main__':main()
