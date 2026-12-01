"""R33.9: real inset of only covered Body vertices to guarantee stocking depth headroom.
No object hiding, material/alpha workaround, outward silhouette edit, or action edit."""
from pathlib import Path
import argparse,hashlib,json,sys
import bpy
import numpy as np

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--input-sha256',required=True)
p.add_argument('--out',type=Path,required=True)
p.add_argument('--proof',type=Path,required=True)
p.add_argument('--depth-mm',type=float,default=3.2)
p.add_argument('--upper-z-m',type=float,default=.552)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
def sha(f):
    with open(f,'rb') as i:return hashlib.file_digest(i,'sha256').hexdigest()
def read(c):
    o=np.empty(len(c)*3,np.float32);c.foreach_get('co',o);return o.reshape(-1,3)
def hasharr(q):
    return hashlib.sha256(np.ascontiguousarray(q).tobytes()).hexdigest()
def smooth(x):
    t=np.clip(x,0.,1.);return t*t*(3.-2.*t)
def ensure(ok,k):
    if not ok:raise ValueError(k)
f=Path(bpy.data.filepath);start=sha(f);sc=bpy.context.scene
body=sc.objects['Body']; rig=sc.objects['Armature'];socks=[sc.objects['Step 2A second skin over-knee '+q] for q in 'LR']
ensure(start==a.input_sha256 and not a.out.exists() and not a.proof.exists(),'wrong source or existing output')
ensure(len(body.data.vertices)==4007 and len(body.data.shape_keys.key_blocks)==9 and len(rig.data.bones)==186,'not signed V8 C PSD body')
ensure(.0<a.depth_mm<=6.0 and .53<=a.upper_z_m<=.555,'covered mesh safety scope')
olds={k.name:read(k.data)for k in body.data.shape_keys.key_blocks}
raw=read(body.data.vertices)
ensure(np.array_equal(raw,olds['Basis']),'expected actual identical base data')
M=np.asarray(body.matrix_world,dtype=np.float64)
X=raw.astype(np.float64)@M[:3,:3].T+M[:3,3]
covered_skin_vertices=set()
for face in body.data.polygons:
    mat=body.data.materials[face.material_index]
    if 'SKIN' in mat.name:
        covered_skin_vertices.update(face.vertices)
mask=np.zeros(len(X),bool);mask[list(covered_skin_vertices)]=True
W=np.zeros_like(X)
side_info={}
for o,side,sgn in zip(socks,'LR',(-1.,1.)):
    T=np.asarray(o.matrix_world,dtype=np.float64)
    V=(read(o.data.vertices).astype(np.float64)@T[:3,:3].T+T[:3,3]).reshape(35,64,3)
    ensure(float(np.ptp(V[:,:,2],axis=1).max())<1e-5 and (np.diff(V[:,0,2])>.015).all(),
      'wrong actual stocking native rings')
    rings=V.mean(1)
    h=X[:,2]
    dx=X[:,0]-np.interp(h,rings[:,2],rings[:,0])
    dy=X[:,1]-np.interp(h,rings[:,2],rings[:,1])
    r=np.sqrt(dx*dx+dy*dy)
    select=mask&(sgn*X[:,0]>.012)&(h>.096)&(h<a.upper_z_m)&(r>.007)&(r<.11)
    t=smooth((h-.096)/.050)*smooth((a.upper_z_m-h)/.038)
    R=np.stack([dx,dy,np.zeros_like(dx)],axis=-1)/np.maximum(r,1e-15)[:,None]
    W[select]=-(a.depth_mm/1000.)*t[select,None]*R[select]
    side_info[side]={'changed_vertices':int(select.sum()),'axial_z_bounds_m':h[select].take([int(np.argmin(h[select])),int(np.argmax(h[select]))]).tolist()}
where=np.linalg.norm(W,axis=1)>1e-9
ensure(5<where.sum()<1000,'covered vertices missing/out of remit')
local=W@np.linalg.inv(M[:3,:3]).T
for k in body.data.shape_keys.key_blocks:
    final=olds[k.name].copy()
    final[where]+=local[where].astype(np.float32)
    k.data.foreach_set('co',final.ravel())
    ensure(np.array_equal(read(k.data)[~where],olds[k.name][~where]),'rest or shape outside skin cover changed '+k.name)
patched=raw.copy();patched[where]+=local[where].astype(np.float32)
body.data.vertices.foreach_set('co',patched.ravel())
body.data.update();body.update_tag()
new={k.name:read(k.data)for k in body.data.shape_keys.key_blocks}
ensure(np.array_equal(read(body.data.vertices),new['Basis']),'native raw+basis mismatch')
corr={k:float(np.abs((v-new['Basis'])-(olds[k]-olds['Basis'])).max())for k,v in new.items()}
ensure(max(corr.values())<1.3e-7,'existing morph displacement changed by deeper invariant')
# Deterministic proof explicitly confirms the untouched shape bytes.
after=read(body.data.vertices)
ensure(np.array_equal(raw[~where],after[~where]),'old external body changed')
a.out.parent.mkdir(parents=True,exist_ok=True)
tmp=a.out.with_name(a.out.stem+'.part.blend')
ensure(bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,copy=True,relative_remap=False)=={'FINISHED'},'native save failed')
tmp.replace(a.out)
j={'review':'R33.9 geometry-only anti-pinhole', 'source_blend_sha256':start, 'output_blend_sha256':sha(a.out),
   'touched_objects':['Body'],'only_covered_vertex_indices':np.flatnonzero(where).tolist(),
   'strict_untouched_z_rest_m':{'at_and_below':.096,'at_and_above':a.upper_z_m},
   'physical_inset_donor':'positive offset inward from real body to original stocking rest cross-sectional center, with C1 cuff/exposed thigh tapers; outline and material unaltered',
   'material_alpha_and_visibility_untouched':True,'all_action_shaders_shoes_outer_clothes_and_hull_untouched':True,
   'vertices_per_side':side_info, 'rest_skin_vertex_max_inset_mm':float(1000*np.linalg.norm(W,axis=-1).max()),
   'existing_shape_rest_vector_max_rounding_error_m':corr, 'unchanged_vertices_sha256':hasharr(raw[~where]),
   'gate_requires_actual_grazing_playback_signal':'re-render F401/402/404/405 at left45 and left90; ray clearance and no new Body crossings across 601'}
t=a.proof.with_suffix('.part.json');t.write_text(json.dumps(j,indent=2)+'\n');t.replace(a.proof)
print('R33.9 hidden Body only native',j['output_blend_sha256'],j['vertices_per_side'],j['rest_skin_vertex_max_inset_mm'],flush=True)
