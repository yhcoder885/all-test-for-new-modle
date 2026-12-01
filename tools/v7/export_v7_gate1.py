"""Export portable V7 without adding or editing motion. Gate2 archived track is preserved."""
import argparse,hashlib,json,os,struct,sys
from pathlib import Path
import bpy

BASE_GLB='1a03c6010d6f4fff243c5826d10882ed55b15b96afdeb669e0e10a288a37a927'
DIGEST=lambda b:hashlib.sha256(b).hexdigest()
def glb(path):
    b=path.read_bytes();magic,version,length,size,typ=struct.unpack_from('<4sIIII',b)
    assert (magic,version,length,typ)==(b'glTF',2,len(b),0x4e4f534a)
    n,typ=struct.unpack_from('<II',b,20+size)
    assert n==len(b)-28-size and typ==0x004e4942
    return json.loads(b[20:20+size]),b[28+size:]
def values(j,raw,ref):
    a=j['accessors'][ref];s=j['bufferViews'][a['bufferView']]
    size={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]*{5120:1,5121:1,5122:2,5123:2,5125:4,5126:4}[a['componentType']]
    base=s.get('byteOffset',0)+a.get('byteOffset',0);stride=s.get('byteStride',size)
    if a.get('sparse') or s.get('buffer',0)!=0:raise ValueError('Unexpected animation data encoding')
    verify=raw[base:base+size*a['count']] if stride==size else b''.join(raw[base+i*stride:base+i*stride+size] for i in range(a['count']))
    assert len(verify)==size*a['count']
    return (a['type'],a['componentType'],a['count'],a.get('normalized',False),DIGEST(verify))
def channels(j,raw):
    d={}
    for tracks in j.get('animations',()):
        for ch in tracks['channels']:
            t=ch['target'];key=(j['nodes'][t['node']]['name'],t['path'])
            if key in d:raise ValueError(('Duplicated animation',key))
            k=tracks['samplers'][ch['sampler']]
            d[key]=(ch,k,values(j,raw,k['input']),values(j,raw,k['output']))
    return d
def save(path,j,chunk):
    p=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode();p+=b' '*((-len(p))%4)
    temp=path.with_suffix('.pending');temp.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(p)+len(chunk),len(p),0x4e4f534a)
                  +p+struct.pack('<II',len(chunk),0x004e4942)+chunk)
    os.replace(temp,path)
def face_mesh(obj):
    candidates=[m for m in obj['meshes']if len(m.get('extras',{}).get('targetNames',[]))==57]
    assert len(candidates)==1,len(candidates)
    return candidates[0]
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--reference',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--proof',type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    if DIGEST(a.reference.read_bytes())!=BASE_GLB:raise ValueError('gate2 GLB is not commit-pinned')
    if a.reference.resolve()==a.out.resolve() or a.out.suffix!='.glb':p.error('Separate portable output expected')
    src=Path(bpy.data.filepath);pre=DIGEST(src.read_bytes())
    a.out.parent.mkdir(parents=True,exist_ok=True)
    path=a.out.with_name(a.out.stem+'.raw.glb')
    # Portable reverse-normal hair shell contracts: preserve layer data,
    # color and backface culling. These are in-memory export nodes only.
    edge=bpy.data.materials['V6 | culled cool indigo hair rim']
    edge.use_backface_culling=True
    ed=edge.node_tree
    ed.links.new(ed.nodes['Principled BSDF'].outputs['BSDF'],ed.nodes['Material Output'].inputs['Surface'])
    res=bpy.ops.export_scene.gltf(filepath=str(path.resolve()),export_format='GLB',export_apply=False,
        export_animations=True,export_cameras=False,export_lights=False,export_vertex_color='MATERIAL',
        export_skins=True,export_morph=True,export_all_influences=False,export_materials='EXPORT',export_extras=True)
    if res!={'FINISHED'}:raise RuntimeError(res)
    # Fix only old exporter packaging differences by directly matching all
    # 559 signed source numerical streams; no rebake, no new dance or clip.
    x,xb=glb(path);ref,rb=glb(a.reference);expect,actual=channels(ref,rb),channels(x,xb)
    if len(expect)!=559 or set(expect)!=set(actual):raise ValueError((len(expect),len(actual),len(set(expect)^set(actual))))
    tracks=[];samps=[];signed=[]
    for k,(ch,s,ti,val) in expect.items():
        new_ch,new_s,new_ti,new_val=actual[k]
        if (ti,val)!=(new_ti,new_val):raise ValueError(('archived key array changed',k))
        cr=new_ch.copy();cr['sampler']=len(samps)
        sp={key:v for key,v in new_s.items()if key!='interpolation'}
        if 'interpolation' in s:sp['interpolation']=s['interpolation']
        tracks.append(cr);samps.append(sp);signed.append((k,s.get('interpolation','LINEAR'),ti,val))
    baseclip=ref['animations'][0]
    x['animations']=[{**baseclip,'channels':tracks,'samplers':samps}]
    k=x['skins'][0]['joints']
    expected=ref['skins'][0]['joints']
    if len(k)!=186 or [x['nodes'][i]['name']for i in k]!=[ref['nodes'][i]['name']for i in expected]:
        raise ValueError('Signed 186-bone joint order not exported')
    f=face_mesh(x);orig=face_mesh(ref)
    keys=f['extras']['targetNames']
    if keys!=orig['extras']['targetNames'] or not all(len(p['targets'])==57 for p in f['primitives']):
        raise ValueError('Portable morph targets not usable')
    m={p['name']:p for p in x['materials']}
    for name in ['V6 | silver lavender to mist blue','V6 | cool violet underfur']:
        assert 'KHR_materials_unlit' in m[name]['extensions']
    assert not m[edge.name].get('doubleSided',False)
    required={}
    for role in ('EyeIris','EyeWhite','Face_00_SKIN','FaceEyeline','FaceBrow','FaceEyelash'):
        pname=next(k for k in m if role in k);r=m[pname]
        q=r['pbrMetallicRoughness']['baseColorTexture']['index'];tex=x['textures'][q]
        v=x['bufferViews'][x['images'][tex['source']]['bufferView']]
        start=v.get('byteOffset',0)
        if 'KHR_materials_unlit' not in r.get('extensions',{}):raise ValueError(('Nonportable shader',role))
        required[role]=DIGEST(xb[start:start+v['byteLength']])
    save(a.out,x,xb);path.unlink()
    result={'gate2_reference_glb_sha256':BASE_GLB,'source_blend_sha256':pre,
      'glb_sha256':DIGEST(a.out.read_bytes()),'glb_bytes':a.out.stat().st_size,
      'frozen_archived_animation_channels':len(tracks),'archived_animation_name':baseclip.get('name'),
      'archived_tracks_value_time_and_interpolation_fingerprint':DIGEST(json.dumps(signed,separators=(',',':')).encode()),
      'new_dance_or_animation':False,'joint_labels':len(k),'native_morph_targets_plus_basis':['Basis']+keys,
      'actual_packed_unlit_images_sha256':required}
    a.proof.parent.mkdir(parents=True,exist_ok=True)
    a.proof.write_text(json.dumps(result,indent=2)+'\n')
    assert pre==DIGEST(src.read_bytes())
    print('V7 GLB ready',a.out,result['glb_bytes'],result['glb_sha256'],flush=True)
if __name__=='__main__':main()
