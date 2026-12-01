#!/usr/bin/env python3
"""Read embedded GLB skin weights and sparse PSD offsets independently of Blender exporter.
Then reconstruct true glTF skinning in world space on real native witness poses."""
import argparse,hashlib,json,struct
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation,Slerp

NAMES=[f'Corrective_{k}_{s}'for k in ('Knee','Ankle','Elbow')for s in 'LR']
sizes={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
types={5120:'<i1',5121:'<u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}

def glb(p):
    raw=p.read_bytes()
    id,ver,n=struct.unpack_from('<4sII',raw)
    if (id,ver,n)!=(b'glTF',2,len(raw)):raise ValueError('GLB header/length')
    j,typ=struct.unpack_from('<I4s',raw,12)
    if typ!=b'JSON':raise ValueError('JSON missing')
    g=json.loads(raw[20:20+j]);k,typ=struct.unpack_from('<I4s',raw,20+j)
    x=memoryview(raw)[28+j:]
    if typ!=b'BIN\0'or len(x)!=k:raise ValueError('embedded BIN length changed')
    return g,x,hashlib.sha256(raw).hexdigest()

def sampler(t,v,q,I,rot=False):
    if I not in ('LINEAR','STEP'):raise ValueError(f'unsupported PSD bone interpolation {I}')
    if t[0]>q+1e-6 or t[-1]<q-1e-6:raise ValueError('animation did not include requested exact phase')
    k=int(np.argmin(np.abs(t-q)))
    if abs(t[k]-q)<1.5e-6:return v[k]
    i=np.searchsorted(t,q)-1
    if I=='STEP':return v[i]
    if rot:return Slerp(t[i:i+2],Rotation.from_quat(v[i:i+2]))([q]).as_quat()[0]
    w=(q-t[i])/(t[i+1]-t[i]);return v[i]*(1.-w)+v[i+1]*w

def distance(a,b):
    da=cKDTree(a).query(b,k=1)[0]; db=cKDTree(b).query(a,k=1)[0]
    return float(max(da.max(),db.max())),float(max(np.percentile(da,99),np.percentile(db,99)))

def verify(o):
    g,blob,h=glb(o.input)
    w=np.load(o.deltas,allow_pickle=False); native=np.load(o.native,allow_pickle=False)
    lanes=w['weights']; shape_labels=w['labels'].tolist()
    if shape_labels!=NAMES or lanes.shape!=(601,6):raise ValueError('wrong independently baked angle lane reference')
    root_curves=g['animations']
    if len(root_curves)!=1 or root_curves[0]['name']!='Suzu V8 | Dance_20s':raise ValueError('not the active V8 final single clip')
    anim=root_curves[0]
    cache={}
    def from_view(ix,dy,k,m,at=0,tight=False):
        v=g['bufferViews'][ix]; dt=np.dtype(dy)
        offset=v.get('byteOffset',0)+at
        assert v.get('buffer',0)==0 and offset>=0
        stride=k*dt.itemsize if tight else v.get('byteStride',k*dt.itemsize)
        return np.ndarray((m,k),dtype=dt,buffer=blob,offset=offset,strides=(stride,dt.itemsize))
    def acc(i):
        if i in cache:return cache[i]
        a=g['accessors'][i]
        k=sizes[a['type']]; m=a['count']; dy=types[a['componentType']]
        val=from_view(a['bufferView'],dy,k,m,a.get('byteOffset',0)) if 'bufferView' in a else np.zeros((m,k),dtype=dy)
        if 'sparse' in a:
            sp=a['sparse']; d=sp['indices']; e=sp['values']; n=sp['count']
            ids=from_view(d['bufferView'],types[d['componentType']],1,n,d.get('byteOffset',0),True)[:,0]
            if int(ids[-1])>=m or (np.diff(ids.astype('int64'))<=0).any():raise ValueError('invalid sparse glTF target')
            val=val.copy();val[ids]=from_view(e['bufferView'],dy,k,n,e.get('byteOffset',0),True)
        if a.get('normalized'):
            bits=np.iinfo(np.dtype(dy));val=np.maximum(-1.,val.astype(np.float64)/bits.max)
        cache[i]=val
        return val
    ns=g['nodes']; parent={c:i for i,n in enumerate(ns)for c in n.get('children',[])}
    map_name={n.get('name',''):i for i,n in enumerate(ns)}
    look={}
    for row in anim['channels']:
        tg=row['target'];q=anim['samplers'][row['sampler']]
        f=acc(q['input']).reshape(-1).astype(np.float64)
        v=acc(q['output']).astype(np.float64)
        if f[0]!=0 or f[-1]!=20 or (np.diff(f)<=0).any() or abs(f*30-np.rint(f*30)).max()>3e-5:
            raise ValueError(('noncanonical exact 30Hz GLB playback ',ns[tg['node']].get('name'),tg['path']))
        z=(tg['node'],tg['path'])
        if z in look:raise ValueError('unexpected duplicate channel')
        look[z]=(f,v.reshape(len(f),-1),q.get('interpolation','LINEAR'))
    if len(g['skins'])!=1 or len(g['skins'][0]['joints'])!=186:raise ValueError('wrong rig')
    skin=g['skins'][0]; ibm=acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(np.float64)
    joint=skin['joints']
    poses=native['frames'].tolist(); ms=native['names'].tolist()
    if ms[0]!='Body':raise ValueError('body native evidence absent')
    role={}
    for name in ms:
        i=map_name[name]; n=ns[i]; m=g['meshes'][n['mesh']]
        keys=m['extras']['targetNames']; f,v,I=look[i,'weights']
        if I!='LINEAR':raise ValueError('PSD native weights should be on the exact LINEAR key lattice')
        # Float32 glTF second values (e.g. 19.866666794s) are roundings of
        # exact 30Hz ticks. Compare stored samples at their canonical indices
        # without adding a fictitious interpolation error on the time grid.
        q=np.rint(30*f).astype(np.int64)
        if not np.array_equal(q,np.arange(601)):raise ValueError(('missing dense PSD key ticks',name))
        wt=v
        max_e={}; off={}
        for ix,key in enumerate(keys):
            if key not in NAMES:continue
            loc=NAMES.index(key)
            max_e[key]=float(np.abs(wt[:,ix]-lanes[:,loc]).max())
            off[key]=max(float(np.linalg.norm(acc(p['targets'][ix]['POSITION']).astype(np.float64),axis=-1).max())for p in m['primitives'])
            if max_e[key]>2e-6:raise ValueError(('Portable weight drift',name,key,max_e[key]))
        if not max_e:raise ValueError(name+' has no baked actual PSD lanes')
        if name in ms[:2]and sorted(max_e)!=sorted(NAMES):raise ValueError('Body/hull lost named target')
        if name not in ms[:2] and min(off.values())<1e-7:raise ValueError(('dead visible morph',name))
        role[name]={'max_weight_error_601':max_e,'delta_metres':off,'time_keys':len(f)}
    result={}
    for phase in poses:
        t=(phase-1)/30.; worlds={}
        def world(i):
            if i in worlds:return worlds[i]
            n=ns[i]
            if 'matrix'in n:
                M=np.array(n['matrix'],dtype=np.float64).reshape((4,4)).T
            else:
                def get(k,d):
                    if (i,k)not in look:return np.array(n.get(k,d),dtype=np.float64)
                    return sampler(*look[i,k][:2],t,look[i,k][2],rot=k=='rotation')
                M=np.eye(4)
                M[:3,:3]=Rotation.from_quat(get('rotation',[0,0,0,1])).as_matrix()*get('scale',[1,1,1])
                M[:3,3]=get('translation',[0,0,0])
            worlds[i]=world(parent[i]) @ M if i in parent else M
            return worlds[i]
        J=np.asarray([world(x)for x in joint])@ibm
        rs={}
        for ix,name in enumerate(ms):
            i=map_name[name]; node=ns[i]; mesh=g['meshes'][node['mesh']]
            f,v,I=look[i,'weights']; vals=sampler(f,v,t,I)
            if node.get('skin')!=0:raise ValueError('unexpected unskinned PSD role')
            allv=[]
            for p in mesh['primitives']:
                at=p['attributes']; P=acc(at['POSITION']).astype(np.float64).copy()
                for k,s in enumerate(vals):
                    if abs(s)>1e-8:P+=s*acc(p['targets'][k]['POSITION'])
                hp=np.insert(P,3,1.,axis=1)
                cur=np.zeros((len(hp),4))
                sw=np.zeros(len(hp))
                for lane in range(5):
                    k=f'JOINTS_{lane}'
                    if k not in at:break
                    jt=acc(at[k]); wt=acc(at[f'WEIGHTS_{lane}'])
                    sw+=wt.sum(1)
                    for slot in range(jt.shape[1]):
                        cur+=wt[:,slot,None]*np.einsum('nij,nj->ni',J[jt[:,slot]],hp)
                if abs(sw-1).max()>.001:raise ValueError(('Bad actual skin weight sum',name,float(abs(sw-1).max())))
                allv.append(cur[:,(0,2,1)]*np.array([1.,-1.,1.])/sw[:,None])
            verts=np.concatenate(allv)
            d,p=distance(native[f'v{phase}_{ix}'],verts)
            rs[name]={'max_native_to_GLTF_geometry_mm':1000*d,'p99_native_to_GLTF_geometry_mm':1000*p,'portable_vertices':len(verts)}
        result[phase]=rs
    mx=max(v['max_native_to_GLTF_geometry_mm']for f in result.values()for v in f.values())
    p99=max(v['p99_native_to_GLTF_geometry_mm']for f in result.values()for v in f.values())
    out={'actual_glb_sha256':h,'actual_native_blend_sha256':str(native['source_sha']),
         'native_angles_and_weights_checked_601':True,'source_morph_data_active_clips':len(root_curves),'actual_GLB_mesh_bone_count':len(joint),
         'shader_skinning_independent_CPU':'GLTF documented embedded position+weighted morph offsets then glTF joint matrices; compare exact native evaluated mesh.',
         'role_lanes':role,'motion_sample_phase_numbering_blender_frames':poses,'frame_world_spatial_error':result,'max_mm':mx,'p99_mm':p99,'error_mm_limit':o.limit_mm,
         'pass':bool(mx<o.limit_mm)}
    p=o.output.with_suffix('.part.json');p.write_text(json.dumps(out,indent=2)+'\n');p.replace(o.output)
    print('True compact portable geometry',h,'max mm',mx,'p99 mm',p99,'PASS'if out['pass']else 'FAIL')
    if not out['pass']:raise ValueError('Blender vs GLB truth exceeded admitted tolerance')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('input','native','deltas','output'):p.add_argument('--'+arg,type=Path,required=True)
    p.add_argument('--limit-mm',type=float,default=.15)
    verify(p.parse_args())
