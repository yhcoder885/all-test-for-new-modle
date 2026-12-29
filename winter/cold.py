"""冷启动测量。每个阶段保留调用者 CPU 时间，并统计首次材质切换在驱动中的代价。插桩有开销，勿作帧率。"""
from labkit import offline
from pathlib import Path
import sys,json
f,out=sys.argv[1:3];out=Path(out);out.mkdir(exist_ok=True,parents=True)
def stats(code):
    i=code.index('Promise.all(readyImages).then(')
    return code[:i]+r'''
{
 const stats=window.therm={clock:performance.now(),passes:[],gl:[],tasks:[],recent:[],names:[],textures:[],firstImg:0};
 const mark=(n)=>stats.tasks.push([n,performance.now()]);
 const nm=new Map(),p=performance;
 for(let name of ['cam','reflected','reflectionCamera','den','scene','haloScene','veilScene','lensScene','figurePass','sky','world','tree','snowRoad','shoreBody','lake','glass','woodLit','castMetal','masonry','snowSkin','needles','craftMaterial','lit','sun','roomMaterial','train','station','sleigh','baseGroup','glazing']){
   try{let e=eval(name);nm.set(e,name);if(e.material){nm.set(e.material,name)}}catch{}
 }
 const label=o=>nm.get(o)||o?.name||o?.type+o?.id;
 const gl=renderer.getContext(),old=renderer.render,dr=renderer.renderBufferDirect,glLabels=new Map();
 let now=null,pass=null,id=0;
 const timers={};
 for(let k of ['shaderSource','compileShader','linkProgram','useProgram','getShaderInfoLog','getProgramInfoLog','getProgramParameter','getUniformLocation','bufferData','bufferSubData','drawArrays','drawElements','drawElementsInstanced','drawArraysInstanced','generateMipmap','texImage2D','texSubImage2D','texStorage2D','uniformMatrix4fv','checkFramebufferStatus','getActiveUniform']){
  if(!gl[k])continue;
  const orig=gl[k];timers[k]=[0,0];
  gl[k]=function(...a){
   let start=p.now();let v=orig.apply(gl,a);let ms=p.now()-start;let t=timers[k];t[0]++;t[1]+=ms;
   if(k==='useProgram'&&a[0]&&!glLabels.has(a[0])){glLabels.set(a[0],++id);stats.names.push([id,now]);}
   if(ms>22)stats.gl.push([k,ms,now,pass?.name]);
   if(k==='texImage2D'||k==='texSubImage2D'){
     let src=a.at(-1);if(src&&src.width)stats.textures.push([src.width,src.height,now,ms]);
   }
   return v;
  }
 }
 stats.glcost=timers;
 renderer.render=function(s,c){
   let parent=pass;pass={name:label(s)+'/'+label(c),start:p.now(),calls:0};
   stats.passes.push(pass);let ret=old.apply(this,arguments);pass.end=p.now();pass=parent;return ret;
 };
 renderer.renderBufferDirect=function(ca,sc,geo,m,obj){
   let start=p.now();now=label(m)+'/'+label(obj?.parent);if(pass)pass.calls++;
   let ret=dr.apply(this,arguments),ms=p.now()-start;
   if(ms>32)stats.recent.push([now,ms,pass?.name,start]);
   now=null;return ret;
 };
 for(const name of ['draw','captureRoom','chooseGround','updateWicks','chooseCraft','clipScene','reflectGlass','reflectPond','animate','animatePeople','projectShadows','traceEdges','composite','updateFirs','earlierSteps','rasterTracks','roomAnimation']){
   try{
    const f=eval(name);if(typeof f!=='function')continue;
    const wrap=(...a)=>{let start=p.now(),r=f(...a);stats.tasks.push([name,start,p.now()-start]);return r};
    eval(name+'=wrap');
   }catch{}
 }
 Promise.all(readyImages).then(()=>{stats.firstImg=p.now();setTimeout(()=>{stats.glEnd=p.now()},1)});
}
'''+code[i:]
with offline(f,int(sys.argv[3]) if len(sys.argv)>3 else 704,int(sys.argv[4]) if len(sys.argv)>4 else 396,before=stats) as pg:
    stats=pg.evaluate('()=>{window.therm.clockEnd=performance.now();window.therm.heap=performance.memory.usedJSHeapSize;return window.therm}')
    (out/'diag.json').write_text(json.dumps(stats))
    for key in ('clock','clockEnd','firstImg','glEnd','heap'):print(key,stats.get(key))
    for key in ('tasks','names','passes'):print(key,stats[key])
    for key in ('gl','recent'):print(key,sorted(stats[key],key=lambda a:-a[1])[:18])
    print(stats['glcost'])
    if len(sys.argv)>5:
        from labkit import profile
        profile(pg,f,out,sys.argv[5].split(';'),1)
