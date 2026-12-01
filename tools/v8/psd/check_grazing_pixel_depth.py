"""Independent orthographic subpixel raycasts at true Three diagnostic material-ID pixels."""
import json,argparse,sys,struct
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=argparse.ArgumentParser(description=__doc__)
for key in ('manifest','pixels','output'):p.add_argument('--'+key,type=Path,required=True)
p.add_argument('--gltf',type=Path,required=True,help='Real diagnostic-equivalent GLB for exact material face culling.')
p.add_argument('--frame',type=int,default=402)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
source=json.loads(a.manifest.read_text())
pa=json.loads(a.pixels.read_text())
raw=a.gltf.read_bytes()
G=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
mat={v['name']:v.get('doubleSided',False)for v in G['materials']}
s=bpy.context.scene;s.frame_set(a.frame);dg=bpy.context.evaluated_depsgraph_get()
targets=['Body','Step 2A exposed neck, hands and legs warm hull']
targets += [f'Step 2A second skin over-knee {side}{post}' for post in ('',' / navy hull')for side in 'LR']
topo=[]
for name in targets:
    O=s.objects[name].evaluated_get(dg);m=O.data;m.calc_loop_triangles()
    v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v)
    M=np.asarray(O.matrix_world)
    V=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    T=np.asarray([t.vertices[:]for t in m.loop_triangles])
    sides=np.array([mat.get(m.materials[t.material_index].name) for t in m.loop_triangles])
    if None in sides:raise ValueError(('could not bind exact GLB material',name,[t.name for t in m.materials]))
    checkv=V[T]; normal=np.cross(checkv[:,1]-checkv[:,0],checkv[:,2]-checkv[:,0])
    topo.append((V,T,normal,sides.astype(bool)))
norm=lambda x:x/np.linalg.norm(x)
g=source['lighting']; T=np.asarray(g['target_glTF_m'])[[0,2,1]]*np.array([1.,-1.,1.])
U,V=960,540
sample=np.vstack([np.asarray([(x,y)for x in np.linspace(.1,.9,7)for y in np.linspace(.1,.9,7)]),np.array([[.375,.125],[.875,.375],[.125,.625],[.625,.875]])])
all_rows={}
for key in ('left45','left90'):
    C=np.asarray(g['cameras'][key]['blender_xyz'])
    N=norm(C-T);r=norm(np.cross([0.,0.,1.],N));u=np.cross(N,r)
    bvh=[]
    for VV,TT,NN,SS in topo:
        valid=SS|((NN@N)>1e-15)
        bvh.append(BVHTree.FromPolygons(VV.tolist(),TT[valid].tolist(),all_triangles=True,epsilon=0.))
    eX,eY={'left45':(960,0),'left90':(0,540)}[key]
    sc=g['height_m']/V; view=Vector((-N).tolist())
    proof=[]
    for sx,sy in pa[key]:
        sock_count=0;body_count=0;front_count=0;naked_count=0; depth=[];depth_main=[];raw_main_misses=0
        for na,nb in sample:
            x=(float(sx-eX)+na-U/2)*sc; y=(V/2-float(sy-eY)-nb)*sc
            O=Vector((C+r*x+u*y).tolist())
            z=[tree.ray_cast(O,view,40.)[-1]for tree in bvh]
            def minok(z):
                zz=[h for h in z if h is not None]
                return min(zz)if zz else None
            actual=z[0];cover=minok(z[2:]); core=minok(z[2:4])
            if actual is None:
                sock_count+=cover is not None;continue
            body_count+=1
            if core is None:raw_main_misses+=1
            else:depth_main.append((actual-core)*1000.)
            if cover is None:naked_count+=1;continue
            sock_count+=1
            d=(actual-cover)*1000.
            depth.append(d)
            front_count += (d<-0.025)
        proof.append({'xy':[sx,sy],'sample_count':len(sample),'genuine_body_ray_hits':body_count,'genuine_stocking_ray_hits':sock_count,
                      'body_first_without_sock_hit':naked_count,'body_front_with_sock_hit':front_count,
                      'main_stocking_missed_on_body':raw_main_misses,'main_stocking_min_clearance_mm':min(depth_main) if depth_main else None,
                      'closest_view_clearance_mm':min(depth) if depth else None})
    d=[v['closest_view_clearance_mm']for v in proof if v['closest_view_clearance_mm'] is not None]
    all_rows[key]={'png_green_pixel_count':len(proof),
        'witness_pixels_with_actual_body_ray':sum(q['genuine_body_ray_hits']>0 for q in proof),
        'witness_pixels_with_any_actual_sock_ray':sum(q['genuine_stocking_ray_hits']>0 for q in proof),
        'witness_pixels_with_body_front':sum(q['body_front_with_sock_hit']>0 for q in proof),
        'witness_pixels_with_no_sock_over_body_on_at_least_one_subsample':sum(q['body_first_without_sock_hit']>0 for q in proof),
        'main_stocking_witness_pixels_missing_at_least_one_body_ray':sum(q['main_stocking_missed_on_body']>0 for q in proof),
        'main_stocking_witness_pixels_min_view_clearance_mm':min((q['main_stocking_min_clearance_mm'] for q in proof if q['main_stocking_min_clearance_mm'] is not None),default=None),
        'nearest_z_clearance_mm_p0_p01_p50':np.percentile(d,[0,1,50]).tolist()if d else None,'pixels':proof}
    print(key,{n:q for n,q in all_rows[key].items() if n!='pixels'},flush=True)
a.output.write_text(json.dumps({'actual_Blender_source':Path(bpy.data.filepath).name,'f1':a.frame,'actual_diagnostic_asset':source['asset']['sha256'],'geometry':all_rows,
   'note':'Counts independently tested actual World BVH per true view pixel, 53 subpixel probes at same orthographic rays; exact embedded GLB doubleSided and true posed normals govern face culling. Stocking main is opaque; lower Body alpha not modeled (conservative toward possible skin exposure).'},indent=2)+'\n')
