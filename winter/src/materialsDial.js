// 透光珐琅分成十二块，每块独立泛黄。分针压在短针前，影子取自同一对轴角。
const faceTurns={value:new T.Vector2()};
const dialGlass=clockChannels(dialCanvas(1536,1536,(c)=>{
 c.scale(1.5,1.5);c.translate(512,512);
 let face=c.createRadialGradient(-36,-92,51,0,0,512);
 face.addColorStop(0,"#fffbde");face.addColorStop(.52,"#fcebc9");
 face.addColorStop(.824,"#efc786");face.addColorStop(.932,"#e1ad67");
 face.addColorStop(1,"#603319");c.fillStyle=face;c.fillRect(-512,-512,1024,1024);
 const rim=(r,tone,w)=>{
  c.lineWidth=w;c.strokeStyle=tone;c.beginPath();c.arc(0,0,r,0,tau);c.stroke();
 };
 c.save();c.rotate(-pi/12);
 for(let j=0;j<12;j++){
  c.fillStyle="rgba(148,82,28,"+(.052+.048*C(j*3.767))+")";
  c.strokeStyle="#94512e";c.lineWidth=1.8;
  c.beginPath();c.arc(0,0,274,0,pi/6);c.arc(0,0,426,pi/6,0,true);c.closePath();c.fill();c.stroke();
  c.rotate(pi/6);
 }
 c.restore();
 for(let j=0;j<48;j++){
  let d=(j%4?0:1);
  c.strokeStyle=d?"#8e5d39":"#caa171";c.lineWidth=d?2.6:1.52;
  c.beginPath();c.moveTo(0,-71);c.lineTo(0,-249);c.stroke();
  if(j%2===0){
   c.lineWidth=1.8;c.strokeStyle="#875532";
   c.beginPath();c.moveTo(0,-48);c.quadraticCurveTo(16,-147,0,-221);c.quadraticCurveTo(-16,-147,0,-48);c.stroke();
  }
  c.rotate(pi/24);
 }
 for(let r of [59,79,248,271,431,479]){
  rim(r+2.3,"#f7e8c2",5);rim(r,"#543320",r>248?5.2:3.8);
  if(r>79)rim(r-5,"#98663a",1.9);
 }
 for(let j=0;j<60;j++){
  c.fillStyle="#261a16";c.strokeStyle="#512f1e";
  if(j%5===0){
   c.beginPath();c.moveTo(0,-477);c.lineTo(11,-457);c.lineTo(0,-436);c.lineTo(-11,-457);c.closePath();c.fill();
   c.fillStyle="#d7a760";c.beginPath();c.arc(0,-456,4,0,tau);c.fill();
   let text=["XII","I","II","III","IV","V","VI","VII","VIII","IX","X","XI"][j/5];
   c.font="bold 93px Georgia,serif";c.textAlign="center";
   c.lineJoin="round";c.lineWidth=5;c.strokeStyle="#e4b369";c.strokeText(text,0,-315,144);
   c.lineWidth=2.9;c.strokeStyle="#3a261d";c.strokeText(text,0,-313,144);
   let brass=c.createLinearGradient(0,-386,0,-309);
   brass.addColorStop(0,"#4a2d1c");brass.addColorStop(.4,"#1c1921");brass.addColorStop(.923,"#3f2619");brass.addColorStop(1,"#79603a");
   c.fillStyle=brass;c.fillText(text,0,-315,144);
   c.beginPath();c.arc(0,-259,4.1,0,tau);c.fill();
  }else c.fillRect(-3.9,-466,7.8,22);
  c.rotate(pi/30);
 }
 for(let j=0;j<6000;j++){
  c.fillStyle=j%2?"rgba(56,28,18,.069)":"rgba(255,247,208,.17)";
  c.fillRect(S(756.5*j)*512,C(j*124.971)*512,1.9,1.3);
 }
}));
dialGlass.anisotropy=4;
const dial=basic(0xe6c08b,dialGlass);
dial.onBeforeCompile=sh=>{
 sh.uniforms.horology=faceTurns;
 if(dial.map.format===T.RGFormat)sh.fragmentShader=sh.fragmentShader.replace("#include <map_fragment>",clockTransfer());
 sh.vertexShader="varying vec2 faceLocal;\n"+sh.vertexShader.replace("#include <begin_vertex>","#include <begin_vertex>\nfaceLocal=position.xy;");
 sh.fragmentShader=`
  varying vec2 faceLocal;
  uniform vec2 horology;
  float gnomon(vec2 q,float a,float h,float w){
   vec2 p=mat2(cos(a),-sin(a),sin(a),cos(a))*q;
   float d=abs(p.x)-w*(1.-.39*p.y);
   d=max(d,max(p.y-h,-.283-p.y));
   float b=min(length(p+vec2(0.,.249))-.05,length(p-vec2(0.,h*.716))-w*1.8);
   return 1.-smoothstep(-.046,.056,min(b,d));
  }
 `+sh.fragmentShader.replace("#include <opaque_fragment>",`
  float d=length(faceLocal);
  float shadow=.33*gnomon(faceLocal-vec2(.034,-.041),horology.x,1.093,.058);
  shadow+=.28*gnomon(faceLocal-vec2(.048,-.064),horology.y,1.477,.044);
  shadow+=.55*(1.-smoothstep(.103,.216,length(faceLocal-vec2(.03,-.042))));
  outgoingLight*=vec3(1.07,1.09,1.11)*(1.-min(.62,shadow));
  outgoingLight*=.68+.32*(1.-smoothstep(1.51,1.673,d));
  #include <opaque_fragment>`);
};
function handPlate(minute=false){
 const half=minute?[[0,1.514],[.059,1.294],[.024,1.335],[.026,.914],[.057,.816],[.029,.744],[.039,.185],[.068,.078],[.068,-.067],[.038,-.139],[.034,-.192],[.042,-.223],[.078,-.269],[.064,-.324],[0,-.361]]:
 [[0,1.122],[.038,1.028],[.092,.961],[.133,.853],[.116,.762],[.046,.689],[.038,.539],[.055,.211],[.104,.12],[.103,.069],[.108,-.074],[.053,-.14],[.036,-.181],[.072,-.199],[.088,-.246],[.069,-.285],[0,-.312]];
 const shape=new T.Shape();
 half.forEach(([x,y],i)=>i?shape.lineTo(x,y):shape.moveTo(x,y));
 for(let i=half.length-2;i>0;i--)shape.lineTo(-half[i][0],half[i][1]);
 shape.closePath();
 if(!minute){
  let cut=new T.Path();cut.absellipse(0,.849,.061,.081,0,tau,false,0);cut.closePath();shape.holes.push(cut);
 }
 const counter=new T.Path();counter.absarc(0,minute?-.278:-.249,.024,0,tau,false);shape.holes.push(counter);
 let geom=new T.ExtrudeGeometry(shape,{depth:.018,bevelSize:.007,bevelThickness:.005,bevelSegments:2,curveSegments:10});
 let color=[],p=geom.attributes.position;
 for(let i=0;i<p.count;i++){
  const n=geom.attributes.normal.getZ(i);
  let c=new T.Color(abs(n)<.896?0xbd8844:minute?0x241a1a:0x302830);
  color.push(...c.toArray());
 }
 geom.translate(0,0,-.009);geom.setAttribute("color",new T.Float32BufferAttribute(color,3));
 return geom;
}
const hourNeedle=handPlate(),minuteNeedle=handPlate(true);
const enamelHand=new T.MeshStandardMaterial({vertexColors:true,metalness:.162,roughness:.344});
const clockPin=lathe([[.028,.009],[.087,.013],[.149,.034],[.159,.057],[.159,.086],[.146,.104],[.141,.116],[.125,.122],[.096,.123],[.064,.131],[.061,.139],[.041,.147],[0,.153]],36);
const clockAxle=new T.CylinderGeometry(1,1,1,30);
const faceDisc=new T.CircleGeometry(1.689,96);
function pinHands(g){
 mesh(g,faceDisc,dial,0,9.7,2.724);
 let h=group(g,0,9.7,2.784),mn=group(g,0,9.7,2.831);
 mesh(h,hourNeedle,enamelHand);mesh(mn,minuteNeedle,enamelHand);
 part(g,clockAxle,0x68402a,0,9.7,2.782,.105,.145,.105,pi*.5,0,0,castMetal);
 forged(g,clockPin,0xbc8c4c,0,9.7,2.812,1,pi*.5);
 for(let j=0;j<4;j++)stud(g,.117*S(pi*.5*j),9.7+.117*C(pi*.5*j),2.934,.012,0x664b2d);
 plate(g,0x483023,0,9.7,2.965,.047,.007,.004,0,0,.538);
 clockHands.push({h,mn});
}
