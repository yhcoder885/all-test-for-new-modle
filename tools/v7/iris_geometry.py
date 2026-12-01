"""Gate2's actual iris caps only: soft 5.5% x/z expansion about each original UV centre."""
from collections import defaultdict
import numpy as np

GROW=1.055
CENTRES={'R': (.25029,.48791),'L':(.74971,.48791)}
# Glint layout changes optically from the iris cap centre: tiny convergence,
# not an eye-node pose rotation.
PAINTED_PUPIL={'R':(.25029+.04*.1136,.48791-.013*.255),'L':(.74971-.04*.1136,.48791-.013*.255)}

def xyz(v):return np.array([tuple(p.co)for p in v],dtype=np.float64)

def iris_roles(mesh):
    match=defaultdict(set)
    for f in mesh.polygons:
        for i in f.vertices:match[i].add(f.material_index)
    only=sorted(i for i,r in match.items()if r=={1})
    shared=sorted(i for i,r in match.items()if 1 in r and r!={1})
    if len(only)!=212 or shared:raise ValueError((len(only),shared))
    return only

def point(mesh,basis,side,uv):
    q=np.array(uv,np.float64)
    uv_source=mesh.uv_layers.active.data;mesh.calc_loop_triangles()
    options=[]
    for v in mesh.loop_triangles:
        if mesh.polygons[v.polygon_index].material_index!=1:continue
        xyz=basis[list(v.vertices)]
        if xyz[:,0].mean()*side<=0:continue
        uv=np.array([tuple(uv_source[l].uv)for l in v.loops])
        a,b,c=uv
        if abs(np.linalg.det(np.c_[b-a,c-a]))<1e-12:continue
        weights=np.linalg.solve(np.c_[b-a,c-a],q-a)
        br=np.array([1-weights.sum(),*weights])
        if br.min()>-1e-6:options.append(br@xyz)
    if not options:raise ValueError(('Missing native iris UV',side,q))
    return max(options,key=lambda x: x[1])

def expand(face):
    m=face.data;blocks=m.shape_keys.key_blocks
    iris=iris_roles(m);basis=xyz(blocks['Basis'].data)
    offsets={}
    result={}
    for name,side in [('R',1),('L',-1)]:
        picked=[p for p in iris if basis[p,0]*side>0]
        if len(picked)!=106:raise ValueError((name,len(picked)))
        pivot=point(m,basis,side,CENTRES[name])
        target=basis[picked]
        weights=(target-pivot)*(GROW-1.)
        weights[:,1]=0.
        offsets.update({i:v for i,v in zip(picked,weights)})
        result[name]={'anatomical_side':name,'actual_original_uv_center':CENTRES[name],
            'rest_mesh_xyz_center_m':pivot.tolist(),'actual_painted_pupil_UV':PAINTED_PUPIL[name], 'vertex_indices':picked,
            'before_raw_XZ_cap_diameter_mm':(np.ptp(target[:,[0,2]],axis=0)*1000.).tolist()}
    for key in blocks:
        for i,value in offsets.items():
            p=key.data[i].co
            p.x+=float(value[0]);p.z+=float(value[2])
    # Rest mesh Basis and the basis key must agree when loaded by other editors.
    for i in offsets:
        m.vertices[i].co=blocks['Basis'].data[i].co
    m.update()
    post=xyz(blocks['Basis'].data)
    for name,side in [('R',1),('L',-1)]:
        ids=result[name]['vertex_indices']
        actual=np.ptp(post[ids][:,[0,2]],axis=0)*1000.
        result[name]['after_raw_XZ_cap_diameter_mm']=actual.tolist()
        factor=actual/np.array(result[name]['before_raw_XZ_cap_diameter_mm'])
        if max(abs(factor-GROW))>1e-5:raise ValueError((name,factor))
        result[name]['expansion_ratio']=factor.tolist()
    return {'requested_radial_scale_in_XZ':GROW,'rings_only_no_canthus_lid_or_brow_vertices':True,
        'both_iris':result,'shared_uv_roles_moved':False,'iris_vertex_count':len(iris)},set(iris)

def snapshots(face):
    return {'raw':xyz(face.data.vertices),'keys':{k.name:xyz(k.data)for k in face.data.shape_keys.key_blocks}}

def prove(face,before,iris,close):
    a=snapshots(face)
    arr=[]
    def check(label,p,q,allowed):
        changed=set(np.flatnonzero(np.max(np.abs(q-p),axis=1)>0).tolist())
        diff=changed-allowed
        if diff:raise ValueError((label,'Protected coordinates changed',sorted(diff)))
        return {'array':label,'positions':len(p),'changed':len(changed),'outside_allowed_changed':len(diff),
          'largest_change_mm':float(np.max(np.linalg.norm(q-p,axis=1))*1000.)}
    arr.append(check('rest mesh',before['raw'],a['raw'],iris))
    for key in before['keys']:
        arr.append(check(key,before['keys'][key],a['keys'][key],iris|close.get(key,set())))
    return arr
