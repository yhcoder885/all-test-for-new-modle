"""Compare a submitted Face and every original morph with a locked pre-Gate3 asset."""
from __future__ import annotations
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from gate3_eye_visibility import aperture_loops,material_role,PROTECTED_EYE_MATERIALS
from render_gate3_face import sha

GATE2_SHA='6f78602ba1d463be2546ead9571f1172c0fbec68601a1812abc9d6b83e599182'

def read_face(bpy):
    import numpy as np
    scene=bpy.context.scene;scene.frame_set(1);bpy.context.view_layer.update()
    f=bpy.data.objects['Face'];m=f.data
    world=[tuple(f.matrix_world@v.co)for v in m.vertices]
    regions=[material_role(s.material.name)if s.material else None for s in f.material_slots]
    slots=defaultdict(set); adjacent=defaultdict(set)
    uv=m.uv_layers.active
    for p in m.polygons:
        for v in p.vertices:slots[regions[p.material_index]].add(v)
        if regions[p.material_index]=='skin':
            for a,b in p.edge_keys:
                adjacent[a].add(b);adjacent[b].add(a)
    keys=f.data.shape_keys
    def coords(channel):
        a=np.empty((len(m.vertices)*3,),np.float32);channel.foreach_get('co',a);return a.reshape((-1,3))
    raw=coords(m.vertices)
    sk={k.name:coords(k.data)for k in keys.key_blocks}
    bounds={k.name:[k.relative_key.name,float(k.slider_min),float(k.slider_max)]for k in keys.key_blocks}
    shape_topology=[(tuple(t.vertices),int(t.material_index))for t in m.polygons]
    return dict(world=world, material_regions=dict(slots),adjacent=dict(adjacent),skin_loops=aperture_loops(m,regions,world),
      transform=[list(v)for v in f.matrix_world],raw=raw,keys=sk,native_links=bounds,topology=shape_topology,
      original_uv_corner_xy=None if uv is None else [tuple(p.uv)for p in uv.data])

def locked_regions(b):
    eye_materials=set().union(*(b['material_regions'][k]for k in PROTECTED_EYE_MATERIALS))
    src={i for box,nodes in b['skin_loops']for i in nodes}
    reach=set(src)
    for _ in range(2):reach.update({m for i in tuple(reach)for m in b['adjacent'].get(i,())})
    allow_skin={i for i in reach if .0138<=abs(b['world'][i][0])<=.082 and b['world'][i][1]>=.029 and
                    1.415<=b['world'][i][2]<=1.486}
    allowed=eye_materials|allow_skin
    protection=set(range(len(b['world'])))-allowed
    assert not (allowed & b['material_regions']['FaceMouth'])
    landmark_roles={'original_mouth_mesh': b['material_regions']['FaceMouth']}
    skin=b['material_regions']['skin']
    landmark_roles['nose_nasal_bridge']={i for i in skin if abs(b['world'][i][0])<=.0138 and b['world'][i][1]>=.037 and
                                            1.390<b['world'][i][2]<1.486}
    landmark_roles['chin']={i for i in skin if b['world'][i][2]<1.379 and b['world'][i][1]>=.021}
    landmark_roles['cheek_and_jaw']={i for i in skin if abs(b['world'][i][0])>=.027 and b['world'][i][2]<1.415 and b['world'][i][1]>=0}
    assert all(ids<=protection for ids in landmark_roles.values())
    return allowed,protection,allow_skin,landmark_roles

def max_mm(a,selection):
    import numpy as np
    x=a[sorted(selection)]
    return float(np.linalg.norm(x,axis=1).max()*1000)if len(x)else 0.

def main():
    import bpy
    import numpy as np
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--locked-baseline',type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    ph=Path(bpy.data.filepath);h=sha(ph);bh=sha(a.locked_baseline)
    if bh!=GATE2_SHA:raise ValueError('Use the exact approved Gate2 asset as original-derived face baseline.')
    c=read_face(bpy)
    bpy.ops.wm.open_mainfile(filepath=str(a.locked_baseline))
    b=read_face(bpy)
    assert len(b['raw'])==4167 and len(b['keys'])==58
    assert b['topology']==c['topology'] and b['native_links']==c['native_links'] and b['transform']==c['transform']
    assert list(b['keys'])==list(c['keys'])
    allowed,locked,eyes,landmark=locked_regions(b)
    def shape_metrics(s,t):
        q=t.astype(np.float64)-s.astype(np.float64)
        active={i for i,u in enumerate(q)if any(float(x)!=0. for x in u)}
        return {'changed_vertices':len(active), 'max_whole_face_delta_mm':max_mm(q,set(range(len(q)))),
                'changed_non_eye_indices':sorted(active&locked),'max_non_eye_delta_mm':max_mm(q,locked),
                'protected_anatomical_regions_max_delta_mm':{k:max_mm(q,r)for k,r in landmark.items()}}
    out={'candidate_blend_sha256':h,'locked_original_derived_gate2_blend_sha256':bh,
      'unchanged_native_shape_key_schema_and_material_polygon_topology':True,
      'unchanged_bind_and_world_object_transform':True,'vertex_count':len(b['raw']),'shape_key_count':len(b['keys']),
      'definition':'Native body metres; approved eye-material indices or skin no more than two topological rings from either frozen 24-point eye socket, with independent spatial limits. Exact complement is protected, including jaw, cheeks, chin, nose and mouth.',
      'allowed_source_indices':sorted(allowed),'allowed_skin_eyelid_only_indices':sorted(eyes),
      'protected_vertex_count':len(locked),'protected_anatomical_region_counts':{k:len(r)for k,r in landmark.items()},
      'base_mesh':shape_metrics(b['raw'],c['raw']),
      'all_native_keys':{k:shape_metrics(b['keys'][k],c['keys'][k])for k in b['keys']}}
    out['protected_max_all_keys_and_basis_mm']=max(out['base_mesh']['max_non_eye_delta_mm'],*(q['max_non_eye_delta_mm']for q in out['all_native_keys'].values()))
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(out,indent=2)+'\n')
    print('GATE3_SCOPE',h,'immovable',len(locked),'candidate basis changed',out['base_mesh']['changed_vertices'],
          'protected_delta_mm',out['protected_max_all_keys_and_basis_mm'],flush=True)

if __name__=='__main__':main()
