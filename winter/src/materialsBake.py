"""离线烘焙六家店的室内遮挡。运行 python winter/src/materialsBake.py 临时目录。
需要 Python 的 numpy、Pillow、Scipy，Node.js、Embree 4 开发包及 C++17 编译器。
"""
import json,subprocess,sys,os,struct
from pathlib import Path
from math import ceil
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
src=Path(__file__).resolve().parent
root=src.parent
sys.path.insert(0,str(root))
from build import join
W=1536
def export(tmp):
    s=join()
    js=s[s.index('// 世界坐标'):s.index('// 远近两层雪与暖白蒸汽')].replace('/*omitted*/','const texfiles={};',1)
    def before(anchor,block):
        nonlocal js
        assert js.count(anchor)==1,anchor
        js=js.replace(anchor,block+'\n'+anchor)
    before("  const pos = [],\n    norm = [],\n    dye = [],","  const plates=[];")
    before('    const ii = geo.index?.array;',"""
    if(geo===box)for(let f=0;f<6;f++)plates.push([base+f*4,4,0]);
    if(geo.type==="CircleGeometry"&&geo.parameters.radius>.5)plates.push([base,p.count,1]);
    if(type===31&&geo.type==="PlaneGeometry")plates.push([base,p.count,2]);
    """)
    before('  rooms.push(room);',"""
    if(!level&&shop){
      const out=process.argv[2]+"/"+shop;
      fs.writeFileSync(out+".meta",JSON.stringify({ax,w,top,plates}));
      const write=(file,a)=>fs.writeFileSync(out+"."+file,Buffer.from(new Float32Array(a).buffer));
      write("index",idx);write("pos",pos);write("normal",norm);write("style",kind);
      console.log(shop,ax,w,pos.length/3,idx.length/3,plates.length);
    }
    """)
    stub=(root/'bake/stub.cjs').read_text().replace('THREE_PATH',str(root/'assets/three.min.js'))
    subprocess.run(['node','--max-old-space-size=2500','-',str(tmp)],input=(stub+'\n'+js).encode(),check=True)
def collect(tmp):
    rooms={}
    sequence=0
    charts=[]
    for name in ('CAFÉ','BAKERY','TOYS','POST','NOËL','FLORA'):
        read=lambda suffix:np.fromfile(tmp/(name+'.'+suffix),np.float32)
        meta=json.loads((tmp/(name+'.meta')).read_text())
        p,n=read('pos').reshape(-1,3),read('normal').reshape(-1,3)
        typ=read('style').astype(np.int32)
        idx=read('index').reshape(-1,3).astype(np.uint32)
        idx=idx[~np.isin(typ[idx[:,0]],[2,6,11,31])]
        r=rooms[name]=dict(ax=meta['ax'],p=p,n=n,idx=idx,start=sequence,charts=[])
        sequence+=len(p)
        for i,count,k in meta['plates']:
            a=p[i:i+count]
            x,y,z=a.mean(axis=0);nx,ny,nz=n[i]
            if k==0:
                w=np.linalg.norm(a[1]-a[0]);h=np.linalg.norm(a[2]-a[0])
                if w*h<(.012 if z>.58 else .068) or min(w,h)<.047:continue
                # 平台下侧见于低机位，但地板和天花板外法向不可见。
                if y<.025 or y>meta['top']-.035:continue
                if nz<-.98 and z>1.3:continue
                if ny>.79 and z>1.1 and y>.8 and y<1.68:
                    if .955<y<1.04:continue
                    density=144 if name in ('POST','BAKERY') else 87
                elif y<.18 or y>2.55:density=15
                elif z>1.225:density=42 if min(w,h)>.09 else 29
                elif z>.35:density=28
                elif z<-.8:density=18
                else:density=13
            elif k==1:w,h,density=1.026,1.026,244
            else:w,h,density=abs(a[22,0]-a[0,0]),.902,164
            width,height=ceil(w*density)+1,ceil(h*density)+1
            chart=[i,count,k,0,0,width,height]
            r['charts'].append(chart);charts.append(chart)
    # 第一批行按顶点顺序存接触影，余下按矩形高度排序排紧。
    x,y,row=0,ceil(sequence/W),0
    for c in sorted(charts,key=lambda a:-a[-1]):
        i,count,k,_,_,w,h=c
        if x+w+2>W:x=0;y+=row;row=0
        c[3]=x+1;c[4]=y+1
        x+=w+2;row=max(row,h+2)
    height=ceil((y+row)/16)*16
    print('charts',len(charts),sequence,'atlas',W,height,'shaded',sum(c[-1]*c[-2] for c in charts)+sequence,flush=True)
    return rooms,height
