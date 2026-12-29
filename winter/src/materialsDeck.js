// 屋檐挡住大雪，板面只在沿边口积霜。鞋底带入的水在木孔和钉孔内停留。
const deckMarks=canvas(1024,384,c=>{
 c.fillStyle="#000";c.fillRect(0,0,1024,384);
 c.scale(1024/8.608,384/2.39);
 function sole(x,z,a,side,age){
  c.save();c.translate(x+4.304,z+1.195);c.rotate(a);
  c.scale(side,1);
  c.fillStyle="#9e9e9e";c.globalAlpha=age*.511;
  c.beginPath();c.ellipse(.0,-.066,.057,.081,-.04,0,tau);c.fill();
  c.beginPath();c.ellipse(.005,.082,.049,.057,.12,0,tau);c.fill();
  c.fillStyle="#ececec";c.globalAlpha=age;
  for(let j=0;j<8;j++){
   if(j===5)continue;
   for(let k of [-1,1]){
    c.save();c.translate(.029*k,-.117+j*.031);c.rotate(k*.367+.072*C(a+j));
    c.fillRect(-.024,-.004,.039,.014);c.restore();
   }
  }
  c.fillStyle="#939393";
  for(let j=0;j<34;j++){
   c.globalAlpha=age*(.429+.396*S(7.56*j+x));
   c.beginPath();c.arc(.079*S(j*5.74+a),.161*C(j*4.211+z),.009+.006*S(j+x),0,tau);c.fill();
  }
  c.restore();
 }
 for(let j=0;j<5;j++){
  let side=j%2?1:-1;
  sole(.114*side+.038*C(4.2*j),-.959+.467*j,.071*side+pi,side,.92-.081*j);
 }
 for(let j=0;j<4;j++)sole(.39+j*.412,-1.026+.071*j+.079*(j%2),1.607+.159*j,j%2?1:-1,.443+.063*j);
 for(let j=0;j<6;j++)sole(-.658+.365*j,.96-.11*(j%2),-1.463-.167*C(j*3.74),j%2?1:-1,.366);
});
deckMarks.anisotropy=4;
const deckOak=woodLit.clone();
deckOak.customProgramCacheKey=()=>"station_oak";
deckOak.onBeforeCompile=sh=>{
 woodLit.onBeforeCompile(sh);
 sh.uniforms.deckMarks={value:deckMarks};sh.uniforms.pressWood={value:trackTex};
 sh.fragmentShader="uniform sampler2D deckMarks,pressWood;\n"+sh.fragmentShader.replace("vec3 R=reflect(-E,N);",`
  if(axis.y>.58&&P.y>.073){
   vec2 board=vec2(P.x,P.z-29.851);
   vec2 where=board/vec2(8.608,-2.39)+.5;
   float oldWater=texture2D(deckMarks,where).r;
   float wetStep=1.-smoothstep(-.219,-.007,texture2D(pressWood,P.xz/64.+.5).r-.501961);
   float stepWater=clamp(2.08*oldWater+wetStep+.196*fine.y,0.,1.);
   float edge=abs(board.y)+.009*board.x*board.x;
   float grit=texture2D(glazeMap,board*.78).r-.66;
   float spill=grit*1.24+grain.y*.149+fine.x*.522;
   float white=smoothstep(.903,1.248,edge+spill+.131*sin(board.x*3.541));
   white=max(white,smoothstep(3.85,4.28,abs(board.x)+spill-.188));
   float soak=clamp(.244+spill+.85*stepWater+.406*white,0.,1.);
   base*=1.-.51*soak;
   base=mix(base,vec3(.319,.37,.514)*(.853+.63*grit+.37*fine.x),white*(1.-.918*stepWater));
   rough=mix(rough,.214,soak*(1.-white));
   ss+=.094*soak;
  }
  vec3 R=reflect(-E,N);`);
};
for(let s of [-1,1]){
 for(let z of [-.721,1.097]){
  capSnow(station,s*3.679,.093,z,.921,.158,.044,4.1*s+z);
  capSnow(station,s*3.14,.094,z+.03,.523,.23,.031,2*s+z);
 }
 capSnow(station,s*2.716,.095,1.219,1.682,.14,.028,3.19*s);
 capSnow(station,s*1.926,.094,-.88,.781,.128,.022,1.275*s);
}
