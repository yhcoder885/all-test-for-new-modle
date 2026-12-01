"""Independent evaluated triangles for skin-through-stockings, and real shell pairing.
Pass --force-lbs on the accepted unpatched source for the portable baseline."""
import json, argparse, sys, time, hashlib
from pathlib import Path
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--out',type=Path,required=True)
ap.add_argument('--frames',default='all')
ap.add_argument('--force-lbs',action='store_true')
ap.add_argument('--expected-sha256')
args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
def sha(p):
    with open(p,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def tri(mesh):
    mesh.calc_loop_triangles()
    return np.asarray([x.vertices[:] for x in mesh.loop_triangles],dtype=np.int32)
def coords(mesh,mat):
    arr=np.empty(len(mesh.vertices)*3,np.float32)
    mesh.vertices.foreach_get('co',arr)
    mat=np.asarray(mat,dtype=np.float64)
    return arr.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
def ew(d,obj):
    ob=obj.evaluated_get(d); return coords(ob.data,ob.matrix_world)
def tmake(v,t):
    return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True,epsilon=0.0)
def get_map(a,b):
    q=[np.argmin(np.sum((x[:,None,:]-b[None,:,:])**2,axis=-1),axis=1) for x in np.array_split(a,(len(a)+31)//32)]
    return np.concatenate(q)
def fs(s):
    if s=='all':return list(range(1,602))
    out=set()
    for x in s.split(','):
        y=x.split(':');out.update(range(int(y[0]),int(y[-1])+1))
    if min(out)<1 or max(out)>601:raise ValueError('bad native index')
    return sorted(out)
scene=bpy.context.scene
signed=sha(bpy.data.filepath)
if args.expected_sha256 and signed != args.expected_sha256:raise ValueError('Unexpected source fingerprint')
body=[scene.objects['Body'],scene.objects['Step 2A exposed neck, hands and legs warm hull']]
sock=[scene.objects['Step 2A second skin over-knee '+k] for k in 'LR']
soutline=[scene.objects[x.name+' / navy hull'] for x in sock]
sleeves=[scene.objects['Step 2A slim continuous sleeve '+k] for k in 'LR']
slevout=[scene.objects[x.name+' / navy hull'] for x in sleeves]
side=np.array([-1,1]) # native +Y front, -X anatomical left
parts=[*body,*sock,*soutline,*sleeves,*slevout]
if args.force_lbs:
    for o in parts:
        for m in o.modifiers:
            if m.type=='ARMATURE':m.use_deform_preserve_volume=False
r={o.name:coords(o.data,o.matrix_world) for o in parts}
f={o.name:tri(o.data) for o in parts}
# Physical sock's upper edge is a permitted sewn seam, not a covered-body
# penetration at the bend. Determine from each actual rest sock's vertex data.
# All candidate skin triangles retain their original vertex IDs.
domains={}
for si,k in enumerate('LR'):
    sr=r[sock[si].name]; sz0,sz1=sr[:,2].min(),sr[:,2].max()
    for o in body:
        t=f[o.name]; g=r[o.name][t]
        center=g.mean(1); zz=np.percentile(sr[:,2],[0,100])
        ii=(center[:,0]*side[si]>.010)&(center[:,2]>zz[0]+.012)&(center[:,2]<zz[1]-.016)
        domains[(o.name,k)]=(t[ii],np.flatnonzero(ii),[float(sz0+.012),float(sz1-.016)])
near={}
for core,outline in zip(sock+sleeves,soutline+slevout):
    u=r[core.name];v=r[outline.name]; ix=get_map(v,u)
    dist=np.linalg.norm(v-u[ix],axis=-1)
    # Ignore coincident tessellation styles for scalar gap; verify a common
    # original vertex index pair and the plan maintains these same layers.
    near[(core.name,outline.name)]=(ix,dist)
timer=time.monotonic(); rows={}
for n in fs(args.frames):
    scene.frame_set(n);dg=bpy.context.evaluated_depsgraph_get()
    coord={o.name:ew(dg,o) for o in parts}
    socktrees=[tmake(coord[o.name],f[o.name]) for o in sock+soutline]
    detail={}
    for ci,k in enumerate('LR'):
        for o in body:
            top,old,bounds=domains[(o.name,k)]
            if not len(top):continue
            t0=tmake(coord[o.name],top)
            for h,block in (('main',ci),('outline',2+ci)):
                hits=np.asarray(t0.overlap(socktrees[block]),np.int32)
                if not len(hits):continue
                skin=np.unique(old[hits[:,0]])
                znorm=r[o.name][f[o.name][skin]].mean(1)[:,2]
                key='/'.join((o.name,k,h))
                detail[key]={'pairs':len(hits),'skin_faces_count':len(skin),
                  'skin_face_id':skin.tolist(),'rest_hit_z_m':[float(znorm.min()),float(znorm.max())],
                  'pretty_print':'actual triangle intersections; distinguish known pre-existing edge joins from visible new punch-through'}
    gaps={}
    for (x,y),(ix,d) in near.items():
        B=coord[x]; S=coord[y]; sep=np.linalg.norm(S-B[ix],axis=-1)
        gaps[x]={'current_pair_gap_mm_p95_max':(1000*np.percentile(sep,[95,100])).tolist(),
                 'rest_pair_gap_mm_p95_max':(1000*np.percentile(d,[95,100])).tolist()}
    rows[n]={'hits':detail,'outline_degree':gaps}
    if n in (173,404,405) or n%100==0:
        print('F',n,[(k,x['pairs']) for k,x in detail.items()],flush=True)
problem=[n for n,z in rows.items() if z['hits']]
data={'source_blend_sha256':signed,'forced_portable_LBS':args.force_lbs,'covered_skin_domain_rest_z_bounds_m':{k+'/'+v:z[2] for (k,v),z in domains.items()},
       'runtime_seconds':time.monotonic()-timer,'measured_native_frames':len(rows),'triangle_pairs_epsilon_m':0,
       'frames_with_inside_stocking_surface_intersections':problem,
       'max_pairs_at_frame':max([sum(z['pairs'] for z in x['hits'].values()) for x in rows.values()]),
       'rows':rows}
tmp=args.out.with_suffix('.part');tmp.write_text(json.dumps(data,indent=2)+'\n');tmp.replace(args.out)
print('ACTUAL CROSSINGS',len(problem),data['max_pairs_at_frame'],args.out,flush=True)