cloth=np.array([0,.692,.759,.791,.818,.854,.881,.934,1])
def shaded(r):
    p,n=r['p'],r['n']
    keep=np.ones(len(p),bool)
    iq=[];samples=[]
    for i,count,k,x,y,w,h in r['charts']:
        keep[i:i+count]=False
        v,u=np.mgrid[0:h,0:w].reshape(2,-1)
        at=(y+v)*W+x+u
        u=.002+.996*u/(w-1);v=.002+.996*v/(h-1)
        if k==0:
            a,b=p[i+1]-p[i],p[i+2]-p[i]
            pt=p[i]+u[:,None]*a+v[:,None]*b
            normal=np.broadcast_to(n[i],pt.shape)
        elif k==1:
            mid=p[i];pt=np.array([mid[0]+(u-.5)*1.026,0*u+mid[1],mid[2]+(v-.5)*1.026]).T
            normal=np.broadcast_to(n[i],pt.shape)
        else:
            u*=22;v=np.interp(v,cloth,np.arange(9,dtype=float))
            base=i+np.int32(v)*23+np.int32(u)
            u=(u-np.floor(u))[:,None];v=(v-np.floor(v))[:,None]
            def interp(a):
                return (a[base]*(1-u)+a[base+1]*u)*(1-v)+(a[base+23]*(1-u)+a[base+24]*u)*v
            pt,normal=interp(p),interp(n)
        iq.append(at);samples.append(np.c_[pt,normal])
    iq.append(np.flatnonzero(keep)+r['start'])
    samples.append(np.c_[p[keep],n[keep]])
    return np.concatenate(iq),np.concatenate(samples).astype(np.float32)
def bake(tmp,rooms,h):
    header=os.environ.get("EMBREE_INCLUDE","/usr/include")
    subprocess.run(['g++','-O3','-fopenmp','-std=c++17','-I'+header,str(src/'materialsBake.cpp'),'-Wl,-l:libembree4.so.4','-lz','-o',str(tmp/'trace')],check=True)
    pixels=np.zeros((h*W,3),np.float32)
    uv={'width':W,'height':h,'cloth':cloth.tolist(),'shops':{}}
    for name,r in rooms.items():
        offsets,queries=shaded(r)
        with (tmp/'query').open('wb') as f:
            f.write(struct.pack('<IIIf',len(r['p']),len(r['idx']),len(queries),r['ax']))
            r['p'].tofile(f);r['idx'].tofile(f);queries.tofile(f)
        subprocess.run([str(tmp/'trace'),str(tmp/'query'),str(tmp/'answer')],check=True)
        pixels[offsets]=np.fromfile(tmp/'answer',np.float32).reshape(-1,3)
        uv['shops'][name]=[r['start'],len(r['p']),r['charts']]
        print(name,len(queries),'samples',flush=True)
    pixels=pixels.reshape(h,W,3)
    for r in rooms.values():
        for _,_,_,x,y,w,h in r['charts']:
            patch=gaussian_filter(pixels[y:y+h,x:x+w],(.565,.565,0))
            pixels[y-1:y+h+1,x-1:x+w+1]=np.pad(patch,((1,1),(1,1),(0,0)),mode='edge')
    colors=np.array([46.,31.,29.])
    quant=np.uint8(np.rint(np.rint(pixels.clip(0.,1.)*colors)*(255./colors)))
    Image.fromarray(quant).save(tmp/'materialsRelief.png',compress_level=9)
    (tmp/'materialsCharts.json').write_text(json.dumps(uv,ensure_ascii=False,separators=(',',':')))
    print('png bytes',(tmp/'materialsRelief.png').stat().st_size,flush=True)
if __name__=='__main__':
    tmp=Path(sys.argv[1]).resolve();tmp.mkdir(exist_ok=True,parents=True)
    if '--reuse' not in sys.argv:export(tmp)
    data,h=collect(tmp)
    if '--layout' not in sys.argv:bake(tmp,data,h)
