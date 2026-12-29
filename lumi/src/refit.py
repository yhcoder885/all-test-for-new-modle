"""Account for the order of subdivision and skinning in the web player.
Only two subd surfaces (body and matching shorts) change the evaluation
order between Blender and WebGL. Store tiny, sparse post-skin corrections
in model coordinates, completely independent of the camera or expression.
"""
from pathlib import Path
import os,bpy,numpy as np,json,gzip,time,struct
root=Path(__file__).resolve().parents[1]
work=root/'cache'
program=(root/'src/webcheck.py').read_text()
exec(compile(program.split('def check(f):')[0],str(root/'src/webcheck.py'),'exec'),globals())
if 'settle' in meta:raise ValueError('Correction already packed; rebuild cache/pearl.gz from cache/pearl.bin before refitting.')
sub=[r for r in meta['parts'] if r[7]==5 or r[0].startswith('Lining •')]
first=min(r[1] for r in sub);n=sum(r[2] for r in sub)
assert n<32768 and sub[-1][1]+sub[-1][2]==first+n
assert not np.any(morphId[first:first+n])
for obj in scene.objects:
 if obj.type=='MESH' and obj.name not in (sub[0][0],sub[1][0]):obj.hide_set(True)
dg.update()
ids=ids[first:first+n];weights=weights[first:first+n];pos=pos[first:first+n]
def shaped(i):return pos
expected=np.empty_like(pos)
entries=[]
starts=[0];max_before=0.;max_after=0.
t0=time.time()
for f in range(1,meta['frames']+1):
 scene.frame_set(f)
 for name,ix,num,*rest in sub:
  verts=scene.objects[name].evaluated_get(dg).data.vertices
  assert len(verts)==num
  verts.foreach_get('co',expected[ix-first:ix-first+num].ravel())
 offset=expected-skin(f-1)
 r=np.linalg.norm(offset,axis=1)
 max_before=max(max_before,float(r.max()))
 selection=np.nonzero(r>.043)[0]
 v=np.rint(offset[selection]*128)
 assert np.abs(v).max(initial=0)<32767
 offset[selection]-=v/128
 max_after=max(max_after,float(np.linalg.norm(offset,axis=1).max()))
 entries.append(np.column_stack((selection,v)).astype('<i2'))
 starts.append(starts[-1]+len(selection))
 if f in [1,2,3,5] or f%24==0:print('refit',f,round(time.time()-t0,2),starts[-1],max_before,max_after,flush=True)
table=np.concatenate(entries).ravel()
body=bytearray(data[start:]);body.extend(bytes((-len(body))%4))
meta['chunks']['residual']=[len(body),len(table),'int16'];body.extend(table.tobytes())
meta['settle']={'base':first,'count':n,'offsets':starts}
header=json.dumps(meta,ensure_ascii=False,separators=(',',':')).encode()
header+=b' '*((-len(header))%4)
target=work/'pearl-next.gz'
with gzip.GzipFile(filename=str(target),mode='wb',compresslevel=6,mtime=0) as g:
 g.write(struct.pack('<I',len(header)));g.write(header);g.write(body)
result={'frame_count':len(starts)-1,'mesh_count':len(sub),'vertex_count':n,'records':starts[-1],'max_before_mm':max_before,'max_after_mm':max_after,'packed_size':target.stat().st_size}
print('refit complete',result,flush=True)
(root/'qa/refit.json').write_text(json.dumps(result,indent=1))
target.replace(work/'pearl.gz')
