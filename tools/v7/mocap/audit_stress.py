"""Read back the actual evaluated actor mesh and test the signed physical layers locally."""
from pathlib import Path
import argparse,hashlib,json,sys
import bpy,numpy as np
from mathutils.bvhtree import BVHTree

def groups(s):
    named={}
    named['hair']=[o for o in s.objects if o.type=='MESH' and any(k in o.name for k in ('I | deep cool underwash','II | waterfall main','II | raised wave crest',
                        'III | rounded pinna bridge','III | high pony overpass','III | free filigree')) and not o.name.startswith('V6 Ink')]
    named['jacket']=[o for o in s.objects if o.type=='MESH' and any(x in o.name for x in ('fitted short academy jacket','slim continuous sleeve')) and 'navy hull' not in o.name]
    named['skirt']=[o for o in s.objects if o.type=='MESH' and any(x in o.name for x in ('crisp sixteen knife pleats','softly scalloped ivory underskirt','split-gold skirt rail')) and 'navy hull' not in o.name]
    named['shoe']={c:[o for o in s.objects if o.type=='MESH' and o.name.startswith('V6 Gate2 Mary Jane '+c+' | ')]for c in 'LR'}
    named['sock']={c:s.objects['Step 2A second skin over-knee '+c]for c in 'LR'}
    if not all(named[k]for k in ['hair','jacket','skirt']):raise RuntimeError({k:len(v)for k,v in named.items()})
    return named
def data(o,dg):
    ev=o.evaluated_get(dg);m=ev.to_mesh()
    try:
        m.calc_loop_triangles()
        # Prevent lifetime-dependent mathutils references.
        co=[ev.matrix_world@v.co for v in m.vertices]
        idx=[tuple(tr.vertices)for tr in m.loop_triangles]
        return co,idx
    finally:ev.to_mesh_clear()
def bvh(co,t):
    if co and t:return BVHTree.FromPolygons(co,t,all_triangles=True,epsilon=0)
def joints_body(o,region,side=None):
    p=o.matrix_world
    c=[p@v.co for v in o.data.vertices]
    def rule(i):
        v=c[i];s=1 if side=='R'else -1
        if region=='thigh':return .50<v.z<.773 and .012<abs(v.x)<.165
        if region=='knee':return .35<v.z<.590 and .014<s*v.x<.155
        raise ValueError(region)
    return np.asarray([rule(i)for i in range(len(c))],bool)
def only(m,idx):
    co,t=m
    return bvh(co,[u for u in t if all(idx[j]for j in u)])
def across(A,B):
    pairs=[]
    for ka,a in A.items():
        if not a:continue
        for kb,b in B.items():
            if not b:continue
            h=a.overlap(b)
            if h:pairs.append([ka,kb,len(h)])
    return sorted(pairs,key=lambda x:-x[2])
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    p.add_argument('--frames',default='114,118,125,127,155,190,263,379,380,381,402,403,404,405,406,408,420,421,422')
    p.add_argument('--floor-only',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    st=Path(bpy.data.filepath);sha=hashlib.sha256(st.read_bytes()).hexdigest()
    s=bpy.context.scene
    f=list(range(1,601)) if a.frames=='all' else list(map(int,a.frames.split(',')))
    g=groups(s);b=s.objects['Body']
    marks={'thigh':joints_body(b,'thigh'),**{c:joints_body(b,'knee',c)for c in 'LR'}}
    rows={}
    for n in f:
        s.frame_set(n);dg=bpy.context.evaluated_depsgraph_get()
        [p0,p1]=[data(g['shoe'][c][0],dg) for c in 'LR']
        r={};sh={}
        for c in 'LR':
            points=[];ts=[]
            for o in g['shoe'][c]:
                a1,q=data(o,dg);q=[tuple(i+len(points)for i in tri)for tri in q];points.extend(a1);ts.extend(q)
            sh[c]=bvh(points,ts)if not a.floor_only else None
            k=min(range(len(points)),key=lambda j:points[j].z)
            r['shoe_'+c+'_actual_lowest_xyz_mm']=[round(1000*x,5)for x in points[k]]
        if not a.floor_only:
            hair={o.name:bvh(*data(o,dg))for o in g['hair']}
            coat={o.name:bvh(*data(o,dg))for o in g['jacket']}
            skirt={o.name:bvh(*data(o,dg))for o in g['skirt']}
            bodygeo=data(b,dg)
            th={'thigh':only(bodygeo,marks['thigh'])}
            r['hair_vs_real_jacket_and_sleeves']=across(hair,coat)
            r['skirt_vs_actual_thighs']=across(skirt,th)
            r['opposite_shoes_points']=len(sh['L'].overlap(sh['R']))
            r['actual_sock_vs_enclosed_knee_by_side']={}
            for c in 'LR':
                sc=bvh(*data(g['sock'][c],dg))
                r['actual_sock_vs_enclosed_knee_by_side'][c]=len(sc.overlap(only(bodygeo,marks[c])))
        rows[str(n)]=r
        if n%30==0 or len(f)<30:
            print('FRAME',n,json.dumps(r,separators=(',',':'))[:500],flush=True)
    val=[min(v['shoe_'+c+'_actual_lowest_xyz_mm'][2] for c in 'LR')for v in rows.values()]
    out={'model_sha256':sha,'actual_evaluated_mesh':True,'physics_frames':f,'cases':rows,
      'measured_pixel_independent_sole_min_mm':min(val),'actual_both_shoes_x_above_10mm_frames':sum(v>10 for v in val),
      'warning':'Raw evaluated surface intersections need view/region interpretation; no blanket artist PASS.'}
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
