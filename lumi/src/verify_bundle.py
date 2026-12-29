"""Check that a delivered ZIP genuinely contains both viewers, the matching
mesh, all 288 angle files, the source guide and the two decoded films."""
import hashlib,json,sys,zipfile,base64,gzip,struct,re,os
from pathlib import Path
root=Path(__file__).resolve().parents[1];q=root/'qa'
archive=root/'output/Pearl-360.zip'
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):return sha(p.read_bytes())
def script(data,key):return re.search(r'<script id="'+key+r'"[^>]*>(.*?)</script>',data,flags=re.S)[1]
def binary(s):return base64.b64decode(s,validate=True)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 names={name:sha(z.read(name)) for name in z.namelist() if name!='SHA256SUMS.txt'}
 expected={name:h for h,name in (row.split('  ',1) for row in z.read('SHA256SUMS.txt').decode().splitlines())}
 assert expected==names
 for file in ['motion','orbit']:
  assert names[file+'.mp4']==json.loads((q/('media-'+file+'.json')).read_text())['sha256']
 assert names['index.html']==digest(root/'output/Pearl-360.html')
 page=z.read('index.html').decode()
 stream=binary(script(page,'asset'))
 assert sha(stream)==json.loads((q/'web-mesh.json').read_text())['mesh_sha256']
 raw=gzip.decompress(stream);header=int.from_bytes(raw[:4],'little')
 m=json.loads(raw[4:4+header]);assert len(m['settle']['offsets'])==338
 assert m['settle']['offsets'][-1]==len(memoryview(raw)[4+header+m['chunks']['residual'][0]:])//8
 assert sha(binary(script(page,'atlas')))==digest(root/'refs/A.png')
 assert sha(binary(script(page,'preview')))==digest(root/'qa/bind.png')
 light=z.read('light.html').decode()
 k=json.loads(re.search('const angles=(.*?);',light)[1])
 assert len(set(tuple(e) for e in k))==288
 images=json.loads(re.search('const frames=(.*?);',light)[1])
 assert len(images)==288
 for i,src in enumerate(images):
  p=root/'cache/views'/('%03d.webp'%i)
  webp=binary(src)
  assert webp[:4]==b'RIFF' and webp[8:12]==b'WEBP'
  if p.exists():assert sha(webp)==digest(p)
 assert len(set(images))==len(images)
 assert not re.findall(r'<(?:img|script|link)\b[^>]*\b(?:href|src)="https?://',page+light,flags=re.I)
 links=re.findall(r'href="\./(.*?)"',page+light)
 assert not set(links)-set(names)
 report={'zip':archive.name,'bytes':archive.stat().st_size,'sha256':digest(archive),'members':names,'decoded_views':len(images),'mesh':{key:m[key] for key in ['vertices','triangles','edges','frames','fps']},'bones':len(m['bones']),'meshes':len(m['parts']),'same_reference':True,'relative_links_resolved':True}
 (q/'bundle.json').write_text(json.dumps(report,ensure_ascii=False,indent=1))
 print(report)
