"""Round 24.8 provenance: compare the actual pre/post vertex surfaces only."""
from __future__ import annotations
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def snapshot(bpy):
    return {o.name:{'v':[tuple(o.matrix_world@v.co) for v in o.data.vertices],
                    'top':[(tuple(p.vertices),p.material_index) for p in o.data.polygons],
                    'slots':[s.material.name if s.material else None for s in o.material_slots]}
         for o in bpy.context.scene.objects if o.type=='MESH'}
def aabb(vals):
    return [[min(v[i]for v in vals),max(v[i]for v in vals)]for i in range(3)] if vals else None

def main():
    import bpy
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('--previous',type=Path,required=True)
    q.add_argument('--out',type=Path,required=True)
    a=q.parse_args(sys.argv[sys.argv.index('--')+1:])
    candidate=Path(bpy.data.filepath)
    post=snapshot(bpy)
    bpy.ops.wm.open_mainfile(filepath=str(a.previous))
    pre=snapshot(bpy)
    result={'previous_sha256':sha(a.previous),'candidate_sha256':sha(candidate),
      'mesh_names_added':sorted(post.keys()-pre.keys()),'mesh_names_removed':sorted(pre.keys()-post.keys()),
      'detail':'Blender actual mesh vertices, before rig or camera. Edge/sole/cuff shape measurements from separate evaluated QA.',
      'topology_or_slots_changed':[],'meshes_with_vertex_delta':{}}
    for n in sorted(pre.keys()&post.keys()):
        r,s=pre[n],post[n]
        if r['top']!=s['top'] or len(r['v'])!=len(s['v']) or r['slots']!=s['slots']:
            result['topology_or_slots_changed'].append(n)
        hits=[(u,v)for u,v in zip(r['v'],s['v']) if math.dist(u,v)>1e-7]
        if not hits:continue
        dv=[tuple(b-a for a,b in zip(u,v))for u,v in hits]
        si={'changed_vertex_count':len(hits),'original_extent_of_changed_vertices_xyz_m':aabb([p for p,q in hits]),
            'xyz_component_delta_minmax_m':aabb(dv), 'maximum_3d_move_mm':1000*max(math.dist(p,q)for p,q in hits)}
        if 'Mary Jane' in n:
            toe=[(u,v)for u,v in hits if u[1]>=.098 and u[1]<=.155]
            if toe:
                si['toe_physical_z_uplift_mm_minmax']=[1000*op(v[2]-u[2]for u,v in toe)for op in (min,max)]
        if 'jacket' in n or 'waist' in n or 'pleats' in n:
            post_w=[(u,v)for u,v in hits if u[1]<-.035 and .958<=u[2]<=1.064]
            if post_w:
                si['posterior_waist_lateral_to_front_dy_mm_minmax']=[1000*op(v[1]-u[1]for u,v in post_w)for op in (min,max)]
                si['posterior_waist_changed_count']=len(post_w)
        result['meshes_with_vertex_delta'][n]=si
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2)+'\n')
    print('POLISH_DIFFERENCE',result['candidate_sha256'],list(result['meshes_with_vertex_delta']),flush=True)

if __name__=='__main__':main()
