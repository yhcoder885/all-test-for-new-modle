"""Denoise the Cycles beauty pass while preserving the original color space."""
import argparse,subprocess,tempfile
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('render',type=Path);p.add_argument('out',type=Path);p.add_argument('--oidn',type=Path,required=True);p.add_argument('--threads',type=int,default=4);a=p.parse_args()
x=np.asarray(Image.open(a.render).convert('RGB'),dtype=np.float32)/255.
h,w,_=x.shape
with tempfile.TemporaryDirectory(prefix='suzu-oidn-') as temp:
 q=Path(temp);p=q/'render.pfm';dst=q/'denoised.pfm'
 with p.open('wb') as f:f.write(f'PF\n{w} {h}\n-1.0\n'.encode());f.write(np.flipud(x).astype('<f4').tobytes())
 subprocess.run([str(a.oidn.resolve()),'-d','cpu','--ldr',str(p),'--srgb','--quality','high','--threads',str(a.threads),'-o',str(dst)],check=True)
 with dst.open('rb') as f:
  assert f.readline().strip()==b'PF';assert f.readline().split()==[str(w).encode(),str(h).encode()];scale=float(f.readline())
  y=np.flipud(np.frombuffer(f.read(),dtype='<f4' if scale<0 else '>f4').reshape(h,w,3))
 assert np.isfinite(y).all()
 mix=.89
 r=np.clip(x*(1-mix)+y*mix,0,1)
 a.out.parent.mkdir(parents=True,exist_ok=True)
 Image.fromarray(np.uint8(np.rint(r*255))).save(a.out,optimize=True)
 print('Denoised',w,h,'mean RGB absolute change:',np.abs(r-x).mean(),flush=True)
