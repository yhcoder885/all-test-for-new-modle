// 纸灯与邮筒的火漆共用雪花纹样。竹圈、十字细绳和捻芯留在灯笼下沿，纸罩借热气鼓起。
// 备用灯叠在托盘里。放灯后第二只从最上层舒展，上一只保持自己的时间和轨迹。
const silkPrint=canvas(1024,512,(c,w,h)=>{
 const ton=c.createLinearGradient(0,0,0,h);
 ton.addColorStop(0,'#b74025');ton.addColorStop(.21,'#f0b67f');ton.addColorStop(.52,'#ffdc9e');
 ton.addColorStop(.79,'#fad791');ton.addColorStop(1,'#cb5f33');
 c.fillStyle=ton;c.fillRect(0,0,w,h);
 // 叠糊缝和板染纹样，保留透光的未着色纤维。
 for(let y of [21,29,45,424,441,474,479,488]){
  c.fillStyle=y===45||y===424?'#a74027':'#bb5825';c.fillRect(0,y,w,y===45||y===424?5:2);
 }
 for(let k=0;k<8;k++){
   c.fillStyle='#963b2237';c.fillRect(k*128-2,0,5,h);
   c.fillStyle='#fff5c985';c.fillRect(k*128+1,0,1.7,h);
   for(let j=0;j<3;j++){
    c.save();c.translate(k*128+21+j*43,454);c.rotate(pi*.25);
    c.fillStyle='#9b391d';c.fillRect(-3,-3,6,6);c.restore();
   }
   if(k%2===0&&typeof winterMark==='function'){
    winterMark(c,k*128+96,246,53,'#a74b2a');
    c.strokeStyle='#b56a2b';c.lineWidth=2.5;c.beginPath();c.arc(k*128+96,246,69,0,tau);c.stroke();
   }
 }
 c.lineWidth=.74;
 for(let i=0;i<4800;i++){
  const x=rand()*w,y=rand()*h;
  c.strokeStyle=i%3?'#693b1828':'#fff8cf83';c.beginPath();c.moveTo(x,y);
  c.lineTo(x+21*(rand()-.5),y+16*(rand()-.58));c.stroke();
 }
});
silkPrint.wrapS=T.RepeatWrapping;silkPrint.anisotropy=onCPU?1:4;
const paperShape=(()=>{
 const p=[],uv=[],idx=[],nx=72,ny=29;
 for(let j=0;j<=ny;j++){
  const y=j/ny;
  const r=y<.81?.178+.049*smooth(y/.67)+.012*S(pi*y):.226*Math.pow(1-smooth((y-.81)/.19),.522);
  for(let i=0;i<=nx;i++){
    const u=i/nx,ang=tau*u;
    const fold=1-.013*C(8*ang)-.013*C(4*ang)+.009*S(16*ang+3*y)+.007*C(y*27+5*ang)-.004*C(26*ang+13*y);
    p.push(S(ang)*r*fold,.62*(y-.069*smooth((y-.835)/.165)),C(ang)*r*fold);
    uv.push(u,y);
    if(i===nx||j===ny)continue;
    const k=j*(nx+1)+i;
    idx.push(k,k+1,k+nx+1,k+1,k+nx+2,k+nx+1);
  }
 }
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
 g.setIndex(idx);g.computeVertexNormals();return g;
})();
const unlitFrame=(()=>{
 const w=new Workshop();
 w.coat(0xad723b,6).turn([[.171,0],[.181,.001],[.18,.012],[.172,.014],[.171,0]],44);
 for(let h of [.003,.009])w.coat(0xd7a364,7,1).ring(0,h,0,.178,.002,pi*.5,44,6);
 for(let k=0;k<4;k++){
  const a=k*pi*.5+pi*.25;
  const p=[.177*S(a),.009,.177*C(a)];
  w.coat(0x65412a,2).line([p,[.148*S(a),.011,.148*C(a)],[.034*S(a),.015,.034*C(a)],[0,.022,0]],.00155,7,5);
  w.coat(0xb9975a,7,1).button(...p,.004,.006,.006,8);
 }
 w.coat(0xc89046,4).board(0,.018,0,.079,.019,.071,.003);
 w.coat(0x604029,4).line([[0,.022,0],[0,.031,0],[.003,.042,.003]],.003,6,6);
 const g=w.finish(new T.Group(),'竹圈与灯捻',craftMaterial,0);return g.geometry;
})();
const flareShape=(()=>{
 let curve=[[.001,0],[.016,.014],[.023,.042],[.019,.063],[.008,.111],[0,.153]];
 return new T.LatheGeometry(curve.map(v=>new T.Vector2(...v)),12);
})();
const wickPulse=new T.Vector4(0,0,0,0);
wickPulse.mobileFlame=true;emitters.push(wickPulse);
const floatLight=new T.PointLight(0xff9b3e,0,5);scene.add(floatLight);
const flareMaterial=new T.ShaderMaterial({
 uniforms:{time:fireClock},side:T.DoubleSide,
 vertexShader:`uniform float time;varying vec2 st;
 void main(){vec3 v=position;st=uv;
    v.x+=v.y*v.y*(.554+.29*cos(8.286*time+v.y*14.));
    v.z+=v.y*v.y*(.23+.58*sin(5.935*time+v.y*12.));
    v.y*=1.+.087*cos(11.53*time)+.03*sin(14.377*time);
    gl_Position=projectionMatrix*modelViewMatrix*vec4(v,1.);
 }`,
 fragmentShader:`varying vec2 st;void main(){
    vec3 base=mix(vec3(.15,.26,1.7),vec3(6.1,3.36,.93),smoothstep(.0,.312,st.y));
    gl_FragColor=vec4(mix(base,vec3(3.,.738,.092),smoothstep(.49,1.,st.y)),1.);
 }`
});
function silkLamp(j){
 const g=group(world);
 const warmth={value:.0},pressure={value:.51};
 const shade=mesh(g,paperShape,new T.ShaderMaterial({
  side:T.DoubleSide,uniforms:{clock:fireClock,lamps:nearestLight,fibres:texset.snow_02_nor_gl,pattern:{value:silkPrint},pressure,warmth},
  vertexShader:`
  uniform float clock,pressure,warmth;varying vec3 l,w;varying vec2 f;
  void main(){
     vec3 p=position;float h=uv.y,phi=uv.x*6.2831853;
     float seam=sin(phi*4.+1.15*sin(13.*h))+sin(22.*phi+2.61*h)*.19;
     float bunch=(.035*sin(77.*h+2.*seam)+.083*seam)*(1.-pressure);
     float wrinkle=mix(.025,.01,pressure)*(.73*sin(6.*phi+4.44*h)+.49*sin(5.*phi+41.*h));
     p.xz*=1.+smoothstep(.0,.23,h)*(bunch+wrinkle+.014*sin(8.*h-1.77*clock));
     p.y=pressure*p.y+.017*(1.-pressure)*h;
     p.y+=min(pressure,.22)*.021*seam*sin(h*3.14159);
     p.x+=h*h*.009*pressure*sin(clock*2.93+h)*warmth;
     f=uv;l=p;
     vec4 q=modelMatrix*vec4(p,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;
  }`,
  fragmentShader:`
   uniform sampler2D pattern,fibres;
   uniform float clock,pressure,warmth;
   uniform vec4 lamps[6];varying vec3 l,w;varying vec2 f;
   void main(){
    vec3 base=texture2D(pattern,f).rgb;
    vec2 vein=texture2D(fibres,f*vec2(4.3,2.827)).rg-.5;
    base*=.97+vein.y*.358;
    vec3 n=normalize(cross(dFdx(w),dFdy(w)));
    vec3 e=normalize(cameraPosition-w);
    float pulse=1.+.061*sin(11.4*clock)+.032*cos(18.46*clock);
    vec3 k=l-vec3(.011*sin(clock*3.48),.098,.0);
    float r2=dot(k,k);
    float flux=.0786*pulse/(.028+r2)*(.689+.39*abs(dot(normalize(k),normalize(l+vec3(.0,.17,.0)))));
    vec3 col=base*vec3(.16,.217,.352)*(.56+.39*n.y);
    for(int i=0;i<4;i++){
      vec3 v=lamps[i].xyz-w;float d2=dot(v,v);
      col+=base*lamps[i].w*vec3(1.,.53,.161)*(.022+.227*max(0.,dot(normalize(v),n)))/(.36+d2);
    }
    col+=(base*vec3(2.29,1.32,.494)+vec3(.214,.035,.008))*flux*warmth;
    col+=vec3(.16,.083,.036)*pow(1.-abs(dot(n,e)),4.);
    col*=.58+.42*smoothstep(.011,.052,l.y);
    gl_FragColor=vec4(max(col,vec3(.0)),1.);
   }`
 }));
 const base=mesh(g,unlitFrame,craftMaterial);
 const flame=mesh(g,flareShape,flareMaterial,0,.032,0);
 g.visible=false;
 return {g,shade,base,flame,pressure,warmth,index:j,since:-1e5}
}
const floating=Array.from({length:8},(_,i)=>silkLamp(i));
const mooring=(()=>{
 const g=group(world,launchShelf.x,launchShelf.y,launchShelf.z);
 const w=new Workshop();
 for(let k=1;k<=3;k++){
  w.coat(k===1?0xaa4934:0xe3b264,4).turn([[.018,.004*k],[.177,.004*k],[.178,.004*k+.004],[.018,.004*k+.004]],42)
 }
 for(let s of [-1,1]){
  w.coat(0x8e6230,1).board(.077,.012,s*.192,.041,.021,.022,.005);
  w.coat(0xb88454,1).ring(.077,.023,s*.192,.011,.003,0,pi/2);
 }
 w.finish(g,'镜湖 · 灯台扣件',craftMaterial,0);
 // 开扣时抖落到托板边。薄绳只改变顶点，重复交互不分配新的网格。
 const m=mesh(g,new T.PlaneGeometry(1,1,1,18),new T.MeshLambertMaterial({color:0x9b2e23,side:T.DoubleSide}));
 m.frustumCulled=false;
 return m
})();
let nextPaper=0,lastLaunch=-500,festivals=0,formalFire=-500;
function flyLanterns(t){
 if(t<lastLaunch||events.lantern<0){
   if(lastLaunch>0)for(let a of floating)a.since=-1e5;
   lastLaunch=-500;festivals=0;formalFire=-500;
 }
 if(events.aurora>0&&events.aurora!==formalFire){
   formalFire=events.aurora;festivals=3;
 }
 if(events.lantern>=0&&events.lantern>lastLaunch+.001||festivals>0&&t-lastLaunch>4.55){
  lastLaunch=events.lantern>lastLaunch?events.lantern:lastLaunch+4.55;
  nextPaper=(nextPaper+1)%floating.length;
  floating[nextPaper].since=lastLaunch;
  if(festivals>0)festivals--;
 }
 let age=t-lastLaunch,champion=-1,light=null;
 for(let a of floating){
   const waiting=(nextPaper+1)%floating.length===a.index;
   const seconds=waiting?-1:t-a.since;
   a.g.visible=waiting?age>=1.866:seconds>=0&&seconds<32;
   if(!a.g.visible)continue;
   const heat=waiting?0:smooth(seconds/.648)*(1-smooth((seconds-22.8)/8.6));
   const u=waiting?0:max(0,seconds-1.68),flow=u-1.25*(1-Math.exp(-.8*u));
   const higher=waiting?0:smooth((seconds-.41)/1.367);
   const queue=waiting?smooth((age-2.231)/1.567):1;
   a.pressure.value=.006+.61*queue+.384*higher;
   a.warmth.value=heat;
   const p=a.g.position,phase=t+townClock+1.874*a.index,s=smooth(u/.842);
   const gust=.45*S(.641*phase-1.63)+.231*C(.394*phase);
   const rise=1.14*flow+.044*S(1.917*phase)*s;
   p.copy(launchShelf);p.y+=.018+rise+(waiting?-.004*(1-queue):0);
   // 贴水逆向环流先送离木桥，上方再随街道方向的风移向广场上空。
   p.x+=-1.408*(1-Math.exp(-.743*flow))+max(0,flow-3.8)*.379+gust*s*.276;
   p.z+=-.137*flow+.193*s*C(.509*phase)-.051*gust*s;
   a.g.rotation.set(.056*S(1.23*phase)*s,.248+.116*flow+.201*s*S(.487*phase),-.19*(gust-.3)*s);
   a.flame.visible=heat>.009;
   if(a.flame.visible)a.flame.scale.setScalar(heat);
   // 保持发光体直径到远方。熄灭后在稀薄高空渐隐，避免在屋顶附近截断。
   const distance=cam.position.distanceTo(p);
   a.g.scale.setScalar(seconds>28?1.-.993*smooth((seconds-28)/4):1);
   if(heat>.001&&heat/(1+.087*distance*distance)>champion){
     light=a;champion=heat/(1+.087*distance*distance);
   }
 }
 if(light){
  const q=light.g.position,brightness=light.warmth.value*(1.49+.087*S(9.31*t));
  wickPulse.set(q.x,q.y+.155,q.z,brightness);
  floatLight.position.copy(q);floatLight.position.y+=.128;floatLight.intensity=brightness*1.82;
 }else{
  wickPulse.set(0,-211,0,0);floatLight.intensity=0;
 }
 const a=mooring.geometry.attributes.position,k=smooth((age-1.284)/.494)*(1-smooth((age-3.281)/.865));
 for(let i=0;i<=18;i++){
  const v=i/18,arc=S(v*pi);
  let x=.077+.009*arc+.033*C(4.74*v)*k;
  let y=.027+arc*(.032+.007*S(5.81*age))*smooth(2-v*2)+.026*v-.041*v*k;
  let z=.192-.031*v+.052*v*k;
  for(let q=0;q<2;q++)a.setXYZ(i*2+q,x+.0048*(q-.5),max(.012,y),z);
 }
 a.needsUpdate=true;mooring.geometry.computeVertexNormals();
}
