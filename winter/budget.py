"""冷启动与回放的资源审计。通过 WebGL 公开接口统计真实分配，按程序、视图和材质列出 GPU 提交。"""
from pathlib import Path
from labkit import offline,profile
import sys,json
def activate(s):
  i=s.index('const scene = new T.Scene(),')
  j=s.index('scene.fog = new T.Fog(',i)
  header=r'''
{
 const gl=renderer.getContext(),start=performance.now(),raw=new Map(),pool=new Map(),maps=new Map(),assets={};
 const B=window.workload={start,pt:[],ms:[],files:[],items:{},programs:[],sizes:{},session:[],draw:[],cold:[]};
 let buffer=null,texture=null,peak=0,bytes=0,gTextures=0,maxTexture=0,transmitted=0;
 const Mark=(title)=>{B.pt.push([title,performance.now()-start,bytes,gTextures])};
 const MB=1<<20;
 const record=(store,id,size)=>{let inc=size-(store.get(id)||0);store.set(id,size);return inc};
 for(const key of ['bindBuffer','bufferData','bufferSubData','deleteBuffer','bindTexture','texStorage2D','texStorage3D','texImage2D','texSubImage2D','deleteTexture','renderbufferStorage','renderbufferStorageMultisample','getProgramInfoLog','shaderSource','linkProgram']){
   const orig=gl[key];
   if(!orig)continue;
   gl[key]=function(...q){
    let t=performance.now(),out=orig.apply(gl,q),dt=performance.now()-t;
    if(dt>14)B.ms.push([key,t-start,dt]);
    if(key==='bindBuffer')buffer=q[1];
    if(key==='bufferSubData')transmitted+=q.length>=5?q[4]*q[2].BYTES_PER_ELEMENT:q[2].byteLength;
    if(key==='bufferData'&&buffer){
     let size=q[1].byteLength||q[1]||0;
     bytes+=record(pool,buffer,size);
     if(peak<bytes)peak=bytes;
    }
    if(key==='deleteBuffer'){bytes-=pool.get(q[0])||0;pool.delete(q[0])}
    if(key==='bindTexture')texture=q[1];
    if(key==='deleteTexture'){gTextures-=maps.get(q[0])?.memory||0;maps.delete(q[0])}
    if(key==='texStorage2D'||key==='texStorage3D'){
     let [target,lv,type,w,h,z]=q,dim=target===gl.TEXTURE_CUBE_MAP?6:(z||1);
     let bpp=type===gl.RGBA16F?8:type===gl.RGBA32F?16:type===gl.R8?1:type===gl.RG8||type===gl.DEPTH_COMPONENT16?2:type===gl.RGB8?3:4;
     let size=0;
     // ASTC 4×4 和 BC7 都是每块 16 字节，小于一块的最后几级仍占一整块。
     let block=(type===0x93b0||type===0x8e8c||type===0x8e8d);
     for(let i=0;i<lv;i++){
       let a=Math.max(1,w>>i),b=Math.max(1,h>>i);
       size+=dim*(block?16*Math.ceil(a/4)*Math.ceil(b/4):bpp*a*b);
     }
     if(block)bpp=1;
     gTextures+=size-(maps.get(texture)?.memory||0);
     maxTexture=Math.max(gTextures,maxTexture);
     maps.set(texture,{memory:size,dim,w,h,lv,type,bpp});
    }
    if(key.startsWith('renderbufferStorage'))B.session.push([key,...q]);
    return out;
   }
 }
 let art=new Map(),N=new Map(),stage='',C=0,data=new Map(),arrays=new Map(),statics=new Map();
 const setName=(o,n)=>{if(o!==null&&typeof o==='object'){N.set(o,n);if(o.isMesh&&!N.has(o.material))N.set(o.material,n+'M');if(o.value?.isTexture)N.set(o.value,n)}};
 function identify(labels){
   for(let n of labels){try{setName(eval(n),n)}catch{}}
   for(let collection of ['texset','pavements','denUniform']){try{for(let [n,t] of Object.entries(eval(collection)))setName(t,n)}catch{}}
   for(let m of scene.children)if(m.isLight)B.files.push([m.type,m.name,m.intensity]);
 }
 const render=renderer.render,dr=renderer.renderBufferDirect;
 const short=o=>N.get(o)||o?.name||o?.type+'-'+o?.id;
 renderer.render=function(s,c){
    let prev=stage;stage=short(s)+'/'+short(c);let t0=performance.now();
    let result=render.apply(this,arguments);
    if(!window.activated)B.cold.push([stage,t0-start,performance.now()-t0]);
    stage=prev;return result;
 };
 renderer.renderBufferDirect=function(ca,s,geo,m,o){
   let tri=renderer.info.render.triangles;
   let a=dr.apply(this,arguments);
   let pr=renderer.properties.get(m).currentProgram;
   if(!pr)return a;
   let key=pr.id;
   let resident=g=>g?.data?.array||g?.array;
   if(!statics.has(geo)){
     let desc=[short(m),short(geo),short(o),{}];
     statics.set(geo,desc);
     for(let [k,g] of Object.entries({...geo.attributes,index:geo.index,instanceMatrix:o.instanceMatrix,instanceColor:o.instanceColor})){
       let a=resident(g);
       if(a&&!arrays.has(a)){
          arrays.set(a,k);desc[3][k]=a.byteLength;
       }
     }
   }
   if(!art.has(key))art.set(key,{u:new Map(),tri:0,calls:0,program:pr});
   let z=art.get(key);
   z.tri+=renderer.info.render.triangles-tri;
   z.calls++;
   if(!z.u.has(m)){
    let p=o;
    while(p.parent&&!p.name&&!N.has(p))p=p.parent;
    z.u.set(m,[short(m),short(o),short(p),m.type,m.customProgramCacheKey().slice(0,75)]);
   }
   return a;
 };
 B.examine=()=>{
  let alias=new Map();
  for(let s of [scene,den,haloScene,veilScene,lensScene,figurePass,cutPass]){
   s.traverse(o=>{
    if(!o.material)return;
    let add=(id,u)=>{
     if(!u?.isTexture)return;
     let gpu=renderer.properties.get(u).__webglTexture;
     if(gpu&&maps.has(gpu)&&!alias.has(gpu))alias.set(gpu,[N.get(u)||id,short(o.material)]);
    };
    let m=o.material;
    for(let [id,val] of Object.entries(m))add(id,val);
    for(let [id,val] of Object.entries(m.uniforms||{}))add(id,val?.value);
   });
  }
  for(let [obj,id] of N)if(obj.isTexture){
    let gpu=renderer.properties.get(obj).__webglTexture;
    if(gpu&&maps.has(gpu)&&!alias.has(gpu))alias.set(gpu,[id,'named']);
  }
  B.sizes=[bytes,peak,gTextures,maxTexture,transmitted,performance.memory.usedJSHeapSize];
  B.vertices=Array.from(statics.values(),z=>[Object.values(z[3]).reduce((a,b)=>a+b,0),...z]).sort((a,b)=>b[0]-a[0]);
  B.items=Array.from(maps.entries(),([g,o])=>[alias.get(g)?.join('/')||null,o]).sort((a,b)=>b[1].memory-a[1].memory);
  B.programs=[];
  let byText=new Map();
  for(let pr of renderer.info.programs){
    let c=art.get(pr.id),v=gl.getShaderSource(pr.vertexShader),f=gl.getShaderSource(pr.fragmentShader);
    let src=String(v)+'/'+String(f);
    if(!byText.has(src))byText.set(src,pr.id);
    B.programs.push({id:pr.id,label:pr.name,used:pr.usedTimes,key:pr.cacheKey.slice(0,109),group:byText.get(src),size:src.length,drawn:c?.calls||0,tri:c?.tri||0,list:c?Array.from(c.u.values()).slice(0,5):[]});
  }
  B.end=performance.now()-start;
  return JSON.stringify(B);
 };
 B.identify=identify;B.note=Mark;
}
'''
  s=s[:j]+header+s[j:]
  import re
  names=sorted(set(re.findall(r'^(?:(?:const|let|var) |  )\s*(\w+)\s*=',s[j:],re.M)))
  names=[n for n in names if n.isidentifier() and n not in ['window','event','location','document','top']]
  s=s.replace('Promise.all(readyImages).then(async()=>{','''window.workload.identify('''+json.dumps(names)+''');window.workload.note('jsReady');
Promise.all(readyImages).then(async()=>{window.workload.note('images');''')
  s=s.replace(' await warmWinter();'," window.workload.note('beforeWarm');await warmWinter();window.workload.note('afterWarm');")
  s=s.replace('draw(0);winterReady=true;',"""draw(0);winterReady=true;window.workload.note("draw");window.activated=true;""")
  return s
if __name__=='__main__':
    f,out=sys.argv[1:3];out=Path(out);out.mkdir(exist_ok=True,parents=True)
    width,height=sys.argv[3:5]
    with offline(f,int(width),int(height),before=activate) as p:
        first=json.loads(p.evaluate('()=>window.workload.examine()'))
        (out/'initial.json').write_text(json.dumps(first,indent=1))
        print('首次显示',first['pt'],first['sizes'],len(first['programs']),flush=True)
        profile(p,f,out,sys.argv[5].split(';'),int(sys.argv[6]) if len(sys.argv)>6 else 1)
        last=json.loads(p.evaluate('()=>window.workload.examine()'))
        (out/'loaded.json').write_text(json.dumps(last,indent=1))
        print('巡检后',last['sizes'],len(last['programs']),flush=True)
