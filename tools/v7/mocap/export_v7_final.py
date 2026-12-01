"""Cold export exact gated V7 scene to a single independently importable 20.000s GLB."""
from pathlib import Path
import argparse,hashlib,json,os,struct,sys
import bpy
import numpy as np

NAME='Suzu V7 | Optical Mocap Dance'
FPS=30
SAMPLES=600

def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()

def read_glb(p):
    b=p.read_bytes()
    magic,ver,n,lenj,tag=struct.unpack_from('<4sIIII',b)
    assert (magic,ver,n,tag)==(b'glTF',2,len(b),0x4e4f534a)
    length,tag=struct.unpack_from('<II',b,20+lenj);binary=b[28+lenj:]
    assert length==len(binary) and tag==0x004e4942
    return json.loads(b[20:20+lenj]),binary

def accessor(g,b,ix):
    q=g['accessors'][ix];v=g['bufferViews'][q['bufferView']]
    assert q['componentType']==5126 and v.get('buffer',0)==0 and not q.get('sparse')
    count=q['count'];d={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[q['type']]
    at=q.get('byteOffset',0)+v.get('byteOffset',0)
    return np.ndarray((count,d),'<f4',buffer=b,offset=at,strides=(v.get('byteStride',4*d),4))

def normalized_timing(g,b,ss):
    raw=bytearray(b)
    w={};orig={}
    for i in {x['input']for x in ss}:
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
        r=accessor(g,raw,i)[:,0]
        y=np.rint(r.astype(np.float64)*30.).astype(np.int64)
        if (y[0] not in (0,1) or y[-1]-y[0]!=SAMPLES or np.max(np.abs(r.astype(np.float64)*30-y))>3e-5
             or any(p>=q for p,q in zip(y,y[1:]))):
            raise ValueError(('Noncanonical source-time ticks',i,r[0],r[-1],len(r)))
        orig[int(y[0])]=orig.get(int(y[0]),0)+1
        nn=(y-y[0])/30.
        r[:]=nn.astype(np.float32)
        a['min']=[0.];a['max']=[20.]
        w[i]=nn
    return bytes(raw),orig,w

def write_glb(dst,g,raw):
    j=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*((-len(j))%4)
    tmp=dst.with_suffix('.pending')
    tmp.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(raw),len(j),0x4e4f534a)+j+
      struct.pack('<II',len(raw),0x004e4942)+raw)
    os.replace(tmp,dst)

def faces(g,n):
    node=g['nodes'][n]
    return g['meshes'][node['mesh']]['extras']['targetNames']

