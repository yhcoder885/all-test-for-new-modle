"""Build Gate1 solely from the commit-pinned original V6 Gate2 .blend; never save over it."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import bpy
import numpy as np
from collections import defaultdict

sys.path.insert(0,str(Path(__file__).resolve().parent))
from paint_face import bake
from close_lids import repair,CLOSE_KEYS
from iris_geometry import expand as expand_iris,snapshots,prove,iris_roles

BASE_SHA='6f78602ba1d463be2546ead9571f1172c0fbec68601a1812abc9d6b83e599182'

def digest(locked_only=False, iris_ids=None):
    s=sha256()
    def feed(v):s.update(str(v).encode()+b'\0')
    def coords(collection,prop,omit=None):
        a=np.empty(len(collection)*3,np.float32);collection.foreach_get(prop,a)
        if omit:a=np.delete(a.reshape(-1,3),sorted(omit),axis=0)
        s.update(a.tobytes())
    for o in sorted(bpy.data.objects,key=lambda o:o.name):
        feed((o.name,o.type,[tuple(x) for x in o.matrix_basis]))
        if o.type=='MESH':
            m=o.data
            if not (locked_only and o.name=='V5 warm lower face silhouette'):coords(m.vertices,'co',iris_ids if locked_only and o.name=='Face' else None)
            for p in m.polygons:feed((tuple(p.vertices),p.material_index))
            for mat in m.materials:feed(mat.name)
            if m.shape_keys:
                for k in m.shape_keys.key_blocks:
                    feed(k.name)
                    if not (locked_only and o.name=='Face' and k.name in CLOSE_KEYS):coords(k.data,'co',iris_ids if locked_only and o.name=='Face' else None)
        if o.type=='ARMATURE':
            for b in o.data.bones:feed((b.name,b.parent.name if b.parent else None,[tuple(row) for row in b.matrix_local]))
    # Signed source actions are archived unmodified, not edited by pose fixtures.
    for a in sorted(bpy.data.actions,key=lambda a:a.name):
        feed(a.name)
        for f in a.fcurves:
            feed((f.data_path,f.array_index,f.extrapolation))
            for q in f.keyframe_points:feed((*q.co,*q.handle_left,*q.handle_right,q.interpolation))
    return s.hexdigest()

def cli():
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--scratch',type=Path,required=True)
    p.add_argument('--report',type=Path)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    src=Path(bpy.data.filepath).resolve()
    out=a.output.resolve()
    if out==src or out.suffix!='.blend' or src.name!='suzu_v6_gate2.blend':
        p.error('Use a separate output .blend and the exact signed suzu_v6_gate2.blend input.')
    h=sha256(src.read_bytes()).hexdigest()
    if h!=BASE_SHA:raise ValueError(f'Gate2 source SHA {h} != pinned {BASE_SHA}')
    face=bpy.data.objects['Face'];verts=len(face.data.vertices);keys=list(face.data.shape_keys.key_blocks)
    if verts!=4167 or len(keys)!=58:raise ValueError((verts,len(keys)))
    iris_allowed=set(iris_roles(face.data))
    before=digest(locked_only=True,iris_ids=iris_allowed)
    face_before=snapshots(face)
    full_before=digest()
    art=bake(face,a.scratch)
    growth,grow_ids=expand_iris(face)
    assert grow_ids==iris_allowed
    fixes=repair(face,bpy.data.objects['V5 warm lower face silhouette'])
    close_allowed={row['native_key']:{j['vertex'] for j in row['vertex_changes']} for row in fixes['existing_native_keys_only']}
    checks=prove(face,face_before,grow_ids,close_allowed)
    after=digest(locked_only=True,iris_ids=iris_allowed)
    full_after=digest()
    if before!=after:raise ValueError('A nonmaterial domain has changed')
    out.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    temp=out.with_name(out.stem+'.pending.blend')
    if bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True)!={'FINISHED'}:raise RuntimeError('Save failed')
    os.replace(temp,out)
    j={'signed_gate2_sha256':h,'output_blend_sha256':sha256(out.read_bytes()).hexdigest(),
       'output_blend_bytes':out.stat().st_size,'base_face_vertices':verts,'native_shape_key_names':[k.name for k in keys],
       'all_geometry_material_binding_armature_native_action_digest_before':before,
       'all_geometry_material_binding_armature_native_action_digest_after':after,
       'allowed_local_native_lid_and_front_outline_repair':fixes,'iris_geometry':growth,'native_geometry_scope_arrays':checks,'whole_domain_after':full_after,'whole_domain_before':full_before,
       'unaffected_geometry_exact':True,'round':'29 and 29.5 Gate 1 production candidate','blender':bpy.app.version_string,**art}
    if a.report:a.report.write_text(json.dumps(j,indent=2)+'\n')
    print('V7 on disk',out,j['output_blend_sha256'],out.stat().st_size,flush=True)

if __name__=='__main__':cli()
