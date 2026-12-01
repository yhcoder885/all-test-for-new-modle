"""Losslessly transport exact Blender and GLB assets as bounded review parts.
gzip stdlib only. Never substitutes a lower fidelity model.
"""
from pathlib import Path
import argparse,gzip,hashlib,json,os,shutil,tempfile
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def info(p):
    return {'size':p.stat().st_size,'sha256':digest(p)}
def matches(p,s):
    if not p.is_file() or info(p)!={'size':s['size'],'sha256':s['sha256']}:
        raise ValueError(f'Size or SHA256 mismatch for {p.name}')
def pack(paths,dest,m):
    if dest.exists():raise FileExistsError('Use a new transport directory')
    dest.mkdir(parents=True)
    ledger={'format':'stdlib gzip directly split at exact byte boundaries','part_max_bytes':m,'assets':{}}
    for p in paths:
        if p.name in ledger['assets']:raise ValueError('duplicate canonical filename')
        tmp=dest/(p.name+'.tmp.gz')
        before=info(p)
        with p.open('rb') as f,tmp.open('wb') as z,gzip.GzipFile(filename='',mode='wb',fileobj=z,mtime=0,compresslevel=9)as g:
            shutil.copyfileobj(f,g)
        if info(p)!=before:raise ValueError(f'Input changed while archiving {p.name}')
        entry={**before,'gzip':info(tmp),'parts':[]}
        with tmp.open('rb') as f:
            for i,chunk in enumerate(iter(lambda:f.read(m),b''),1):
                dst=dest/f'{p.name}.gz.part{i:03d}'
                dst.write_bytes(chunk);entry['parts'].append({'file':dst.name,**info(dst)})
        tmp.unlink()
        ledger['assets'][p.name]=entry
    (dest/'manifest.json').write_text(json.dumps(ledger,indent=2)+'\n')
    print('Packed',[(k,v['size'],v['gzip']['size'],len(v['parts']))for k,v in ledger['assets'].items()],flush=True)
def unpack(d,dst):
    idx=json.loads((d/'manifest.json').read_text())
    dst.mkdir(exist_ok=True,parents=True)
    for k,s in idx['assets'].items():
        if Path(k).name!=k:raise ValueError('Unsafe canonical name in manifest')
        q=dst/k
        if q.exists():raise FileExistsError(q)
        with tempfile.TemporaryDirectory(dir=dst,prefix='.suzu-recover-')as tp:
            tmp=Path(tp);z=tmp/'packed.gz';out=tmp/k
            with z.open('wb') as fh:
                for item in s['parts']:
                    n=item['file'];r=d/n
                    if Path(n).name!=n:raise ValueError('Unsafe transport file name')
                    if r.stat().st_size>idx['part_max_bytes']:raise ValueError('Oversized part')
                    matches(r,item)
                    with r.open('rb') as part:shutil.copyfileobj(part,fh)
            matches(z,s['gzip'])
            with gzip.open(z,'rb')as f,out.open('wb') as g:shutil.copyfileobj(f,g)
            matches(out,s);os.replace(out,q)
        print('Recovered',q.name,s['sha256'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest='mode',required=True)
    e=sub.add_parser('pack');e.add_argument('--out',required=True,type=Path)
    e.add_argument('assets',nargs='+',type=Path);e.add_argument('--max-bytes',default=8_000_000,type=int)
    e=sub.add_parser('restore');e.add_argument('--parts',required=True,type=Path)
    e.add_argument('--out',required=True,type=Path)
    a=p.parse_args()
    if a.mode=='pack':
        if a.max_bytes<1024:raise ValueError('part too small')
        pack(a.assets,a.out,a.max_bytes)
    else:unpack(a.parts,a.out)
