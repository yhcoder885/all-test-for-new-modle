"""Check real evaluated volumes without moving the model or changing its lighting."""
import bpy,bmesh,hashlib,json,math,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter

def evaluated(o, dg):
    q=o.evaluated_get(dg)
    m=q.to_mesh()
    m.calc_loop_triangles()
    vs=[q.matrix_world @ v.co for v in m.vertices]
    fs=[tuple(t.vertices) for t in m.loop_triangles]
    q.to_mesh_clear()
    return vs,fs

def combine(rows):
    vv=[];ff=[];ns=[]
    for name,v,f in rows:
        i=len(vv);vv.extend(v);ff.extend(tuple(i+j for j in t) for t in f);ns.extend([name]*len(f))
    return BVHTree.FromPolygons(vv,ff,all_triangles=True,epsilon=0),ns

def contour_row_z(z,hair):
    vals=[]
    for n,vs,fs in hair:
        if not any(k in n for k in ('wash','waterfall main','wave crest')):continue
        for t in fs:
            p=[vs[x] for x in t]
            for k in range(3):
                a,b=p[k],p[(k+1)%3]
                if (a.z<=z<b.z or b.z<=z<a.z) and a.z!=b.z:
                    y=a.y+(b.y-a.y)*(z-a.z)/(b.z-a.z)
                    if y<-.025:vals.append(y)
    return {'z_m':z,'span_y_m':max(vals)-min(vals),'range_y_m':[min(vals),max(vals)]} if vals else None

scene=bpy.context.scene
arg=sys.argv[sys.argv.index('--')+1:]
anim=[int(f) for f in arg[1:] or (1,30,86,145,172,233,286,342)]
c=lambda o:o.get('hair_role') is not None
hair=[o for o in scene.objects if o.type=='MESH' and c(o)]
ward=[o for o in scene.objects if o.type=='MESH' and (any(n in o.name for n in ('academy jacket','continuous sleeve','raised neck stand','fitted gilt jacket hem','closed shoulder gusset','continuous tailored waist facing')))]
report={'input':Path(bpy.data.filepath).name,'blend_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'units':'m','evaluated_jacket_objects':[o.name for o in ward],
        'audited_frames':anim,'jacket_triangle_intersection_pairs':{}}
for f in anim:
    scene.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
    rows=[(o.name,*evaluated(o,dg)) for o in hair]
    ward_rows=[(o.name,*evaluated(o,dg)) for o in ward]
    ht,hn=combine(rows);wt,wn=combine(ward_rows)
    report['jacket_triangle_intersection_pairs'][str(f)]=[
      dict(hair=k[0],garment=k[1],pairs=n)
      for k,n in Counter((hn[j],wn[i]) for j,i in ht.overlap(wt)).most_common()]
    if f==1:
        scalp=[t for t in rows if 'V6 Ink' not in t[0]]
        bt,bn=combine([('Body',*evaluated(scene.objects['Body'],dg))]); st,sn=combine(scalp)
        misses=[];deltas=[];runs={}
        for a in [-90,-80,-70,-60,-50,-40,-30,-20,-10,0,10,20,30,40,50,60,70,80,90]:
            dr=Vector((math.sin(math.radians(a)),-math.cos(math.radians(a)),0))
            sep=Vector((-dr.y,dr.x,0))
            total=0;missing=0
            for iz in range(35):
                z=1.465+iz*.004
                for ix in range(-23,24):
                    co=dr*.60+sep*(ix*.004)+Vector((0,0,z));di=-dr
                    b,no,k,d=bt.ray_cast(co,di)
                    if b is None or not (b.y<-.045 and no.dot(dr)>.35):continue
                    h,hno,j,dd=st.ray_cast(co,di)
                    total+=1
                    if h is None or d-dd < -.00025:
                        missing+=1
                        misses.append([a,ix*.004,z,*b,None if h is None else d-dd])
                    else:deltas.append(d-dd)
            runs[a]=[total,missing]
        report['back_scalp_clearance']={'angle_from_back_deg_to_[posterior_skull_rays,uncovered]':runs,
           'worst_30_uncovered':sorted(misses,key=lambda x:0 if x[-1] is None else x[-1])[:30],
           'uncovered':len(misses),'min_cover_margin_m':min(deltas) if deltas else None}
        report['unposed_y_depth_of_draped_hair_without_pony_at_real_horizontal_sections']=[
            contour_row_z(z,scalp) for z in (1.21,1.23,1.25,1.27,1.29,1.31,1.33,1.35,1.37)]
        manifold=[]
        for o in hair:
            if str(o.get('hair_role'))=='outline':continue
            bm=bmesh.new();bm.from_mesh(o.data)
            n=sum(not e.is_manifold for e in bm.edges); volume=bm.calc_volume(signed=True)
            manifold.append([o.name,n,volume]);bm.free()
        report['closed_strand_mesh_nonmanifold_edges_and_signed_volumes']=manifold
        old=scene.objects['V5 relief-beveled gilt crescent']
        cres=bpy.context.evaluated_depsgraph_get()
        cv,cf=evaluated(old,cres)
        y0,y1=min(p.y for p in cv),max(p.y for p in cv)
        z0,z1=min(p.z for p in cv),max(p.z for p in cv)
        ct,cn=combine([('crescent',cv,cf)])
        pure_left=Vector((1,0,0));visible=0;attempted=0
        noncres=[(o.name,*evaluated(o,dg)) for o in scene.objects if o.type=='MESH' and o!=old and not o.hide_render and not o.get('hair_role')]
        nt,nn=combine(scalp+noncres)
        for i in range(80):
            for j in range(80):
                o=Vector((-.6,y0+(i+.5)*(y1-y0)/80,z0+(j+.5)*(z1-z0)/80))
                _,_,k,di=ct.ray_cast(o,pure_left)
                if k is None:continue
                attempted+=1
                _,_,k2,d2=nt.ray_cast(o,pure_left)
                if k2 is None or d2>=di:visible+=1
        report['new_beveled_crescent']={'projection':'anatomical -X 90 degrees','projected_height_m':z1-z0,
           'projected_width_m':y1-y0,'actual_cast_on_moon':attempted,'unoccluded_by_other_meshes':visible,
           'unoccluded_fraction':visible/attempted}
Path(arg[0]).write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print('REAL_GEOMETRY',json.dumps({k:v for k,v in report.items() if k not in ('closed_strand_mesh_nonmanifold_edges_and_signed_volumes',)},indent=2))
