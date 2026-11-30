"""Denoise a Cycles color render without changing view, crop, or alpha."""
import argparse,hashlib,json,subprocess,tempfile
from pathlib import Path
import numpy as np
from PIL import Image

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def write_pfm(path,arr):
    h,w,c=arr.shape
    assert c==3
    with path.open('wb') as f:
        f.write(f'PF\n{w} {h}\n-1.0\n'.encode())
        np.asarray(arr[::-1],dtype='<f4').tofile(f)

def read_pfm(path):
    with path.open('rb') as f:
        assert f.readline().strip()==b'PF'
        w,h=map(int,f.readline().split())
        order='<' if float(f.readline())<0 else '>'
        return np.fromfile(f,dtype=order+'f4').reshape(h,w,3)[::-1]

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('input',type=Path);p.add_argument('output',type=Path)
p.add_argument('--oidn',required=True,type=Path)
a=p.parse_args()
base=np.array(Image.open(a.input).convert('RGBA'))
alpha=base[:,:,3]
rgb=base[:,:,:3].astype(np.float32)/255.
# White is also the studio plate; avoid black fringe leaking into the filter.
rgba=rgb*(alpha[:,:,None]/255.)+(1.-alpha[:,:,None]/255.)
with tempfile.TemporaryDirectory() as t:
    t=Path(t)
    write_pfm(t/'input.pfm',rgba)
    subprocess.run([str(a.oidn.resolve()),'--device','cpu','--ldr',str(t/'input.pfm'),
                    '--srgb','--quality','high','--threads','4','-o',str(t/'output.pfm')],check=True)
    raw=np.uint8(np.rint(np.clip(read_pfm(t/'output.pfm'),0,1)*255))
# Leave fractional coverage pixels alone; only denoise fully opaque color.
out=base.copy();out[alpha==255,:3]=raw[alpha==255]
Image.fromarray(out).save(a.output)
record={'filter':'Intel Open Image Denoise RT, sRGB LDR, alpha untouched',
        'source_sha256':sha(a.input),'output_sha256':sha(a.output),'size':list(base.shape[:2][::-1])}
a.output.with_suffix(a.output.suffix+'.denoise.json').write_text(json.dumps(record,indent=2)+'\n')
