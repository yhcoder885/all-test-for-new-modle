"""从原始扫描生成无需运行时重采样的 KTX2 纹理。保留原件。测试的离线编码器为 Khronos KTX-Software v4.4.2。"""
from pathlib import Path
import sys,json,base64,re,subprocess,tempfile,hashlib,shutil,time
ROOT=Path(__file__).resolve().parent.parent

def maps():
    d=json.JSONDecoder().raw_decode((ROOT/'assets/surfaces.js').read_text().split('=',1)[1])[0]
    for name,img in d.items():
        value=base64.b64decode(img.split(',',1)[-1])
        yield name,value
    for name in ('stone','walnut'):
        for f in sorted((ROOT/'assets'/name).glob('*.jpg')):
            yield name+'-'+f.stem,f.read_bytes()
    for key,encoded in re.findall(r"texfiles\[['\"]([^'\"]+)['\"]\]\s*=\s*['\"]data:image/\w+;base64,([^'\"]+)['\"]",(ROOT/'src/foliageBark.js').read_text()):
        yield key,base64.b64decode(encoded)

def encode_bytes(tool,name,b,out,loss,level,mode='uastc'):
    out.mkdir(exist_ok=True,parents=True)
    dest=out/(name+'.ktx2')
    with tempfile.TemporaryDirectory(dir=out) as work:
        src=Path(work)/(name+'.jpg')
        temp=Path(work)/dest.name
        src.write_bytes(b)
        start=time.monotonic()
        base=[tool,'create','--format','R8G8B8_UNORM','--assign-tf','linear','--convert-texcoord-origin','bottom-left','--generate-mipmap','--mipmap-wrap','wrap','--mipmap-filter','mitchell','--encode',mode,'--threads','1']
        if mode=='uastc':
            base+=['--uastc-quality',str(level),'--uastc-rdo','--uastc-rdo-l',str(loss),'--uastc-rdo-m','--zstd','13']
        if mode=='basis-lz':
            base+=['--clevel','2','--qlevel','243']
        subprocess.run(base+[src,temp],check=True)
        subprocess.run([tool,'validate',temp],check=True)
        temp.replace(dest)
        print(name,len(b),dest.stat().st_size,round(time.monotonic()-start,3),hashlib.sha256(dest.read_bytes()).hexdigest(),flush=True)

if __name__=='__main__':
    cmd=sys.argv[1] if len(sys.argv)>1 else shutil.which('ktx')
    dest=Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'assets/ktx'
    names=sys.argv[3:]
    for k,v in maps():
        if names and k not in names:continue
        if not names and (dest/(k+'.ktx2')).exists():continue
        if 'disp' in k or 'rough' in k or 'arm' in k:continue
        normal='nor' in k
        factor=.87 if normal else 1.127
        encode_bytes(cmd,k,v,dest,factor,1)
