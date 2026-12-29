"""Bundle a single-file offline player with no remote runtime dependencies."""
from pathlib import Path
import base64,os,re,sys,json,zipfile,hashlib
BASE=Path(__file__).resolve().parents[1];V=BASE/'viewer';W=BASE/'cache'
URL='https://github.com/yhcoder885/all-test-for-new-modle/tree/feat/lumi-dragon-atelier/lumi'
RAW='https://raw.githubusercontent.com/yhcoder885/all-test-for-new-modle/refs/heads/feat/lumi-dragon-atelier/lumi/output/'
FOLDER=os.environ.get('DRIVE',URL)
ZIP=os.environ.get('ZIP',RAW+'Pearl-360.zip')
def blob(p):return base64.b64encode(p.read_bytes()).decode()
def text(f):return (V/f).read_text()
def save(page,target,bindings):
 out=text(page)
 for k,v in bindings.items():out=out.replace('__'+k+'__',v)
 out=out.replace('__DRIVE__',FOLDER).replace('__ZIP__',ZIP)
 missing=re.findall(r'__[A-Z]+__',out)
 assert not missing,missing
 p=W/target;p.write_text(out)
 print('Saved',p.name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest()[:12])
def player():
 save('index.html','Pearl-360.html',dict(PLAYER=text('player.js'),VERT=text('pearl.vert'),FRAG=text('pearl.frag'),PAYLOAD=blob(W/'pearl.gz'),IMAGE=blob(BASE/'refs/A.png'),POSTER=blob(BASE/'qa/bind.png')))
def light():
 keys=json.loads((W/'angles.json').read_text())
 assert len(keys)==288
 data=[blob(W/'views'/('%03d.webp'%i)) for i in range(len(keys))]
 save('light.html','light.html',dict(ANGLES=json.dumps(keys),STILLS=json.dumps(data,separators=(',',':'))))
def archive():
 names={'index.html':W/'Pearl-360.html','light.html':W/'light.html','motion.mp4':W/'motion.mp4','orbit.mp4':W/'orbit.mp4','打开说明.txt':V/'guide.txt','CREDITS.md':BASE/'CREDITS.md'}
 filename=W/'Pearl-360.zip'
 with zipfile.ZipFile(filename,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
  for n,p in names.items():z.write(p,n)
  z.writestr('SHA256SUMS.txt',''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+n+'\n' for n,p in names.items()))
 with zipfile.ZipFile(filename) as z:assert z.testzip() is None
 print('Archive',filename.stat().st_size,hashlib.sha256(filename.read_bytes()).hexdigest())
if __name__=='__main__':
 for command in sys.argv[1:] or ['player']:
  {'player':player,'light':light,'zip':archive}[command]()
