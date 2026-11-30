import json,struct,sys
from pathlib import Path
a,b=map(Path,sys.argv[1:3]);raw=a.read_bytes();ln=struct.unpack_from('<I',raw,12)[0];x=json.loads(raw[20:20+ln]);old=raw[20+ln:]
ss=[];ch=[];seen=set()
for anim in x['animations']:
 s0=len(ss);ss.extend(anim['samplers'])
 for c in anim['channels']:
  k=(c['target']['node'],c['target']['path'])
  assert k not in seen,k
  seen.add(k);ch.append({**c,'sampler':c['sampler']+s0})
assert any(k[1]=='weights' for k in seen) and len(x['skins'][0]['joints'])==186
x['animations']=[dict(name='Suzu V5 native 11.4s performance',samplers=ss,channels=ch)]
p=json.dumps(x,separators=(',',':'),ensure_ascii=False).encode();p+=b' '*((-len(p))%4)
b.write_bytes(raw[:8]+struct.pack('<II',20+len(p)+len(old),len(p))+b'JSON'+p+old)
print('One authored rig and expression clip',len(ch),'channels',b.stat().st_size)
