"""Read the compact GLBs independently. A changed channel outside R36 is a failure."""
import argparse
import hashlib
import json
import mmap
import re
import struct
import numpy as np
from pathlib import Path

T = {5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}
W = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
R36=re.compile(r'J_Sec_Hair[12]_0[5-8]')
OLD='7c6e484e5c78afb5743b653b0b1917b51e3a7a92caf356688e82c0c579ae900a'
class Model:
    def __init__(self,path):
        self.path=path
        with path.open('rb') as f:self.m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
        magic,ver,total,J,jt=struct.unpack_from('<4sIIII',self.m)
        assert (magic,ver,total,jt)==(b'glTF',2,len(self.m),0x4e4f534a)
        self.j=json.loads(self.m[20:20+J]); self.bin=28+J
    def values(self,i):
        a=self.j['accessors'][i]
        dt=np.dtype(T[a['componentType']]);width=W[a['type']]
        shape=(a['count'],width)
        if 'bufferView' not in a:
            data=np.zeros(shape,dtype=dt)
        else:
            v=self.j['bufferViews'][a['bufferView']]
            assert v.get('buffer',0)==0
            data=np.ndarray(shape,dtype=dt,buffer=self.m,offset=self.bin+v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',dt.itemsize*width),dt.itemsize))
        if 'sparse' in a:
            sp=a['sparse'];n=sp['count'];ix=sp['indices'];v=sp['values']
            ii=np.frombuffer(self.block(ix['bufferView']),dtype=T[ix['componentType']],count=n,offset=ix.get('byteOffset',0))
            vv=np.frombuffer(self.block(v['bufferView']),dtype=dt,count=n*width,offset=v.get('byteOffset',0)).reshape(n,width)
            data=data.copy();data[ii]=vv
        return data
    def block(self,i):
        v=self.j['bufferViews'][i]
        start=self.bin+v.get('byteOffset',0)
        return self.m[start:start+v['byteLength']]
    def accessor(self,i):
        a=self.j['accessors'][i]
        return (bool(a.get('normalized',False)),self.values(i))
    def frames(self,a):
        result={}
        for ch in a['channels']:
            t=ch['target'];key=(t['node'],t['path']);s=a['samplers'][ch['sampler']]
            assert key not in result
            result[key]=(s.get('interpolation','LINEAR'),*self.accessor(s['input']),*self.accessor(s['output']))
        return result
    def angle(self, node, rotations):
        if rotations is None:return 0.
        rest=np.asarray(self.j['nodes'][node].get('rotation',[0,0,0,1]),dtype=float)
        q=rotations.astype(float)
        dots=(q@rest)/np.linalg.norm(q,axis=1)/np.linalg.norm(rest)
        return float(np.rad2deg(2*np.arccos(np.clip(np.abs(dots),0,1))).max())

def hexdigest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def array_equal(x,y):return x.dtype==y.dtype and x.shape==y.shape and x.tobytes()==y.tobytes()
def equal(a,b):return a[:2]==b[:2] and a[3]==b[3] and array_equal(a[2],b[2]) and array_equal(a[4],b[4])
def same_accessor(a,i,b,j):
    p,x=a.accessor(i);q,y=b.accessor(j)
    return p==q and array_equal(x,y)
def check_mesh(a,b):
    assert len(a.j['meshes'])==len(b.j['meshes'])
    for x,y in zip(a.j['meshes'],b.j['meshes']):
        assert {k:v for k,v in x.items() if k!='primitives'}=={k:v for k,v in y.items() if k!='primitives'}
        assert len(x['primitives'])==len(y['primitives'])
        for xx,yy in zip(x['primitives'],y['primitives']):
            assert {k:v for k,v in xx.items() if k not in ('attributes','indices','targets')}=={k:v for k,v in yy.items() if k not in ('attributes','indices','targets')}
            assert same_accessor(a,xx['indices'],b,yy['indices'])
            pairs=[(xx['attributes'],yy['attributes']),*zip(xx.get('targets',[]),yy.get('targets',[]))]
            assert len(xx.get('targets',[]))==len(yy.get('targets',[]))
            for l,r in pairs:
                assert set(l)==set(r) and all(same_accessor(a,l[key],b,r[key]) for key in l)


def main():
    p=argparse.ArgumentParser();p.add_argument('old',type=Path);p.add_argument('new',type=Path,nargs='?');p.add_argument('--out',type=Path);args=p.parse_args()
    assert hexdigest(args.old)==OLD
    a=Model(args.old);b=Model(args.new) if args.new else None
    nodes={i:n['name'] for i,n in enumerate(a.j['nodes']) if R36.fullmatch(n.get('name',''))}
    assert len(nodes)==8
    par={i:n.get('name') for n in a.j['nodes'] for i in n.get('children',[])}
    assert all(par[i]==('J_Bip_C_Spine' if 'Hair1' in name else name.replace('Hair2','Hair1')) for i,name in nodes.items())
    output={'old':OLD,'new':hexdigest(args.new) if b else None,'hem_nodes':list(nodes.values()),'animations':{}}
    if b:
        assert list(a.j['extensions']['SUZU_physical_surface_cache']['frames'])==list(b.j['extensions']['SUZU_physical_surface_cache']['frames'])
        x,y=[k.j['extensions']['SUZU_physical_surface_cache'] for k in [a,b]]
        assert x['sha256']==y['sha256'] and x['frames']==y['frames'] and x['mesh']==y['mesh']
        for m,meta in [(a,x),(b,y)]:
            data=m.block(meta['bufferView'])[:meta['byteLength']]
            assert hashlib.sha256(data).hexdigest()==x['sha256']
        assert a.j['nodes']==b.j['nodes']
        for key in ('materials','textures','samplers','scenes'):
            assert a.j.get(key)==b.j.get(key),key
        for old,new in zip(a.j['images'],b.j['images']):
            assert a.block(old['bufferView'])==b.block(new['bufferView'])
        assert len(a.j['skins'])==len(b.j['skins'])
        for old,new in zip(a.j['skins'],b.j['skins']):
            assert same_accessor(a,old['inverseBindMatrices'],b,new['inverseBindMatrices']) and old['joints']==new['joints']
        check_mesh(a,b)
        output['all_base_material_tex_geometry_skin_atlas_exact']=True
        assert all(a.j['nodes'][i]['name']==b.j['nodes'][i]['name'] for i in nodes)
        assert [x['name'] for x in a.j['animations']]==[x['name'] for x in b.j['animations']]
        assert args.new.stat().st_size<35_000_000
    for j,anim in enumerate(a.j['animations']):
        n=anim['name'];F=a.frames(anim);G=b.frames(b.j['animations'][j]) if b else {}
        changed=[]
        is_dance=n.endswith('Dance_20s')
        if b:
            for key in set(F)|set(G):
                if key in F and key in G and equal(F[key],G[key]):continue
                assert not is_dance and key[0] in nodes and key[1]=='rotation',(n,a.j['nodes'][key[0]].get('name'),key[1])
                changed.append(nodes[key[0]])
        limit=lambda m,data:{label:m.angle(i,data[(i,'rotation')][4] if (i,'rotation') in data else None)for i,label in nodes.items()}
        oldD=limit(a,F)
        newD=limit(b,G) if b else {}
        if b and not is_dance:
            assert max(newD.values())<=15.00005,(n,newD)
        output['animations'][n]={'old_max_deg':max(oldD.values()),'new_max_deg':max(newD.values()) if b else None,'changed_rotations':sorted(changed),'oriented_from_local_bind': True}
    result=json.dumps(output,indent=2)+'\n'
    if args.out:args.out.write_text(result)
    else:print(result,end='')
if __name__=='__main__':main()
