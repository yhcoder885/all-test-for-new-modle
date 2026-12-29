'use strict';
const vertex=`__VERT__`,fragment=`__FRAG__`;
const $=id=>document.getElementById(id),all=sel=>[...document.querySelectorAll(sel)];
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),wrap=a=>(a%360+360)%360;
const rad=Math.PI/180;
// Per-section camera guides and actual mesh ranges. No image substitution.
const SECTION={
 all:{keep:()=>true},
 skull:{keep:g=>g===2,view:[0,1,540,456]},
 hair:{keep:g=>g===3,view:[0,35,433,768]},
 pin:{keep:(g,n)=>g===4&&!n.startsWith('Horn'),view:[156,-31,530,281]},
 horn:{keep:(g,n)=>g===4&&n.startsWith('Horn'),view:[0,22,649,430]},
 limbs:{keep:(g,n)=>g===2||g===5||g===6||g===9||g===4&&n.startsWith('Horn')||g===3&&/^(Crown|Forelock|Fringe|Temple)/.test(n),view:[0,0,373,865]},
 dress:{keep:g=>g>=6&&g<=8,view:[0,-8,209,554]},
 skirt:{keep:g=>g===7,view:[0,0,165,508]},
 shoes:{keep:g=>g===9,view:[0,-30,83,235]},
 wing:{keep:g=>g===10,view:[0,85,320,684]},
 tail:{keep:g=>g===11,view:[146,176,145,585]}
};
const FACE={
 neutral:{},soft:{Smile:.7,'Squint.L':.23,'Squint.R':.16,Blush:.31},
 open:{Smile:.9,Voice:.83,'Squint.L':.54,'Squint.R':.37,Blush:.42,Curious:.29},
 half:{'Blink.R':.52,'Blink.L':.5},
 wink:{'Blink.R':1,'Joy.R':.95,Gaze:.39,Smile:.84,'Squint.L':.28,Curious:.39,Blush:.52},
 joy:{'Blink.R':1,'Blink.L':1,'Joy.R':1,'Joy.L':1,Smile:.87,Voice:.93,Blush:.48},
 curious:{Curious:.86,'Brow lift':.27,Gaze:-.76,Voice:.27},
 close:{'Blink.R':1,'Blink.L':1}
};
function pressed(el,v){if(!el)return;let n=String(v);if(el.getAttribute('aria-pressed')!==n)el.setAttribute('aria-pressed',n)}
let noticeID;
function notice(msg){
 if(!msg){$('msg').hidden=true;return}
 clearTimeout(noticeID);$('msg').textContent=msg;$('msg').hidden=false;
 noticeID=setTimeout(()=>{$('msg').hidden=true},2200);
}
function showFailure(message){
 $('boot').hidden=false;$('orb').hidden=true;
 $('poster').src='data:image/png;base64,'+$('preview').textContent;
 $('poster').hidden=false;$('bootTitle').textContent='请切换到轻量版';
 $('bootText').textContent=message;$('fallback').hidden=false;
}
function savePage(html){
 const a=document.createElement('a'),url=URL.createObjectURL(new Blob([html],{type:'text/html;charset=utf-8'}));
 a.href=url;a.download='Pearl-360.html';document.body.append(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(url),90000);
}
async function decode(){
 if(!window.DecompressionStream)throw new Error('此版本的浏览器无法解压模型。解压离线 ZIP 后打开 light.html 即可环视。');
 const raw=$('asset').textContent;
 let packed;
 if(Uint8Array.fromBase64)packed=Uint8Array.fromBase64(raw);
 else {
  const b=atob(raw);packed=new Uint8Array(b.length);
  for(let i=0;i<b.length;i++)packed[i]=b.charCodeAt(i);
 }
 const bytes=await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 const size=new DataView(bytes).getUint32(0,true);
 const meta=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,4,size)));
 const C={float32:Float32Array,int8:Int8Array,uint8:Uint8Array,int16:Int16Array,uint16:Uint16Array,int32:Int32Array};
 const a={};
 for(const [name,[off,n,typ]] of Object.entries(meta.chunks)){
  const table=a[name]=new C[typ](bytes,4+size+off,n);
  if(name==='triangles'||name==='edges')for(let i=1;i<n;i++)table[i]+=table[i-1];
 }
 return [meta,a];
}
function program(gl){
 function compile(type,source){
  const sh=gl.createShader(type);gl.shaderSource(sh,source);gl.compileShader(sh);
  if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(sh));
  return sh;
 }
 const p=gl.createProgram();
 for(const [type,src] of [[gl.VERTEX_SHADER,vertex],[gl.FRAGMENT_SHADER,fragment]]){
  let sh=compile(type,src);gl.attachShader(p,sh);gl.deleteShader(sh);
 }
 gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
 gl.useProgram(p);return p;
}
function createModel(gl,meta,a,atlas){
 const prog=program(gl),U={};
 for(let name of 'turn lens pivot expression pass deform morph wires skin deltas paint correction postRange'.split(' '))U[name]=gl.getUniformLocation(prog,name);
 const vao=gl.createVertexArray();gl.bindVertexArray(vao);
 function upload(what,data){const b=gl.createBuffer();gl.bindBuffer(what,b);gl.bufferData(what,data,gl.STATIC_DRAW);return b}
 const format=[
  ['position',3,gl.SHORT,false],['normal',4,gl.BYTE,false],['color',4,gl.UNSIGNED_BYTE,false],
  ['uv',2,gl.UNSIGNED_SHORT,true],['effects',4,gl.UNSIGNED_BYTE,true],['joints',4,gl.UNSIGNED_BYTE,false],
  ['weights',4,gl.UNSIGNED_BYTE,true],['morphIndex',1,gl.UNSIGNED_SHORT,false]];
 format.forEach(([key,n,type,normalized],i)=>{
  upload(gl.ARRAY_BUFFER,a[key]);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,type,normalized,0,0);
 });
 const tri=upload(gl.ELEMENT_ARRAY_BUFFER,a.triangles),edges=upload(gl.ELEMENT_ARRAY_BUFFER,a.edges);
 // Merge adjacent index ranges. Whole character remains a single draw per pass.
 for(const section of Object.values(SECTION)){
  section.ranges=[[],[]];section.vertices=0;
  for(const part of meta.parts){
   if(!section.keep(part[7],part[0]))continue;
   section.vertices+=part[2];
   for(let k=0;k<2;k++){
    const list=section.ranges[k],off=part[3+2*k],count=part[4+2*k];
    const last=list[list.length-1];
    if(last&&last[0]+last[1]===off)last[1]+=count;
    else list.push([off,count]);
   }
  }
 }
 function batch(section,edge){
  for(const [off,n] of SECTION[section].ranges[edge]){
   gl.drawElements(edge?gl.LINES:gl.TRIANGLES,n,gl.UNSIGNED_INT,4*off);
  }
 }
 const nb=meta.bones.length,mrows=Math.ceil(meta.mcount/512);
 const pixels=new Float32Array(512*4*mrows);
 function bind(unit,uniform,filter){
  gl.activeTexture(gl.TEXTURE0+unit);const tx=gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D,tx);gl.uniform1i(U[uniform],unit);
  for(let k of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,filter);
  for(let k of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);
 }
 bind(0,'paint',gl.LINEAR);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.SRGB8_ALPHA8,gl.RGBA,gl.UNSIGNED_BYTE,atlas);
 gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);
 bind(1,'skin',gl.NEAREST);gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA32F,2,nb);
 bind(2,'deltas',gl.NEAREST);gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA32F,512,mrows);
 const corr=meta.settle||{base:0,count:0,offsets:[]};
 const crows=Math.max(1,Math.ceil(corr.count/512));
 const changes=a.residual?a.residual.slice():null,post=new Float32Array(crows*512*4);
 bind(3,'correction',gl.NEAREST);gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA32F,512,crows);
 gl.uniform2i(U.postRange,corr.base,corr.count);
 gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.clearColor(0,0,0,0);
 const animation=a.animation.slice(),controls=a.controls.slice(),shape=a.deform.slice();
 let lastFrame=-1,lastMood='none',current=null;
 function pose(frame,mood){
  if(lastFrame===frame&&lastMood===mood)return;
  if(lastFrame!==frame){
   current=animation.subarray((frame-1)*nb*8,frame*nb*8);
   gl.activeTexture(gl.TEXTURE1);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,2,nb,gl.RGBA,gl.FLOAT,current);
   gl.uniform1i(U.deform,1);
   if(changes){
    post.fill(0);
    for(let i=4*corr.offsets[frame-1],end=4*corr.offsets[frame];i<end;i+=4){
     const k=changes[i]*4;
     post[k]=changes[i+1]/128;post[k+1]=changes[i+2]/128;post[k+2]=changes[i+3]/128;
    }
    gl.activeTexture(gl.TEXTURE3);
    gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,512,crows,gl.RGBA,gl.FLOAT,post);
   }
  }
  lastFrame=frame;lastMood=mood;
  const values={};
  meta.faces.forEach((name,i)=>{
   const recorded=controls[(frame-1)*meta.faces.length+i];
   values[name]=mood&&!name.startsWith('Cuff')?(FACE[mood][name]||0):recorded;
  });
  gl.uniform2f(U.expression,values.Blush,values.Gaze);
  const v=values;let off=0,active=false;pixels.fill(0);
  for(const [base,n,label,side] of meta.morphs){
   let b=v['Blink'+side],j=v['Joy'+side],q=v['Squint'+side];
   let weight=v[label];
   if(label.startsWith('Joy.'))weight=b*j;
   if(label.startsWith('Squint.'))weight=q*(1-b);
   if(label==='Glide')weight=4*b*(1-b);
   if(label==='Glide joy')weight=4*b*(1-b)*j;
   if(label==='Cheek roll')weight=4*q*(1-q)*(1-b);
   if(label==='Soft')weight=v.Smile;
   if(label==='Phoneme')weight=v.Voice;
   if(label==='Puzzled')weight=v.Curious;
   if(label==='Lift')weight=Math.max(v['Brow lift'],0);
   if(label==='Down')weight=Math.max(-v['Brow lift'],0);
   if(label.startsWith('Cuff'))weight=v['Cuff'+side];
   if(!Number.isFinite(weight))throw new Error('Unbound shape '+label);
   if(Math.abs(weight)>.00001){
    active=true;let w=weight/512;
    for(let l=0,i=4*base,k=off;l<n;l++,i+=4,k+=3){
     pixels[i]+=w*shape[k];pixels[i+1]+=w*shape[k+1];pixels[i+2]+=w*shape[k+2];
    }
   }
   off+=n*3;
  }
  gl.uniform1i(U.morph,active);
  if(active){
   gl.activeTexture(gl.TEXTURE2);
   gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,512,mrows,gl.RGBA,gl.FLOAT,pixels);
  }
 }
 function draw(s,view){
  const {turn,w,h,scale,ox,oy,y0,z0}=view;
  pose(s.frame,s.face);gl.viewport(0,0,gl.drawingBufferWidth,gl.drawingBufferHeight);
  gl.uniform4fv(U.turn,turn);gl.uniform2f(U.pivot,y0,z0);
  gl.uniform4f(U.lens,2*scale/w,2*scale/h,2*ox/w,-2*oy/h);
  gl.uniform1i(U.wires,s.wire);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,tri);
  gl.uniform1i(U.pass,0);
  batch(s.section,0);
  if(s.wire){
   gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,edges);gl.uniform1i(U.pass,2);
   gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
   batch(s.section,1);gl.disable(gl.BLEND);
  }else{
   gl.uniform1i(U.pass,1);gl.enable(gl.CULL_FACE);gl.cullFace(gl.FRONT);
   batch(s.section,0);gl.disable(gl.CULL_FACE);
  }
  return current;
 }
 return draw;
}
function skeleton(canvas,meta,view,pose,show){
 const {w,h,turn:[c,s,b,d],scale,ox,oy,y0,z0}=view,ctx=canvas.getContext('2d');
 ctx.setTransform(canvas.width/w,0,0,canvas.height/h,0,0);
 ctx.clearRect(0,0,w,h);
 if(!show)return;
 function project(i,p){
  let k=8*i,x=pose[k],y=pose[k+1],z=pose[k+2],q=pose[k+3],u=pose[k+4],v=pose[k+5],m=pose[k+6],n=pose[k+7];
  let [X,Y,Z]=p;
  let hx=y*Z-z*Y+q*X+u,hy=z*X-x*Z+q*Y+v,hz=x*Y-y*X+q*Z+m;
  X+=2*(y*hz-z*hy+q*u-x*n);
  Y+=2*(z*hx-x*hz+q*v-y*n)-y0;
  Z+=2*(x*hy-y*hx+q*m-z*n)-z0;
  const depth=X*s-Y*c;
  return [w/2+ox+scale*(X*c+Y*s),h/2+oy-scale*(b*Z-d*depth),d*Z+b*depth];
 }
 let list=[];
 meta.bones.forEach(([name,a,b,parent,deforms],i)=>{
  if(!deforms)return;
  let col=/^Tail|^Wing/.test(name)?'#9b508b':/^(Hem|Sleeve|Watch|Chatelaine)/.test(name)?'#23877d':/^(Tendril|Lock|Silk)/.test(name)?'#5071c4':'#523a84';
  list.push([project(i,a),project(i,b),col]);
 });
 list.sort((A,B)=>(A[0][2]+A[1][2])-(B[0][2]+B[1][2]));
 ctx.lineJoin='round';ctx.lineCap='round';
 for(const [[x,y],[u,v],col] of list){
  let a=u-x,b=v-y,r=Math.hypot(a,b),thick=Math.min(4.8,Math.max(1.3,r*.09));
  if(r<.6)continue;
  let dx=-b*thick/r,dy=a*thick/r;
  ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x+a*.22+dx,y+b*.22+dy);ctx.lineTo(u,v);
  ctx.lineTo(x+a*.22-dx,y+b*.22-dy);ctx.closePath();
  ctx.fillStyle=col+'ae';ctx.fill();ctx.lineWidth=2.3;ctx.strokeStyle='#ffffffb8';ctx.stroke();
  ctx.strokeStyle=col;ctx.lineWidth=1.13;ctx.stroke();
  ctx.beginPath();ctx.arc(x,y,Math.max(1.3,thick*.69),0,7);ctx.fillStyle='white';ctx.fill();ctx.stroke();
 }
}
function viewer(gl,meta,paint){
 const surface=$('surface'),overlay=$('overlay'),canvas=$('gl'),ref=$('reference');
 const views=all('#views button'),slices=all('#slices button');
 const state={section:'all',yaw:0,pitch:0,zoom:1,x:0,y:0,portrait:false,frame:1,slice:0,face:'',wire:false,bones:false,playing:false,orbit:false,compare:false,cut:.5};
 const s=state;
 const limits=()=>s.slice===0?[1,168]:s.slice===1?[169,336]:[1,336];
 const home=()=>{s.x=s.y=0;s.zoom=1;s.portrait=false};
 const scr=$('scrub'),select=$('pickFace');
 $('nv').textContent=meta.vertices.toLocaleString('en-US');$('nb').textContent=meta.bones.length;
 let dirty=true,request=0,ts=0,phase=0,lastPlay=false;
 function invalidate(){dirty=true;schedule()}
 function schedule(){if(!request)request=requestAnimationFrame(tick)}
 function stop(){s.orbit=s.playing=false;ts=0;phase=0}
 function togglePlay(){
  s.compare=false;s.orbit=false;s.playing=!s.playing;ts=0;phase=0;invalidate();
 }
 function tick(now){
  request=0;let dt=ts?Math.min((now-ts)*.001,.25):0;ts=now;
  if(s.playing){
   phase+=dt*meta.fps;
   const jump=Math.floor(phase);
   if(jump){
    let [first,last]=limits();s.frame=first+(s.frame-first+jump)%(last-first+1);
    phase-=jump;dirty=true;
   }
  }
  if(s.orbit){s.yaw=wrap(s.yaw+dt*18);dirty=true}
  if(dirty){dirty=false;draw()}
  if(s.playing||s.orbit)schedule();
 }
 function comparison(view){
  const {w,h,scale,ox,oy,z0}=view;
  const side=s.yaw===90,back=s.yaw===180;
  const center=side?833+view.y0:back?1453:295;
  const top=h/2+oy-(801-z0)*scale;
  Object.assign(ref.style,{width:(1774*scale)+'px',height:(887*scale)+'px',
   left:(w/2+ox-center*scale)+'px',top:top+'px',
   clipPath:'inset(0 '+(side?34.6:back?0:64.68)+'% 7% '+(side?35.32:back?65.4:0)+'%)'});
  $('compare').style.clipPath='inset(0 '+((1-s.cut)*100)+'% 0 0)';
  $('split').style.left=(100*s.cut)+'%';
 }
 function draw(){
  const w=surface.clientWidth,h=surface.clientHeight;
  if(!w||!h)return;
  const density=Math.min(Math.max(1.45,window.devicePixelRatio||1),2.6,Math.sqrt(2950000/(w*h)));
  const width=Math.round(w*density),height=Math.round(h*density);
  if(canvas.width!==width||canvas.height!==height){
   canvas.width=overlay.width=width;canvas.height=overlay.height=height;
  }
  const a=s.yaw*rad,p=s.pitch*rad,c=Math.cos(a),sn=Math.sin(a),b=Math.cos(p),d=Math.sin(p);
  const turn=[c,sn,b,d];
  const tall=w<655;
  const pad=tall?1:Math.max(.71,Math.min(1,(w-178)/w));
  let z0=s.portrait?527:374-155*d*d,y0=s.portrait?-18:76;
  // On a narrow phone allow enough room for the curl as it passes the edges.
  const span=2*Math.max(350,Math.abs(297*c+258*sn)+52);
  const rise=Math.min(1,Math.abs(d)*2.65);
  const smooth=rise*rise*(3-2*rise);
  let scale=s.zoom*(s.portrait?Math.min(w*pad/374,h/414):Math.min(w*pad/span,h/((tall?828:871)+smooth*(tall?100:62))));
  let ox=s.x,oy=s.y;
  const focus=SECTION[s.section];
  if(focus.view){
   const [x0,centerY,centerZ,span0]=focus.view;
   z0=centerZ;y0=centerY;
   scale=s.zoom*Math.min(w*pad,h*(tall?.96:.93))/span0;
   if(s.section==='limbs')scale=s.zoom*Math.min(w*pad/560,h/875);
   ox-=scale*x0*c;oy-=scale*x0*sn*d;
  }
  $('nv').textContent=focus.vertices.toLocaleString('en-US');
  const view={w,h,scale,turn,ox,oy,y0,z0};
  const pose=paint(s,view);
  skeleton(overlay,meta,view,pose,s.bones);
  $('compare').hidden=$('split').hidden=!s.compare;
  if(s.compare)comparison(view);
  const shadow=$('ground'),amount=(!s.portrait&&s.section==='all')?Math.max(0,Math.min(1,(p+.13)*8,(.49-p)*6)):0;
  if(shadow){
   shadow.style.opacity=String(amount*.79);
   shadow.style.transform='translate('+(w/2+ox)+'px,'+(h/2+oy+scale*b*z0)+'px) scale('+scale+')';
  }
  const az=wrap(s.yaw),pt=Math.abs(s.pitch)<.05?0:s.pitch;
  $('angles').textContent=(az>=359.95?0:az).toFixed(1)+'°  /  '+(pt>0?'+':'')+pt.toFixed(1)+'°';
  $('scene').textContent=s.compare?'原稿　/　模型':s.portrait?'脸部':s.wire?'网格边':s.bones?'变形骨架':s.frame<=168?'静候':'招手';
  for(const n of ['orbit','bones','wire'])pressed($(n),s[n]);
  pressed($('compareBtn'),s.compare);
  for(let i=0;i<slices.length;i++)pressed(slices[i],s.slice===i);
  for(let el of views){
   const y=Number(el.dataset.y),z=Number(el.dataset.p);
   const match=el.id==='portrait'?s.portrait:!s.portrait&&Math.abs(pt-z)<.05&&(Math.abs((az+540-y)%360-180)<.05||y===90&&Math.abs(az-270)<.05);
   pressed(el,match);
  }
  if(lastPlay!==s.playing){
   lastPlay=s.playing;
   $('playGlyph').innerHTML=lastPlay?'<path d="M8 5v14M16 5v14" stroke-width="3.6"/>':'<path fill="currentColor" d="M6 4l13 8-13 8z"/>';
   $('play').setAttribute('aria-label',lastPlay?'暂停动作':'播放动作');
  }
  let [lo,hi]=limits();
  scr.max=String(hi-lo+1);scr.value=String(s.frame-lo+1);$('headtime').textContent=s.frame-lo+1+' / '+(hi-lo+1);
  surface.dataset.frame=s.frame;surface.dataset.ready='true';
 }
 const sections=$('sections');
 function focusOn(value){
  s.section=sections.value=value;
  sections.dataset.picked=value==='all'?'no':'yes';
 }
 sections.onchange=()=>{
  stop();home();s.compare=false;
  focusOn(sections.value);invalidate();
 };
 function preset(y,p,portrait=false){
  if(portrait)focusOn('all');
  stop();home();
  if(s.compare&&(portrait||p!==0||![0,90,180].includes(y)))s.compare=false;
  s.yaw=y;s.pitch=p;s.portrait=portrait;invalidate();
 }
 function reset(){preset(0,0);s.cut=.5;invalidate()}
 function zoom(f,x=0,y=0){
  let target=clamp(s.zoom*f,.55,7),r=target/s.zoom;
  s.x=x+(s.x-x)*r;s.y=y+(s.y-y)*r;s.zoom=target;invalidate();
 }
 views.forEach(el=>el.onclick=()=>{
  let yaw=Number(el.dataset.y);
  if(yaw===90&&s.yaw===90&&!s.compare&&s.pitch===0)yaw=270;
  preset(yaw,Number(el.dataset.p),el.id==='portrait');
 });
 all('[data-audit]').forEach(el=>el.onclick=()=>{
  $('about').close();focusOn('all');s.compare=false;s.frame=1;s.slice=0;s.face=select.value='';
  s.wire=s.bones=false;
  preset(...el.dataset.audit.split(',').map(Number));
 });
 $('play').onclick=togglePlay;
 $('orbit').onclick=()=>{s.compare=false;s.playing=false;s.orbit=!s.orbit;ts=0;invalidate()};
 $('home').onclick=reset;
 $('away').onclick=()=>zoom(.8);$('closer').onclick=()=>zoom(1.25);
 $('bones').onclick=()=>{s.bones=!s.bones;invalidate()};
 $('wire').onclick=()=>{s.wire=!s.wire;if(s.wire)notice('原始网格边 · 放大查看局部');invalidate()};
 $('compareBtn').onclick=()=>{
  stop();s.compare=!s.compare;
  if(s.compare){
   focusOn('all');let y=wrap(s.yaw);y=y<45||y>=255?0:y<=135?90:180;
   s.frame=1;s.slice=0;s.wire=s.bones=false;s.face=select.value='';
   s.cut=.5;preset(y,0);notice('左侧原稿 · 拖动竖线对照');
  }
  invalidate();
 };
 slices.forEach((el,i)=>el.onclick=()=>{
  s.orbit=s.compare=false;s.slice=i;s.frame=limits()[0];phase=0;ts=0;invalidate();
 });
 scr.oninput=()=>{stop();s.compare=false;s.frame=limits()[0]+Number(scr.value)-1;invalidate()};
 select.onchange=()=>{s.compare=false;s.face=select.value;invalidate()};
 function step(delta){
  stop();s.compare=false;const [lo,hi]=limits(),n=hi-lo+1;
  s.frame=lo+(n+s.frame-lo+delta)%n;invalidate();
 }
 document.addEventListener('keydown',e=>{
  if($('about').open||['SELECT','INPUT','TEXTAREA'].includes(e.target.tagName)||e.metaKey||e.ctrlKey||e.altKey)return;
  if(e.code==='Space'&&e.target.tagName!=='BUTTON'){e.preventDefault();togglePlay();return}
  if(e.key===','||e.key==='.'){step(e.key===','?-1:1);return}
  if(e.key==='Home'){reset();return}
  if(e.key==='+'||e.key==='='){zoom(1.25);return}
  if(e.key==='-'){zoom(.8);return}
  if(!e.key.startsWith('Arrow'))return;
  stop();e.preventDefault();s.compare=false;
  const k=e.shiftKey?10:2.5;
  s.yaw=wrap(s.yaw+(e.key==='ArrowRight'?k:e.key==='ArrowLeft'?-k:0));
  s.pitch=clamp(s.pitch+(e.key==='ArrowUp'?k:e.key==='ArrowDown'?-k:0),-89.9,89.9);
  invalidate();
 });
 const pointers=new Map();
 function pair(){
  if(pointers.size<2)return null;
  const [a,b]=[...pointers.values()];
  return [Math.hypot(a.x-b.x,a.y-b.y),.5*(a.x+b.x),.5*(a.y+b.y)];
 }
 let divider=null,didMove=false,lastTap=0,lastPos=[0,0],pad=false;
 surface.addEventListener('pointerdown',e=>{
  surface.setPointerCapture(e.pointerId);surface.focus({preventScroll:true});
  if(e.target===$('split')){divider=e.pointerId;return}
  stop();invalidate();
  pad=e.button!==0||e.shiftKey;
  pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
  didMove=pointers.size>1;
 });
 surface.addEventListener('pointermove',e=>{
  const rect=surface.getBoundingClientRect();
  if(e.pointerId===divider){
   s.cut=clamp((e.clientX-rect.left)/rect.width,.02,.98);
   $('compare').style.clipPath='inset(0 '+(100-s.cut*100)+'% 0 0)';$('split').style.left=s.cut*100+'%';return;
  }
  const pt=pointers.get(e.pointerId);
  if(!pt)return;
  let dx=e.clientX-pt.x,dy=e.clientY-pt.y;const old=pair();
  if(Math.abs(dx)+Math.abs(dy)>0)didMove=true;
  pt.x=e.clientX;pt.y=e.clientY;
  if(old){
   let [dist,x,y]=pair();
   zoom(dist/Math.max(old[0],1),old[1]-rect.left-rect.width/2,old[2]-rect.top-rect.height/2);
   s.x+=x-old[1];s.y+=y-old[2];
  }else if(s.compare||pad||e.shiftKey||e.buttons===2){
   s.x+=dx;s.y+=dy;
  }else{
   s.yaw=wrap(s.yaw-dx*213/Math.min(rect.width,700));
   s.pitch=clamp(s.pitch+dy*151/Math.min(rect.height,650),-89.9,89.9);
  }
  invalidate();
 });
 function release(e){
  if(divider===e.pointerId){divider=null;return}
  if(!pointers.has(e.pointerId))return;
  pointers.delete(e.pointerId);
  if(e.type==='pointerup'&&!didMove&&pointers.size===0){
   let now=performance.now();
   if(now-lastTap<380&&Math.hypot(e.clientX-lastPos[0],e.clientY-lastPos[1])<28){reset();lastTap=0}
   else{lastTap=now;lastPos=[e.clientX,e.clientY]}
  }
 }
 for(const type of ['pointerup','pointercancel','lostpointercapture'])surface.addEventListener(type,release);
 surface.oncontextmenu=e=>e.preventDefault();
 surface.addEventListener('wheel',e=>{
  e.preventDefault();const r=surface.getBoundingClientRect();
  zoom(Math.exp(-clamp(e.deltaY*(e.deltaMode?16:1),-230,230)*.0017),e.clientX-r.left-r.width/2,e.clientY-r.top-r.height/2);
 },{passive:false});
 let sizeKey=surface.clientWidth+"x"+surface.clientHeight;
 const observer=new ResizeObserver(()=>{const k=surface.clientWidth+"x"+surface.clientHeight;if(k!==sizeKey){sizeKey=k;invalidate()}});observer.observe(surface);
 document.addEventListener('visibilitychange',()=>{if(document.hidden){stop();invalidate()}});
 draw();
 if(gl.getError()!==gl.NO_ERROR)throw new Error('WebGL 状态异常，建议使用轻量版。');
 $('boot').hidden=true;
}
async function launch(){
 const html='<!DOCTYPE html>\n'+document.documentElement.outerHTML;
 const dialog=$('about');
 $('help').onclick=$('save').onclick=()=>dialog.showModal();
 $('dismiss').onclick=()=>dialog.close();$('saveHTML').onclick=()=>savePage(html);
 dialog.addEventListener('click',e=>{if(e.target===dialog&&e.clientX<dialog.getBoundingClientRect().left)dialog.close()});
 try{
  const canvas=$('gl');
  const gl=canvas.getContext('webgl2',{antialias:true,powerPreference:'high-performance',depth:true,alpha:true,preserveDrawingBuffer:true});
  if(!gl){showFailure('当前浏览器禁用了 WebGL 2。解压离线包后，打开 light.html 就能浏览全部 288 个视角。');return}
  canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();showFailure('显存已释放。可以刷新页面重试，或使用轻量版。')});
  canvas.addEventListener('webglcontextrestored',()=>location.reload());
  let ref=$('reference');
  ref.src='data:image/png;base64,'+$('atlas').textContent;
  const [[meta,data]]=await Promise.all([decode(),ref.decode()]);
  $('bootText').textContent='载入材质、表情和骨骼';
  const paint=createModel(gl,meta,data,ref);
  viewer(gl,meta,paint);
 }catch(err){console.error(err);showFailure('模型未能解码。请在系统浏览器中打开，或在离线包里选择 light.html。')}
}
