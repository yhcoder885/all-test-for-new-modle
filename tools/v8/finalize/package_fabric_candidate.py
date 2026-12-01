"""Experimental packed-physical-surface GLB; body/PSD/Face bit-preserved, cloth fixed-point scope explicit."""
import argparse,collections,hashlib,json,os,struct,sys,tempfile
from pathlib import Path
from io import BytesIO
import numpy as np
from optimize_exact import GLB,checksum,SRC,T,D,BASE,default,redundant_track,invariant,channels,save_glb
from point_storage_probe import clip_buffers
EXT='SUZU_physical_surface_cache'
def crop(a,deny):return {k:v for k,v in a.items()if k not in deny}
def make(src,out,cache,meta,report):
 assert checksum(src)==SRC and checksum(cache)==meta['sha256'] and not out.exists() and meta['codec'] in ('deflate','rgb16png')
 native=meta['codec']=='rgb16png'
 S=GLB(src);s=S.j;n=crop(s,{'meshes','animations','accessors','bufferViews','buffers','images','skins'});n.update(meshes=[],animations=[],accessors=[],bufferViews=[],images=[],skins=[],buffers=[]);pools={};viewmap={};origAccess={};memo={};M=clip_buffers(S);garment={i:(role,ids,b,d)for role,i,ids,b,d in M};meshmap={s['nodes'][i]['mesh']:i for i in garment};
 if native:
  meta['nodes']=[[i,ids.tolist(),role]for role,i,ids,_,_ in M]
 assert len(meshmap)==len(M)==len(meta['nodes'])
 def putb(raw,role,stride=0):
  key=(role,stride)if role not in ('image','extra')else (role,len(pools));h=hashlib.sha256(raw).hexdigest();sig=key+(h,)
  if sig in memo:return memo[sig]
  if key not in pools:
   v={'buffer':0};j=len(n['bufferViews']);n['bufferViews'].append(v);viewmap[key]=j
   if role=='vertices':v.update(target=34962,byteStride=stride)
   if role=='indices':v.update(target=34963)
   pools[key]=(BytesIO(),v)
  w,_=pools[key];w.write(b'\0'*(-w.tell()%4));k=w.tell();w.write(raw);memo[sig]=(viewmap[key],k);return memo[sig]
 def puta(old,role,custom=None):
  k=(old,role)
  if custom is None and k in origAccess:return origAccess[k]
  a=S.metadata(old)
  if 'sparse' in a:
   sp=dict(a['sparse']);a['sparse']=sp
   for m in ('indices','values'):
    z=sp[m];v,o=putb(S.block(z['bufferView']),'sparse_'+m);sp[m]={**z,'bufferView':v,'byteOffset':o+z.get('byteOffset',0)}
  else:
   if custom is None:bb=S.raw(old)
   else:
    bb=custom.tobytes();assert len(custom)==a['count'];
    if 'min' in a:a['min']=[float(x)for x in custom.min(0)];a['max']=[float(x)for x in custom.max(0)]
   v,o=putb(bb,role,T[a['componentType']].itemsize*D[a['type']]if role=='vertices'else 0);a.update(bufferView=v,byteOffset=o)
  q=len(n['accessors']);n['accessors'].append(a)
  if custom is None:origAccess[k]=q
  return q
 for j,sm in enumerate(s['meshes']):
  mi=meshmap.get(j);mesh={**sm,'primitives':[]};n['meshes'].append(mesh)
  for p in sm['primitives']:
   q={**p};mesh['primitives'].append(q);over={}
   if mi is not None:
    b,d=garment[mi][2:];w=np.array(s['nodes'][mi].get('weights',sm['weights']));assert len(w)==len(d)
    neutral=(b.reshape(-1).astype('f8')+w@d.astype('f8')).reshape(-1,6).astype('f4');over=dict(POSITION=neutral[:,:3].copy(),NORMAL=neutral[:,3:].copy());mesh.pop('weights',None);assert 'weights'not in s['nodes'][mi];q.pop('targets',None)
   else:
    if 'targets'in p:q['targets']=[{k:puta(v,'vertices')for k,v in x.items()}for x in p['targets']]
   q['attributes']={k:puta(v,'vertices',over.get(k))for k,v in p['attributes'].items()}
   if 'indices' in p:q['indices']=puta(p['indices'],'indices')
 for x in s['skins']:n['skins'].append({**x,'inverseBindMatrices':puta(x['inverseBindMatrices'],'skin')})
 for im in s['images']:
  v,o=putb(S.block(im['bufferView']),'image');assert o==0;n['images'].append(dict(im,bufferView=v))
 for x in s['animations']:
  q={**x,'samplers':[],'channels':[]};n['animations'].append(q);snew={}
  for c in x['channels']:
   i=c['target']['node'];p=c['target']['path'];ref=x['samplers'][c['sampler']];a,b=ref['input'],ref['output']
   if p=='weights'and i in garment:continue
   early=S.arr(b).reshape(len(S.arr(a)),-1);protected=p=='weights' or ('Hips'in s['nodes'][i]['name'] and p=='translation')
   if redundant_track(early,default(s,s['nodes'][i],p),p,protected,S.metadata(b).get('normalized',False)):continue
   if c['sampler'] not in snew:snew[c['sampler']]=len(q['samplers']);q['samplers'].append({**ref,'input':puta(a,'anim'),'output':puta(b,'anim')})
   q['channels'].append({**c,'sampler':snew[c['sampler']]})
 # Cache is one ordinary BIN buffer view, locally decoded in-browser using standard Streams. This experimental decoder must be explicit.
 b,o=putb(cache.read_bytes(),'extra');assert o==0;d={**meta,'bufferView':b,'schema':2 if native else 1,'precision_scope':'only fabric pre-skin, in meters and normalized pre-light units; original all facial, PSD and skeleton samples retained'}
 n['extensionsUsed']=[*n.get('extensionsUsed',[]),EXT];n['extensionsRequired']=[EXT];n['extensions']={**n.get('extensions',{}),EXT:d}
 tmp=out.with_suffix('.partial');J,B=save_glb(n,pools,out,tmp);os.replace(tmp,out)
 outrep={'source_sha':SRC,'candidate_sha256':checksum(out),'size':out.stat().st_size,'json_bytes':J,'bin_bytes':B,'static_and_body_bytes':out.stat().st_size-cache.stat().st_size,'physical_payload_bytes':cache.stat().st_size,'extension':EXT,'face_psd_and_bone_sampler_bytes_unchanged_unless_equal_effective_base':True,'true_RGB16_native_inputs_copied_bitwise':native,'this_is_not_per_channel_bit_exact_legacy_GLTF_cloth':True,'requires_explicit_local_fabric_decoder':True};report.write_text(json.dumps(outrep,indent=2)+'\n');return outrep
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('output',type=Path);p.add_argument('--cache',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args();print(make(a.input,a.output,a.cache,json.loads(a.cache.with_suffix('.json').read_text()),a.report),flush=True)
