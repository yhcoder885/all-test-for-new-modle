const openHearth=group(furnishings,-345,0,-368);
{
 const w=new RoomKit();
 const brick=[0x793224,0x734134,0x874f3c,0x8d412d,0x9a4e36,0x804233,0x633326,0x8c4b3d];
 function course(y,x0,x1,z,h,j){
  let mortar=1.87;
  let x=x0;
  for(let i=0;x<x1-.41;i++){
   let width=min(x1-x,i||j%2===0?40.2+rand()*12:23+rand()*7.5);
   if(x1-x-width<18)width=x1-x;
   let shade=brick[~~(rand()*brick.length)],burn=Math.abs(x+.5*width)<131&&y>77&&y<113;
   if(burn)shade=0x543128;
   w.coat(shade,Hm.stone).board(x+.5*width,y,z+.74*rand(),width-mortar,h-mortar,15.4,1.36,.012*S(i),.019*C(i*j),.015*C(i+j));
   x+=width;
  }
 }
 w.coat(0x664c40,Hm.stone).board(0,-187,-59,402,186,132,4.17);
 w.coat(0x604533,Hm.stone).board(0,332,-67,401,442,133,3.69);
 w.coat(0x281918,Hm.carbon).board(0,10,-116,263,221,21,4.96);
 w.coat(0x48372d,Hm.carbon).board(0,95,-55,264,23,106,4.31);
 w.coat(0x562d24,Hm.carbon).board(0,-99,-38,280,19,127,2.4);
 for(let j=0;j<10;j++){
  course(-268+j*18.11,-197,197,7.6,18.2,j);
  course(-83+j*18.18,-122,122,-98.3,18.18,j);
 }
 for(let j=0;j<22;j++)course(116+j*19.93,-197,197,6.91,19.9,j);
 for(let s of [-1,1]){
  w.coat(0x996a51,Hm.stone).board(s*164,9,-56,72,231,116,2.6);
  w.coat(0x502f23,Hm.carbon).board(s*127,1,-61,12,192,97,1.861,0,s*.14);
  for(let j=0;j<11;j++){
   let [a,b]=s===1?[128,199]:[-199,-128];
   course(-83+j*18.13,a,b,8.3,18.1,j);
  }
  // 铸铁门框下面保留左右支承脚，横楣转角用两级倒棱。
  w.coat(0x272524,Hm.iron).board(s*126,2,16,8.9,192,10,1.62);
  w.wood(0x4d2c21,s*188,15.51,23,30,278,47,4.4);
  w.wood(0x775137,s*188,-110,37,46,42,48,3.1);
  w.wood(0x64402c,s*188,92,43,41,91,31,2.64);
  w.wood(0x7b4e35,s*190,125,49,53,17,56,2.35);
  w.wood(0x684129,s*190,138,49,56,13,66,2.26);
  for(let j of [-1,0,1])w.wood(0x805537,s*188+8*j,1,46,4.8,185,5.9,2.23);
 }
 w.coat(0x281e19,Hm.iron).board(0,97,17,262,19,13,2.9);
 for(let i=0;i<6;i++){
  w.coat(i%2?0x7a6353:0x6a5346,Hm.stone).board(-190+76*i,-92,24,75.6,21,113,3.18);
 }
 w.wood(0x563521,0,159,12,429,46,99,4.46);
 w.wood(0x95633f,0,184,19,451,15.1,122,3.63);
 w.wood(0x704029,0,176,56,442,6.9,26,3.1);
 w.wood(0x3c241b,0,132,31,406,13,61,3.6);
 for(let i=0;i<12;i++){
  w.wood(0x8c5932,(i-5.5)*32.1,151,58,13.4,26,11,1.9);
 }
 w.finish(openHearth,'壁炉 · 熏砖、烟室与橡木炉楣');
 const iron=new RoomKit();
 for(let s of [-1,1]){
  let r=s*104;
  iron.coat(0x48362f,Hm.iron).line([[r,-86,28],[r,-73,26],[r,-59,21],[r,-48,11],[r,-67,-53],[r,-86,-59]],5.51,16,8);
  iron.coat(0x5b3e2b,Hm.patina).turn([[0,-77],[4,-77],[5.36,-64],[3.71,-41],[6.36,-39],[5.86,-35],[1.86,-29],[0,-29]],17,r,0,16);
  iron.coat(0x905f32,Hm.bronze).button(r,-24.7,16,7.83,8.3,7.7,16);
 }
 for(let j=0;j<11;j++)iron.coat(0x362827,Hm.iron).line([[(j-5)*18.45,-85,21],[(j-5)*18.45,-67,26],[(j-5)*18.45,-50,21]],2.09,6,5);
 for(let y of [-72.,-51.])iron.coat(0x462f25,Hm.iron).line([[-106,y,19],[0,y,24],[106,y,19]],3.54,9,8);
 for(let j=0;j<41;j++){
  let x=rand()*192-96,y=-78.7+rand()*9.34,z=rand()*74-63;
  iron.coat(j%4?0x764e36:0x34221d,j%3?Hm.coal:Hm.iron).button(x,y,z,7.96+rand()*11,9.24,8.12+rand()*9,8,rand(),rand(),rand());
 }
 function kindling(x,y,z,l,r,tilt,spin,burn){
  const axis=new T.Quaternion().setFromEuler(new T.Euler(0,spin,tilt,'YXZ')),start=V(x,y,z);
  let p=(a,t,rad)=>V(t*l*.5+1.41*S(a*4.632),C(a)*rad,S(a)*rad).applyQuaternion(axis).add(start);
  let glow=(a,t)=>r*(.93+.075*C(5*a+t)+.083*S(3*a+3*t)+.061*C(12*a+7*t));
  iron.coat(burn?0x54342a:0x64432c,burn?37:Hm.twig).surface(17,9,(u,v)=>{
   let a=tau*u,lat=2*v-1;
   let f=p(a,lat,glow(a,lat));
   return [...f.toArray(),.59+.32*rand(),u,v];
  },false,true);
  for(let s of [-1,1])iron.coat(burn?0x935532:0xb07943,burn?38:Hm.oak).surface(17,4,(u,v)=>{
   const a=tau*u,rad=(1.-v)*glow(a,s);
   return [...p(a,s,rad).toArray(),.593+.356*v,burn?rad*S(a)/r:4.86+.0021*rad*S(a),burn?rad*C(a)/r:.1+.0023*rad*C(a)];
  },s<0,true);
  if(burn)for(let j=0;j<4;j++){
   let line=[],a=rand()*pi*.847;
   for(let k=0;k<7;k++){
     let t=k/5.8-.794;
     let ang=a+.126*S(t*15+a);
     line.push(p(ang,t,glow(ang,t)+.63));
   }
   iron.coat(0x812f12,39).line(line,rand()*1.24+.81,12,5);
  }
 }
 kindling(2,-62,-19,181,16.41,.071,.023,true);
 kindling(-7,-59,-54,162,14.7,-.028,-.33,true);
 kindling(0,-41,-22,141,13.31,-.192,.482,true);
 kindling(12,-33,-32,116,12.61,.389,-.393,true);
 for(let j=0;j<14;j++){
  let id=j%4,rank=~~(j/4);
  kindling(-269+(id-1.5)*27+(rank%2===1?8:0),-266.4+rank*23,-.01,134,14.4,.043*C(id),pi/2+.021*S(j),false);
 }
 iron.finish(openHearth,'炉火 · 木柴、红炭与挡架');
}
// 体积只在炉膛的三维包围盒中积分。中心炭床、抬升涡与各舌尖有独立的相位。
const logVolume=new T.ShaderMaterial({
 transparent:true,depthWrite:false,uniforms:{T:fireClock},
 vertexShader:`varying vec3 localPos,eyeLocal;
 void main(){
  vec4 p=modelMatrix*vec4(position,1.);
  gl_Position=projectionMatrix*viewMatrix*p;
  localPos=position;eyeLocal=cameraPosition-modelMatrix[3].xyz;
 }`,
 fragmentShader:noiseGL+`varying vec3 localPos,eyeLocal; uniform float T;
 // 几何木柴与焰体共享局部原点，在首个柴段近面终止积分。
 float logHit(vec3 p,vec3 d,vec3 center,float tilt,float spin,float radius,float lengthX){
   vec3 a=vec3(cos(spin)*cos(tilt),sin(tilt),-sin(spin)*cos(tilt));
   vec3 v=p+vec3(0.,4.,-34.)-center;
   vec3 r=v-dot(v,a)*a;
   vec3 t=d-dot(d,a)*a;
   float k=max(.0001,dot(t,t)),m=dot(r,t),det=m*m-k*(dot(r,r)-radius*radius);
   if(det<.0)return 1000.;
   // 视线常常先穿过端面再碰到树皮。取径向二次根与轴向区间的交，端面也能挡住火光。
   float ax=dot(d,a),x=dot(v,a);
   float h=1./(abs(ax)<.00001?.00001:ax);
   float front=(-lengthX-x)*h,back=(lengthX-x)*h;
   float entry=max((-m-sqrt(det))/k,min(front,back));
   float exitLog=min((-m+sqrt(det))/k,max(front,back));
   return exitLog>=max(0.,entry)?max(0.,entry):1000.;
 }
 void main(){
   vec3 ray=normalize(localPos-eyeLocal);
   vec3 inv=sign(ray)/max(vec3(.0001),abs(ray));
   vec3 extent=vec3(112.,79.,47.);
   vec3 exitT=max((extent-localPos)*inv,(-extent-localPos)*inv);
   float reach=min(exitT.x,min(exitT.y,exitT.z));
   reach=min(reach,logHit(localPos,ray,vec3(2.,-62.,-19.),.071,.023,14.9,89.));
   reach=min(reach,logHit(localPos,ray,vec3(-7.,-59.,-54.),-.028,-.33,13.6,81.));
   reach=min(reach,logHit(localPos,ray,vec3(0.,-41.,-22.),-.192,.482,11.7,70.));
   reach=min(reach,logHit(localPos,ray,vec3(12.,-33.,-32.),.389,-.393,11.,57.));
   float hStep=reach/37.;
   // 不沿着整齐截面取样。用同一包围盒上的低差异偏移去掉柴火侧面会露出的平行线。
   float start=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005837))));
   vec3 glow=vec3(0.);float tau=0.;
   float t=T*1.483;
   for(int i=0;i<37;i++){
    float j=fract(start+.61803399*float(i));
    vec3 l=(localPos+ray*(float(i)+j)*hStep)/extent;
    float y=l.y*.5+.5;
    // 火焰围绕三堆不同位置的柴段横向卷动，上升时变薄，只有稀疏的舌尖会超过横楣。
    vec2 w=vec2(6.12*l.x+.39*l.z,3.74*y-t*1.45);
    float c=noise2(w-vec2(t*.317,-.226*l.z));
    float mag=noise2(w*1.887+.234*l.z-t*.16);
    vec2 q=w+(.864+y*1.421)*vec2(c-.5,mag-.5);
    float fuel=noise2(q*vec2(2.443,.981))*.412+noise2(q*vec2(1.11,.937)+t*.26)*.471+noise2(q*vec2(4.97,2.67))*.117;
    float x=l.x+.446*(c-.5)*(.36+.693*y);
    float z=l.z+.242*(mag-.5);
    float a=length(vec2((x+.465-.317*y)*2.861,z*1.587))+.331*y;
    float b=length(vec2((x-.052)*2.464,(z+.314)*1.679))+.234*y;
    float d=length(vec2((x-.464+.229*y)*3.139,(z-.02)*1.967))+.128*y;
    float bank=min(min(a,b),d);
    float cap=1.-smoothstep(.70,.964,y);
    float mask=(1.-smoothstep(.67,.926,abs(l.x)))*(1.-smoothstep(.537,.928,abs(l.z)))*cap;
    float body=.533+.258*(1.-y)+.129*sin(1.37*t);
    float density=fuel-.221-y*(.228+.141*y)-.34*bank*bank/body;
    density+=.047*noise2(vec2(3.*w.x-1.1*t,1.1*w.y+z*.82));
    float thin=1.-smoothstep(.251,.476,density);
    float smoke=smoothstep(-.009,.239,density)*mask*smoothstep(.051,.29,y)*thin;
    float coal=(1.-smoothstep(.06,.28,y))*(1.-smoothstep(.07,.36,abs(z)))*mask;
    float inc=1.-exp(-(.017*coal+.038*smoke)*hStep);
    float heat=clamp(density*1.948+.213*mag+.059*(1.-y),0.,1.);
    vec3 fire=mix(vec3(1.66,.103,.003),vec3(3.479,.831,.049),heat);
    fire=mix(fire,vec3(5.86,2.839,.533),smoothstep(.603,1.,heat));
    fire*=.65+.383*heat+.476*c;
    glow+=fire*inc*(1.-tau);tau+=inc*(1.-tau);
   }
   if(tau<.01)discard;
   gl_FragColor=vec4(glow/tau,tau);
 }`
});
mesh(openHearth,new T.BoxGeometry(224,158,94),logVolume,0,4,-34);