def write(q):
    src=Path(bpy.data.filepath);h=sha(src)
    render_sha=json.loads(q.blend_proof.read_text())['suzu_blend_sha256']
    if h!=render_sha:raise ValueError(f'Wrong canonical Blend {h}')
    q.output.parent.mkdir(parents=True,exist_ok=True)
    s=bpy.context.scene;rig=bpy.data.objects['Armature'];fo=bpy.data.objects['Face'];bo=bpy.data.objects['Body']
    if (s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)!=(1,600,30,1.):raise ValueError('Wrong scene timeline')
    actions=(rig.animation_data,fo.data.shape_keys.animation_data,bo.data.shape_keys.animation_data)
    if [x.action.name for x in actions]!=[NAME,NAME+' / Face',NAME+' / Body']:
        raise ValueError('Old/missing active clips')
    for ad in actions:
        if ad.action.frame_range[:]!=[1.,601.]: # bpy uses Vector; actual tuple check below
            if tuple(ad.action.frame_range)!=(1.,601.):raise ValueError((ad.action.name,tuple(ad.action.frame_range)))
        ad.use_nla=False
        for n in list(ad.nla_tracks):ad.nla_tracks.remove(n)
    s.frame_end=601 # in-memory exporter scope only
    s.frame_set(1)
    hidden=bpy.data.materials['V6 | culled cool indigo hair rim']
    hidden.use_backface_culling=True
    nd=hidden.node_tree.nodes
    hidden.node_tree.links.new(nd['Principled BSDF'].outputs['BSDF'],nd['Material Output'].inputs['Surface'])
    raw=q.output.with_name(q.output.stem+'_raw.glb')
    opts=dict(filepath=str(raw.resolve()),export_format='GLB',export_apply=False,export_animations=True,
       export_lights=False,export_cameras=False,export_vertex_color='MATERIAL',export_skins=True,
       export_morph=True,export_morph_animation=True,export_animation_mode='ACTIVE_ACTIONS',
       export_force_sampling=False,export_anim_slide_to_zero=True,export_frame_range=True,export_anim_single_armature=False,
       export_extra_animations=False,export_materials='EXPORT',export_extras=True,export_try_sparse_sk=True,
       export_draco_mesh_compression_enable=False,export_optimize_animation_size=True)
    allowed=bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    if bpy.ops.export_scene.gltf(**{k:v for k,v in opts.items()if k in allowed})!={'FINISHED'}:raise RuntimeError('Bundled glTF export failed')
    g,b=read_glb(raw);glb_anim=g['animations']
    out={'name':NAME,'channels':[],'samplers':[]}
    origin=[t.get('name','')for t in glb_anim]
    if origin!=['Animation'] and (not origin or any(not n.startswith(NAME)for n in origin)):
        raise ValueError(('Unexpected requested archival action included',origin))
    for t in glb_anim:
        n=len(out['samplers']);out['samplers']+=t['samplers']
        out['channels'] += [{**v,'sampler':v['sampler']+n}for v in t['channels']]
    table={(g['nodes'][c['target']['node']]['name'],c['target']['path']):c for c in out['channels']}
    if len(table)!=len(out['channels']):raise ValueError('Ambiguous animation channels')
    b,orig,ticks=normalized_timing(g,b,out['samplers'])
    r0=g.get('skins',[])
    if len(r0)!=1 or len(r0[0]['joints'])!=186:raise ValueError('Native skin lost')
    weights={x for x,y in table if y=='weights'}
    if weights!={'Face','Body'}:raise ValueError(('Missing native face or high-flex protective morph drives',weights))
    def table_at(n,c):
        st=out['samplers'][table[n,c]['sampler']]
        return accessor(g,b,st['input'])[:,0].copy(),accessor(g,b,st['output']).copy(),st
    tt,root,st=table_at('J_Bip_C_Hips','translation')
    if len(tt)!=601 or tuple(tt[[0,-1]])!=(0.,20.):raise RuntimeError(('Not true full-motion channel',len(tt),tt[0],tt[-1]))
    rx=np.ptp(root,axis=0)
    if not .92<max(rx)<1.04:raise ValueError(('Mocap root sweeps lost',rx.tolist()))
    angular={}
    for n0 in ('J_Bip_L_UpperArm','J_Bip_R_UpperArm','J_Bip_L_Foot','J_Bip_R_Foot',
               'J_Bip_C_Head','J_Sec_R_SkirtFront_end_01','J_Sec_Hair6_13'):
        t,u,_=table_at(n0,'rotation')
        assert len(t)>100 and np.allclose(np.linalg.norm(u,axis=1),1,atol=3e-5),n0
        angular[n0]=float(2*np.degrees(np.arccos(np.clip(np.abs(u@u[0]),0,1))).max())
    idF=table['Face','weights']['target']['node'];idB=table['Body','weights']['target']['node']
    shapeF=faces(g,idF);shapeB=faces(g,idB)
    if len(shapeF)!=57 or len(shapeB)!=2:raise ValueError((len(shapeF),len(shapeB)))
    tf,wf,_=table_at('Face','weights')
    wf=wf.reshape((-1,57));assert len(tf)==len(wf)
    bb=table_at('Body','weights')[1].reshape((-1,2))
    if min(bb.max(0))<.8:raise ValueError('Protective mesh shape motion lost')
    cues={}
    for tag,f,key,val in (('energized smile',53,'Fcl_EYE_Joy',.30),
       ('right-eye preserved left wink',405,'Fcl_EYE_Joy_L',1.),('bilateral blink',58,'Fcl_EYE_Close',1.)):
        t=(f-1)/30.;j=int(np.argmin(abs(tf-t)));actual=float(wf[j,shapeF.index(key)])
        if abs(float(tf[j])-t)>2e-6 or abs(actual-val)>2e-6:raise ValueError(('Missing locked face cue',tag,key,f,actual))
        cues[tag]={'frame1':f,'key_name':key,'actual_weight':actual}
    if any('uri'in a for a in g.get('images',[])) or any('uri'in a for a in g.get('buffers',[])):
        raise ValueError('Portable output uses external files')
    ms={x['name']:x for x in g['materials']}
    for n in ('V6 | silver lavender to mist blue','V6 | cool violet underfur'):
        assert 'KHR_materials_unlit' in ms[n].get('extensions',{})
    if ms[hidden.name].get('doubleSided',False):raise ValueError('Hair line back-cull lost')
    g['animations']=[out]
    write_glb(q.output,g,b);raw.unlink()
    proof={'native_source_sha256':h,'actual_GLB_sha256':sha(q.output),'asset_size':q.output.stat().st_size,
           'portable_active_single_clip':NAME,'preexisting_archive_clips_not_exported':True,
           'render_frames_native0_inclusive':[0,599],'actual_clip_time_domain_s':[0.0,20.0],
           'right_endpoint':{'source_index0':7920,'not_last_frame_copy':bool(not np.array_equal(root[-1],root[-2]))},
           'motion_capture_actual_pelvis_translation_spans_GLB_xyz_by_m':rx.tolist(),
           'measured_node_rotation_range_degrees':angular,'native_skeleton_joints':186,
           'total_anim_channels':len(table),'portable_face_target_names':shapeF,'protected_body_corrective_target_names':shapeB,
           'known_locked_cues_actual_portable_weights':cues,'portable_sampler_lattice_original_offsets':orig,
           'offline_GLB_pack_images_count':len(g['images']),'zero_external_buffer_or_image_uris':True}
    q.proof.write_text(json.dumps(proof,indent=2)+'\n')
    if sha(src)!=h:raise ValueError('Source changed while exporting')
    print('FINAL ACTUAL GLB',q.output,proof['asset_size'],proof['actual_GLB_sha256'],len(table),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--blend-proof',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--proof',type=Path,required=True);write(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
