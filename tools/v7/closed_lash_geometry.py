#!/usr/bin/env python3
"""R30.5: reshape only native closed-state lash sheets on exact Gate1; keep skin seals."""
from __future__ import annotations
import argparse, collections, hashlib, json, math, os, sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

I='fd95fe07bfcb87792e102bd9543dcf82b85e8902dbf185a75306ec8ad5211385'
KEYS={'Fcl_EYE_Close':(-1,1),'Fcl_EYE_Close_L':(-1,),'Fcl_EYE_Close_R':(1,)}

def sha(file):
    with file.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()

def raw(k):
    a=np.empty((len(k.data),3),np.float32);k.data.foreach_get('co',a.ravel())
    return a

def morph_hash(a):return hashlib.sha256(np.ascontiguousarray(a.astype('<f4')).tobytes()).hexdigest()

def smoothstep(t):
    t=float(np.clip(t,0.,1.));return t*t*(3.-2.*t)

def skin_lash(face,guide,thickness,arc,tilt):
    m=face.data;keys=m.shape_keys.key_blocks;m.calc_loop_triangles()
    base=raw(keys['Basis']);old={k.name:raw(k)for k in keys}
    slots=collections.defaultdict(set)
    for f in m.polygons:
        for i in f.vertices:slots[i].add(f.material_index)
    polys=[tuple(t.vertices)for t in m.loop_triangles if m.polygons[t.polygon_index].material_index==3]
    used={}
    for name,sides in KEYS.items():
        k=keys[name];input=old[name];new=input.copy();geom=BVHTree.FromPolygons([Vector(p)for p in input],polys,all_triangles=True)
        stats=[]
        for i,r in slots.items():
            if r not in ({6},{7}):continue
            side= -1 if base[i,0]<0 else 1
            if side not in sides:continue
            x,y,z=map(float,input[i]);xx=abs(x);rr=guide['right'if side<0 else 'left']
            xx0=np.asarray(rr['columns_x_m']);za=np.asarray(rr['native_median_z_m'])
            # Independent raw old-capture line estimates have small
            # raster quantization. A short rolling average removes it
            # before relaying the original decal UV to the new curve.
            za=np.pad(za,(7,7),mode='edge')
            za=np.convolve(za,np.ones(15)/15,mode='valid')
            mid=float(np.interp(xx,xx0,za))
            d=xx-.0505
            t=float(np.clip((xx-.0294)/(.07265-.0294),0.,1.));u=2.*t-1.
            sag=1.42765+arc*u*u+tilt*u
            factor=thickness*(.60+.40*(1-u*u))
            # Retain a softly tapering curve. The transparent branch
            # farther above the old line is very light; compress it as
            # well so no second rigid crease hangs over the new eye.
            local=z-mid
            if local>.0045:
                local=.0045+(local-.0045)*1.36
            if min(r)==6:
                # Physically seat the three heavy tip strands underneath
                # the restored upper line; no alpha or visibility toggles.
                factor*=.76
            nx=side*(.0505+.955*d)
            nz=sag+factor*local
            if r=={6}:nz=sag+max(-.0017,min(.00155,nz-sag))
            touch,normal,_,_=geom.ray_cast(Vector((nx,1.,nz)),Vector((0.,-1.,0.)),2.)
            if touch is None:
                raise RuntimeError(f'No real skin support for closed cosmetic sheet: {name} vertex {i} {(nx,nz)}')
            # Slight separation over true closed skin, avoid hidden-role
            # branch drawing issue in GLB or Cycles. Accent tips are below
            # the occupied skin plane, with no connection to the eye globs.
            off=.00063 if r=={7}else -.00070
            ny=touch.y+off
            new[i]=(nx,ny,nz)
            stats.append({'id':i,'slot':next(iter(r)),'side':side,'source':input[i].tolist(),'target':new[i].tolist()})
        k.data.foreach_set('co',new.ravel())
        used[name]={'changed':len(stats),'min_sides':sides,'vertex_moves':stats,'before_sha256':morph_hash(input),'after_sha256':morph_hash(new)}
    for k in keys:
        a0=old[k.name];a1=raw(k)
        if k.name not in KEYS:assert np.array_equal(a0,a1),k.name
        elif np.any(np.any(a0!=a1,axis=1)):
            diff=np.flatnonzero(np.any(a0!=a1,axis=1))
            assert all(slots[int(i)] in ({6},{7})for i in diff)
    m.update()
    return old,used

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--guide',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--thickness',type=float,default=.32)
    p.add_argument('--arc',type=float,default=.00255);p.add_argument('--tilt',type=float,default=.00043)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    src=Path(bpy.data.filepath);h=sha(src);assert h==I
    a.out.mkdir(parents=True,exist_ok=True)
    f=a.out/'suzu_v7_gate1.blend';assert f.resolve()!=src.resolve()
    face=bpy.data.objects['Face']
    assert len(face.data.vertices)==4167 and len(face.data.shape_keys.key_blocks)==58
    old,d=skin_lash(face,json.loads(a.guide.read_text()),a.thickness,a.arc,a.tilt)
    p0=a.out/'native_close_r305_coords_only.npz'
    np.savez_compressed(p0,**{k:raw(face.data.shape_keys.key_blocks[k])for k in KEYS},
           **{(k+'__I'):old[k]for k in KEYS},basisI=old['Basis'])
    tmp=f.with_suffix('.pending.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp.resolve()),compress=True)
    os.replace(tmp,f)
    out={'source_gate1_I_sha256':h,'out_blend_sha256':sha(f),'three_native_close_target_patch_sha256':sha(p0),
       'only_native_key_names':list(KEYS),'no_face_uv_material_skins_actions_or_globe_writes':True,
       'existing_original_physical_sealed_skin_unchanged':True,
       'recipe':{'centerline_world_z':1.42765,'thickness':a.thickness,'u_squared_curvature':a.arc,'linear_tilt_lift':a.tilt},
       'evidence':d}
    (a.out/'close_lash_patch.json').write_text(json.dumps(out,indent=2)+'\n')
    assert sha(src)==h
    print('R305 PATCH',out['out_blend_sha256'],out['three_native_close_target_patch_sha256'], {k:v['changed']for k,v in d.items()},flush=True)
if __name__=='__main__':main()
