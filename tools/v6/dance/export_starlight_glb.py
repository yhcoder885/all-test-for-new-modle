"""One exact named Stage4A GLB clip; cold export from the baked native scene."""
from __future__ import annotations
import argparse,hashlib,json,math,os,struct,sys
from pathlib import Path
import bpy
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parent.parent)]
from sculpt_hair import read_glb
from choreography import NAME,FACE_NAME,FPS,SAMPLES

def sha(p):
    with p.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()

def times(g,bb,idx):
    a=g['accessors'][idx];v=g['bufferViews'][a['bufferView']]
    at=v.get('byteOffset',0)+a.get('byteOffset',0)
    assert a['componentType']==5126 and a['type']=='SCALAR'
    return struct.unpack_from('<'+'f'*a['count'],bb,at)

def rotations(g,bb,idx):
    a=g['accessors'][idx];v=g['bufferViews'][a['bufferView']]
    at=v.get('byteOffset',0)+a.get('byteOffset',0)
    assert a['componentType']==5126 and a['type']=='VEC4'
    return [struct.unpack_from('<ffff',bb,at+i*v.get('byteStride',16))for i in range(a['count'])]

def align_timeline(g,bb,samplers):
    # 4.3 writes authored bone curves at absolute f/30 but sampled native
    # shapes already at (f−1)/30. Remap only the measured input accessors;
    # both are one integer frame lattice. No motion output is altered.
    bb=bytearray(bb);origins={}
    for i in {s['input']for s in samplers}:
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
        ts=times(g,bb,i);ticks=[round(FPS*t)for t in ts]
        zero=ticks[0]
        if (zero not in (0,1) or ticks[-1]-zero>SAMPLES or
                any(abs(FPS*t-k)>3e-5 for t,k in zip(ts,ticks)) or
                any(x>=y for x,y in zip(ticks,ticks[1:]))):
            raise ValueError(f'Unexpected exporter input timing: {i}, {ts[0]} to {ts[-1]}')
        values=[(k-zero)/FPS for k in ticks]
        p=v.get('byteOffset',0)+a.get('byteOffset',0)
        struct.pack_into('<'+'f'*len(values),bb,p,*values)
        a['min']=[values[0]];a['max']=[values[-1]]
        origins[str(zero)]=origins.get(str(zero),0)+1
    return bytes(bb),origins

def build(q):
    src=Path(bpy.data.filepath);h=sha(src);d=Path(q.out_dir).resolve();d.mkdir(parents=True,exist_ok=True)
    s=bpy.context.scene
    rig=next(o for o in s.objects if o.type=='ARMATURE')
    assert (s.frame_start,s.frame_end,s.render.fps)==(1,SAMPLES,FPS) and rig.animation_data.action.name==NAME
    assert bpy.data.objects['Face'].data.shape_keys.animation_data.action.name==FACE_NAME
    s.frame_end=SAMPLES+1
    for data in (rig.animation_data,bpy.data.objects['Face'].data.shape_keys.animation_data):
        data.use_nla=False
        for n in list(data.nla_tracks):data.nla_tracks.remove(n)
    m=bpy.data.materials['V6 | culled cool indigo hair rim'];m.use_backface_culling=True
    n=m.node_tree.nodes;m.node_tree.links.new(n.get('Principled BSDF').outputs['BSDF'],n.get('Material Output').inputs['Surface'])
    tmp=d/'suzu_v6_gate4_export_raw.glb';out=d/'suzu_v6_gate4.glb'
    opts=dict(filepath=str(tmp),export_format='GLB',export_apply=False,export_lights=False,export_cameras=False,
      export_vertex_color='MATERIAL',export_skins=True,export_animations=True,export_morph=True,
      export_animation_mode='ACTIVE_ACTIONS',export_force_sampling=False,export_anim_slide_to_zero=True,
      export_anim_single_armature=False,
      export_frame_range=True,export_materials='EXPORT',export_extras=True,export_try_sparse_sk=True)
    valid=bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    assert 'export_anim_single_armature' in valid
    assert bpy.ops.export_scene.gltf(**{k:v for k,v in opts.items()if k in valid})=={'FINISHED'}
    g,bb=read_glb(tmp);anim=g['animations']
    joined={'name':NAME,'samplers':[],'channels':[]}
    declared=[]
    for a in anim:
        declared.append(a.get('name',''))
        z=len(joined['samplers']);joined['samplers'].extend(a['samplers'])
        for c in a['channels']:joined['channels'].append({**c,'sampler':c['sampler']+z})
    # Blender 4.3 calls its merge of only the verified active actions "Animation".
    if declared!=['Animation'] and (not declared or not all(n.startswith(NAME)for n in declared)):
        raise ValueError(f'Wrong animation source(s): {declared}')
    channels=joined['channels'];unique={(c['target'].get('node'),c['target'].get('path')) for c in channels}
    if len(unique)!=len(channels):raise ValueError('Overlapping actor clip exports; cannot place in one track')
    weight_nodes={i for i,t in unique if t=='weights'}
    assert len(weight_nodes)==1 and g['nodes'][weight_nodes.pop()]['name']=='Face'
    bb,time_origins=align_timeline(g,bb,joined['samplers'])
    r=[times(g,bb,s['input'])for s in joined['samplers']]
    assert min(min(x)for x in r)>=-1e-6 and abs(max(max(z)for z in r)-15.)<1e-5
    rc=next(c for c in channels if g['nodes'][c['target']['node']]['name']=='Root' and c['target']['path']=='rotation')
    rs=rc['sampler']; assert abs(r[rs][0])<1e-6 and abs(r[rs][-1]-15.)<1e-5
    rot=rotations(g,bb,joined['samplers'][rs]['output'])
    assert len(rot)==len(r[rs]) and len(rot)>100
    angular_distance=lambda a,b:2*math.degrees(math.acos(min(1.,abs(sum(x*y for x,y in zip(a,b))))))
    assert max(angular_distance(rot[0],q)for q in rot)>170.
    turn=sum(angular_distance(a,b)for p,a,b in zip(r[rs],rot,rot[1:])if 7.53<=p<11.15)
    assert 340.0<turn<390.0,turn
    f=next(m for m in g['meshes'] if m.get('extras',{}).get('targetNames'))
    assert len(f['extras']['targetNames'])==57 and len(g['skins'][0]['joints'])==186
    g['animations']=[joined]
    encoded=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode()
    encoded+=b' '*((-len(encoded))%4)
    pending=out.with_suffix('.pending')
    pending.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(encoded)+len(bb),len(encoded),0x4e4f534a)
          +encoded+struct.pack('<II',len(bb),0x004e4942)+bb)
    os.replace(pending,out);tmp.unlink()
    proof={'native_source_sha256':h,'actual_GLB_sha256':sha(out),'active_single_portable_clip':NAME,
           'legacy_clips_not_exported':True,'zero_based_actual_render_samples':450,
           'time_domain_s':[min(min(x) for x in r),max(max(x) for x in r)],
           'actual_root_rotation_turn_degrees_during_phrase_3':turn,'absolute_native_accessor_frame_origins':time_origins,
           'duration_endpoint_only_repeats_last_pose':True,'total_native_channels':len(channels),'native_skeleton_joints':186}
    (d/'glb_dance_proof.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n')
    assert sha(src)==h
    print('STAGE4A PORTABLE READY',out,out.stat().st_size,proof['actual_GLB_sha256'],flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--out-dir',required=True)
    build(ap.parse_args(sys.argv[sys.argv.index('--')+1:]))
