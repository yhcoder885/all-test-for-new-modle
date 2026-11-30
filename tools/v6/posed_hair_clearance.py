"""Scene-space evaluated surface overlap versus wardrobe during native rig action."""
import argparse, hashlib, json, sys, time
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, str(Path(__file__).resolve().parent))
from physical_capture_qa import bounds, clip_overlap, mesh

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--end',type=int,default=342)
    p.add_argument('--stride',type=int,default=1)
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    sc=bpy.context.scene
    matcher=('fitted short academy jacket','slim continuous sleeve','white raised neck stand','fitted gilt jacket hem',
      'closed shoulder gusset','folded high lapel','inward tucked Oxford blouse','continuous tailored waist facing')
    cols=[o for o in sc.objects if o.type=='MESH' and not o.hide_render and
          (any(m in o.name for m in matcher) or o.name.startswith('V5 closed shoulder gusset'))]
    # Include actual ink meshes; the long-hair contours must not breach a jacket surface either.
    hair=[o for o in sc.objects if o.type=='MESH' and not o.hide_render and o.name.startswith('V6 ')]
    starts=time.monotonic();results={};n_checked=0
    all_frames=sorted(set(range(1,args.end+1,args.stride))|{1,30,86,145,172,232,233,234,286,args.end})
    for f in all_frames:
        sc.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        def shell(o):
            vv,ff=mesh(o,dg)
            if not vv or not ff:return
            return o.name,bounds(vv),BVHTree.FromPolygons(vv,ff,all_triangles=True)
        J=[q for o in cols if (q:=shell(o))]
        H=[q for o in hair if (q:=shell(o))]
        hits=[]
        for j,jb,jt in J:
            for h,hb,ht in H:
                if not clip_overlap(jb,hb):continue
                n_checked+=1; q=jt.overlap(ht)
                if q:hits.append({'trim':j,'hair':h,'intersection_pairs':len(q)})
        if hits:results[str(f)]=hits
        if f%60==1 or hits and f in (232,233,234):
            print('SCAN_PROGRESS',f,len(hits),round(time.monotonic()-starts,2),flush=True)
    d={'sha256_blend':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'method':'evaluated triangles world-space, surface overlap (not volumes); all hair and actual trims, broad phase AABBs',
      'frame_list':all_frames,'broadphase_pair_count':n_checked,'hair_object_count':len(hair),'wardrobe_count':len(cols),'wardrobe':[o.name for o in cols],
      'frames_with_intersections':results}
    args.out.write_text(json.dumps(d,indent=2)+'\n')
    print('POSED_CLEARANCE',len(all_frames),len(results),sum(len(q) for q in results.values()),args.out,flush=True)
if __name__=='__main__':main()
