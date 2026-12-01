"""Probe signed physical stocking clearance in the exact grazing directions, not only BVH overlap.
Samples the actual covered warm/skin triangles; separates the intentionally sewn upper lip."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--out',type=Path,required=True)
p.add_argument('--frames',default='401,402,404,405')
p.add_argument('--pitch',type=float,default=4.25)
p.add_argument('--angles',default='45,90')
p.add_argument('--raw-lbs',action='store_true')
p.add_argument('--spacing-mm',type=float,default=1.15)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
names=('Body','Step 2A exposed neck, hands and legs warm hull','Step 2A second skin over-knee L','Step 2A second skin over-knee R')
scene=bpy.context.scene; obs=[scene.objects[n]for n in names]
with open(bpy.data.filepath,'rb') as fd:sig=hashlib.file_digest(fd,'sha256').hexdigest()
if a.raw_lbs:
    for o in obs:
        for m in o.modifiers:
            if m.type=='ARMATURE':m.use_deform_preserve_volume=False
def xyz(data,M):
    v=np.empty(len(data.vertices)*3,np.float32);data.vertices.foreach_get('co',v)
    W=np.asarray(M,dtype=np.float64)
    return v.reshape((-1,3))@W[:3,:3].T+W[:3,3]
rest=[];tris=[]
for o in obs:
    o.data.calc_loop_triangles()
    rest.append(xyz(o.data,o.matrix_world));tris.append(np.asarray([t.vertices[:] for t in o.data.loop_triangles]))
skirt=[.544,.576]
tiled=[]
for k in range(2):
    rr=rest[k][tris[k]]
    # Sample mesh-quality positions at a bounded true physical spacing;
    # endpoint and mesh-edge duplicates are deduped later in pose coordinates.
    z=rr.mean(axis=1); lo=.079
    zone=np.where((abs(z[:,0])>.016)&(z[:,2]>lo)&(z[:,2]<.578))[0]
    paths=[]
    for j in zone:
        U=rr[j]; d=np.linalg.norm(U-np.roll(U,1,axis=0),axis=-1)
        n=np.clip(np.ceil(d.max()/(a.spacing_mm/1000)),3,54).astype(int)
        # fixed fractional interior samples avoid exact shared-edge hit ambiguity
        Q=np.array([(i+.253,t+.197) for i in range(n) for t in range(n-i)]) / n
        A=np.column_stack((1-Q.sum(axis=1),Q)); X=A@U
        keep=(X[:,2]>lo)&(X[:,2]<skirt[1])
        A=A[keep];X=X[keep];C=(X[:,2]>=skirt[0]).astype(np.int32)
        si=(X[:,0]>=0).astype(np.int32)
        paths.append((j,A,X,C,si))
    tiled.append(paths)
views=[float(q)for q in a.angles.split(',')]
frames=[int(q)for q in a.frames.split(',')]
clear_windows={0:'fully_covered_shin_z_lt_.544m',1:'old_upper_seam_z_.544_to_.576m'}
def norm(x):return x/max(1e-15,np.linalg.norm(x))
def Msummary(v):
    if not v:return None
    q=np.asarray(v)
    return dict(count=len(q),min_mm=float(q.min()*1000),p005_mm=float(np.percentile(q,0.5)*1000),p01_mm=float(np.percentile(q,1)*1000),median_mm=float(np.median(q)*1000),
                less_than_0_025mm=int((q<.000025).sum()),less_than_0_mm=int((q<0).sum()))
def vtk(verts,T):
    return BVHTree.FromPolygons(verts.tolist(),T.tolist(),all_triangles=True,epsilon=0.)
rows={}
for f in frames:
    scene.frame_set(f); deps=bpy.context.evaluated_depsgraph_get()
    v=[xyz(e.data,e.matrix_world) for e in (o.evaluated_get(deps) for o in obs)]
    sock=[vtk(v[i],tris[i]) for i in (2,3)]
    legs=[vtk(v[i],tris[i]) for i in (0,1)]
    seam={}
    for k in range(2):
        near=[[],[]]
        for j,A,X,cl,si in tiled[k]:
            P=A@v[k][tris[k][j]]
            for point,r,si0 in zip(P,cl,si):
                loc,N,ix,d=sock[si0].find_nearest(Vector(point),.16)
                if loc is None:continue
                clearance=float((loc-Vector(point)).dot(N))
                near[r].append(clearance)
        seam[names[k]]={clear_windows[i]:Msummary(x)for i,x in enumerate(near)}
    rays={}
    for ag in views:
        an=math.radians(ag); ph=math.radians(a.pitch)
        toward=norm(np.asarray([-math.sin(an),math.cos(an),math.tan(ph)],np.float64))
        look=Vector(-toward)
        ray={}
        for k in range(2):
            D=[[],[]]; missed=[0,0]; leaked=[0,0]; g=[]; samples=[0,0]
            for j,A,X,cl,si in tiled[k]:
                tr=v[k][tris[k][j]]
                N=np.cross(tr[1]-tr[0],tr[2]-tr[0])
                if abs(float(norm(N)@toward))<.004:continue
                P=A@tr
                for pt,r,sign,pos0 in zip(P,cl,si,X):
                    org=Vector(pt+toward)
                    # Crossing the far face of a limb is not optically visible.
                    _,_,_,d0=legs[k].ray_cast(org,look,1.00007)
                    if d0 is None or abs(d0-1.)>0.00014:continue
                    samples[r]+=1
                    hits=[b.ray_cast(org,look,1.25)[-1]for b in sock]
                    ek=[z for z in hits if z is not None]
                    if not ek:
                        missed[r]+=1
                        if len(g)<22:g.append(dict(kind='sock_ray_missed',zone=clear_windows[r],side='LR'[sign],rest_xyz=pos0.tolist(),actual_pose_xyz=pt.tolist()))
                        continue
                    clear=1.-min(ek);D[r].append(clear)
                    if clear<-.000025:
                        leaked[r]+=1
                        if len(g)<22:g.append(dict(kind='skin_closer_than_sock',zone=clear_windows[r],side='LR'[sign],signed_clearance_mm=1000*clear,rest_xyz=pos0.tolist(),actual_pose_xyz=pt.tolist()))
            ray[names[k]]={clear_windows[i]:{'surface_witness_samples':samples[i],'ray_misses_sock':missed[i],
                 'front_skin_by_gt_025mm':leaked[i],'nearest_cover_view_clearance':Msummary(D[i])}for i in range(2)}
            ray[names[k]]['first_examples']=g
        rays[str(ag)]=ray
    print('F',f,'normal gap mm',[(k,x[clear_windows[0]]['min_mm'] if x[clear_windows[0]] else None)for k,x in seam.items()],
          'grazing',[(ag,z[names[0]][clear_windows[0]]['front_skin_by_gt_025mm'],z[names[0]][clear_windows[0]]['ray_misses_sock'])for ag,z in rays.items()],flush=True)
    rows[str(f)]={'nearest_signed_sock_surface_normal_clearance':seam,'parallel_camera_ray_clearance':rays}
out={'actual_blend_sha256':sig,'native_frames':frames,'actual_grazing_yaws':views,'ortho_camera_pitch_deg':a.pitch,
     'max_rest_sampling_step_mm':a.spacing_mm,'real_surface_determination':'Triangular covered interior samples. Positive nearest signed distance = outer stocking ahead of warm skin along actual stocking triangle geometric normal. Viewer clearance from exact left directions, true posed mesh. Existing seam separately labeled; not inferred by texture.',
     'forced_candidate_linear_skin':a.raw_lbs,'rows':rows}
tmp=a.out.with_suffix('.part.json');tmp.write_text(json.dumps(out,indent=2)+'\n');tmp.replace(a.out)
