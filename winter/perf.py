"""单项材质和渲染通道定位。在同一路径中热身，再在相邻材质之间同步，勿把时间当成交付帧率。"""
from labkit import offline,code_for
from pathlib import Path
import sys,json,time,os
f,out=sys.argv[1:3]
dest=Path(out);dest.mkdir(exist_ok=True,parents=True)
seq=sys.argv[3].split(';') if len(sys.argv)>3 else ['intro','f13.2','f17.41','f22.53','f41.98','0,1.59,6,0,.78,2.5,65']
with offline(f,int(os.getenv('W','704')),int(os.getenv('H','396'))) as pg:
 pg.evaluate('''()=>{
 let gl=renderer.getContext(),info=renderer.info,old=renderer.render,dr=renderer.renderBufferDirect;
 info.autoReset=false;
 let labels=new Map();for(let name of ['cam','reflected','reflectionCamera','den','scene','haloScene','veilScene','lensScene','figurePass','sky','world','tree','winDir','leafMesh','treeWire','lampTime','lit','snowSkin','woodLit','castMetal','masonry','sandstone','spruceShade','tuft','treeWire','glacier','castMetal','roomMaterial','personMat','enginePaint','coachCore','carriagePanel','railPaint','crushedRock','stripedCotton','needles','glazing','glowM','frostWind','glows','rimeSnow','trackTex','railMetal','sun','snowRoad','treeLight','glow','foggy','lensScene','ground','lake','train','foliage','fireworks','pineFoot','frost','gradeUniform','flame','fir','iceBoard','sleigh','flake','hotMug','smoke','glass','box','ball','roundStock','cyl','shard','flute','pineFoot','rivet','woolWrap']){
  try{let e=eval(name);labels.set(e,name);if(e.material)labels.set(e.material,name)}catch{}
 }
 let stats=window.__meter={active:false,labels,all:[],rows:[]};
 let buf=new Uint8Array(4),fb=new Float32Array(4),hb=new Uint16Array(4);
 let t,key,last,mat;
 function sync(){
  let type=gl.getParameter(gl.IMPLEMENTATION_COLOR_READ_TYPE),format=gl.getParameter(gl.IMPLEMENTATION_COLOR_READ_FORMAT);
  gl.readPixels(0,0,1,1,format,type,type===gl.UNSIGNED_BYTE?buf:type===gl.FLOAT?fb:hb);
 }
 function finish(){
  if(!last)return;
  sync();let now=performance.now();
  last.ms+=now-t;t=now;
  last.tris+=info.render.triangles-last.start;
  last=null;
 }
 renderer.render=function(sc,ca){
  if(!stats.active)return old.apply(this,arguments);
  let pass=(labels.get(sc)||sc.name||sc.id)+'/'+(labels.get(ca)||ca.id);
  key=pass;sync();t=performance.now();
  let rec={pass,ms:t,calls:info.render.calls,tris:info.render.triangles,mat:{}};
  stats.rows.push(rec);mat=rec.mat;
  old.apply(this,arguments);
  if(stats.byMat)finish();
  sync();rec.ms=performance.now()-rec.ms;
  rec.calls=info.render.calls-rec.calls;rec.tris=info.render.triangles-rec.tris;
 };
 stats.sync=sync;
 renderer.renderBufferDirect=function(ca,sc,g,m,obj){
  if(!stats.active||!stats.byMat)return dr.apply(this,arguments);
  let id=labels.get(m)||m.name||m.type+m.id;
  if(last&&last.id!==id) finish();
  if(!last){
   if(!mat[id])mat[id]={id,ms:0,calls:0,stalls:0,tris:0,program:m.type,geo:labels.get(g)||g.type+g.id,host:labels.get(obj.parent)||obj.parent?.name||obj.parent?.id,frag:(m.fragmentShader||'').slice(0,80)};
   last=mat[id];
   last.start=info.render.triangles;last.stalls++;
  }
  ++last.calls;
  dr.apply(this,arguments)
 };
 }''')
 all=[]
 for q in seq:
  data=pg.evaluate('''code=>{
    const m=window.__meter,res=[];
    for(let i=0;i<4;i++){
     m.active=i!==0;m.byMat=i===3;m.rows=[];renderer.info.reset();
     let start=performance.now();eval(code);m.sync();
     res.push({ms:performance.now()-start,pass:m.rows,heap:performance.memory.usedJSHeapSize});
    }
    return res
  }''',code_for(q))
  print('%s total '%q,[round(a['ms']) for a in data],flush=True)
  for p in data[-1]['pass']:
   print(p['pass'], round(p['ms']),p['calls'],' | '.join('%s %d/%d'%(a['id'],round(a['ms']),a['stalls']) for a in sorted(p['mat'].values(),key=lambda a:-a['ms'])[:12]),flush=True)
  all.append([q,data]);(dest/'perf.json').write_text(json.dumps(all))
