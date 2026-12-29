// 小站双坡雨棚。承重柱落在铺面的基础上，柱顶前后各有托梁和拱形支架。
const station=group(world,0,0,29.64);
const stationBase=lathe([[.05,.087],[.243,.087],[.255,.119],[.249,.147],[.223,.162],[.197,.239],[.144,.768],[.156,.783],[.18,.846],[.16,.881],[.137,.89],[.116,.904],[.11,.982]],28);
const stationCap=lathe([[.097,2.826],[.149,2.842],[.159,2.89],[.143,2.919],[.166,2.967],[.18,2.973],[.18,3.016],[.116,3.031]],24);
const stationBrace=new T.TorusGeometry(1,.045,6,15,pi*.5);
const stationCuff=new T.CylinderGeometry(1,1,1,18);
const stationFoot=lathe([[.031,.09],[.074,.091],[.076,.098],[.069,.106],[.064,.115],[.058,.126],[.051,.167],[.05,.179],[.054,.184],[.055,.191],[.047,.198],[.028,.2]],15);
const stationBulge=lathe([[.026,-.081],[.038,-.071],[.04,-.061],[.037,-.05],[.044,-.041],[.049,-.027],[.046,-.019],[.037,-.011],[.004,-.005]],12);
const stationGreen=0x223d38;
function waitingSign(txt,x,y,z,w,h,a=0){
 const ticket=txt==="TICKETS";
 let m=canvas(1152,230,c=>{
  c.fillStyle="#153a37";c.fillRect(0,0,1152,230);
  c.lineWidth=5;c.strokeStyle="#dfbb78";c.strokeRect(12,12,1128,206);
  c.lineWidth=2;c.strokeRect(21,21,1110,188);
  c.textAlign="center";c.fillStyle="#f1deaa";
  c.font=(ticket?"bold 132px":"bold 94px")+" Georgia,serif";
  c.fillText(txt.split('').join(' '),576,ticket?161:132,ticket?948:784);
  if(!ticket){
   c.font="bold 37px Georgia,serif";c.fillText("P L A T F O R M     •    2 4",576,185);
   for(let k of [-1,1]){
    c.beginPath();c.moveTo(576+k*246,171);c.lineTo(576+k*419,171);c.stroke();
   }
  }
 });
 m.anisotropy=4;
 const paint=basic(0xe1c9aa,m);
 paint.customProgramCacheKey=()=>"waitingRoom";
 paint.onBeforeCompile=sh=>{
  Object.assign(sh.uniforms,{tarnish:texset.snow_02_diff,pore:texset.wood_table_diff});
  sh.vertexShader="varying vec3 sight;varying vec2 enamel;\n"+sh.vertexShader.replace("#include <begin_vertex>",`
   #include <begin_vertex>
   sight=(cameraPosition-(modelMatrix*vec4(position,1.)).xyz)*mat3(modelMatrix);
   enamel=uv;
  `);
  sh.fragmentShader="varying vec3 sight;varying vec2 enamel;uniform sampler2D tarnish,pore;\n"+sh.fragmentShader.replace("#include <opaque_fragment>",`
   float gilding=smoothstep(.167,.523,outgoingLight.r);
   vec2 st=enamel*vec2(3.617,.887);
   float grain=texture2D(pore,st*vec2(.53,2.01)).r;
   float salt=texture2D(tarnish,st*3.17).r-.628;
   vec3 R=reflect(-normalize(sight),normalize(vec3(.063*salt,.062*grain,1.)));
   float glint=pow(max(0.,dot(R,normalize(vec3(.29,.163,.89)))),19.);
   float lip=1.-smoothstep(.008,.123,1.-enamel.y);
   float abrasion=.839+.373*grain+.716*salt;
   outgoingLight*=abrasion*(1.-.546*lip);
   outgoingLight+=vec3(.322,.204,.069)*glint*(.064+gilding);
   #include <opaque_fragment>`);
 };
 mesh(station,new T.PlaneGeometry(w,h),paint,x,y,z).rotation.y=a;
}
for(let side of [-1,1]){
 const x=side*3.06;
 forged(station,stationBase,0x342e29,x,0,0);
 forged(station,stationCap,0x8a6841,x,0,0);
 Y(station,stationGreen,x,2.33,0,.121,3.139,stationCuff,castMetal);
 for(let j=0;j<12;j++){
  let a=j*tau/12;
  Y(station,0x353d34,x+.122*S(a),1.89,.122*C(a),.011,1.919,cyl,castMetal);
 }
 for(let y of [.197,.794,.897,1.009,2.823,3.068,3.841])
  Y(station,y>3?0x624125:0xac7b47,x,y,0,y<.8?.226:.147,.035,stationCuff,castMetal);
 for(let k of [-1,1]){
  plate(station,stationGreen,x,3.876,k*.486,.147,.11,1.149);
  part(station,stationBrace,0x3d463c,x,3.01,.889*k,.779,.838,.72,0,k*pi*.5,0,castMetal);
 }
 part(station,stationBrace,0x32433c,x-1.019*side,2.961,0,.913,.905,.82,0,side<0?pi:0,0,castMetal);
 plate(station,0x794726,x-1.018*side,3.858,0,.206,.048,.196);
 for(let j=0;j<3;j++){
  let a=.331+j*.211,u=x-side*(1.019-.913*C(a)),y=2.961+.905*S(a);
  let dist=3.855-y;
  plate(station,stationGreen,u,y+dist*.5,0,.034,dist,.046);
  for(let k of [-1,1])plate(station,0x8f653b,u,y+dist*(.5+.315*k),0,.048,.039,.069);
 }
 plate(station,0x634932,x+.32*side,3.036,0,.767,.068,.078);
 lantern(station,x+.63*side,2.417,0,1.114);
 plate(station,0x5c412e,x+.63*side,2.965,0,.036,.274,.036);
 block(x,29.64,.274,.257);
 shade(x,29.64,2.6,"#ff9d47da");
 const rear=.78;
 for(let j=0;j<5;j++){
  let u=side*(3.127+j*.236);
  Y(station,stationGreen,u,.513,rear,.031,.841,stationCuff,castMetal);
  forged(station,stationFoot,0x725035,u,0,rear);
  for(let k of [-1,1])stud(station,u,.099,rear+.063*k,.007,0x382a1c);
  forged(station,stationBulge,0x805939,u,.966,rear);
  stud(station,u,.963,rear,.049,0x866947);
 }
 for(let y of [.276,.861])plate(station,stationGreen,side*3.603,y,rear,1.081,.066,.069);
 beam(station,0x785631,side*3.603,.911,rear,1.093,.042,.086);
 capSnow(station,side*3.589,.937,rear,.923,.089,.019,x);
 block(side*3.608,29.64+rear,.535,.079);
}
beam(station,0x5a3827,0,3.95,0,7.621,.189,.318);
for(let x of [-1.32,1.32]){
 plate(station,0x3c3125,x,3.763,0,.054,.437,.067);
 for(let j of [-1,1])plate(station,0x975c31,x,3.662,j*.1,.136,.107,.049);
}
beam(station,stationGreen,0,3.33,0,3.996,.777,.181);
for(let s of [-1,1]){
 waitingSign("EVERGREEN",0,3.33,.097*s,3.916,.707,s<0?pi:0);
 beam(station,0x674326,0,3.33+s*.381,0,4.082,.052,.223);
 plate(station,0xa67440,1.978*s,3.327,0,.039,.713,.197);
 for(let u of [-1,1])stud(station,1.834*s,3.325,u*.104,.022,0xa47b46);
}
holidayChain(station,V(-3.4,3.862,-.981),V(3.4,3.862,-.981),.227,56,-1);
// 燕尾垂板，单件挤出轮廓，分缝交替错开。
const valanceOutline=new T.Shape();
valanceOutline.moveTo(-3.789,0);valanceOutline.lineTo(3.789,0);
for(let j=0;j<34;j++){
 let r=3.789-j*.22288;
 valanceOutline.lineTo(r,-.217);valanceOutline.lineTo(r-.112,-.154);
 valanceOutline.lineTo(r-.217,-.217);valanceOutline.lineTo(r-.219,-.083);
}
valanceOutline.closePath();
const valancePiece=new T.ExtrudeGeometry(valanceOutline,{bevelEnabled:false,depth:.038});
for(let s of [-1,1]){
 part(station,valancePiece,0x6e3c29,0,3.957,s*.986,1,1,1,0,0,0,castMetal);
 beam(station,0x483027,0,3.934,s*.962,7.688,.151,.128);
 beam(station,0x533928,0,4.126,s*.51,7.734,.097,1.142,.252*s);
 plate(station,0x604436,0,3.967,s*1.065,7.799,.091,.049,.242*s);
 for(let x of [-3.71,-3.06,-2.28,-1.51,-.755,0,.755,1.51,2.28,3.06,3.71]){
  beam(station,0x70472d,x,4.049,s*.51,.097,.12,1.135,.252*s);
 }
 for(let x of [-3.06,3.06])beam(station,0x694531,x,3.902,0,.16,.146,2.106);
}
const canopySnow=new T.BufferGeometry().copy(new T.PlaneGeometry(7.86,2.26,39,18));
{
 const p=canopySnow.attributes.position;
 for(let i=0;i<p.count;i++){
  let x=p.getX(i),z=-p.getY(i),edge=abs(z)>1.12||abs(x)>3.92;
  let h=.137+.034*S(3.74*x-.69*z)+.028*C(1.12*x+5*z)+.011*S(17*z+7*x);
  p.setXYZ(i,x*(1+.003*C(9*z)),4.327-.258*abs(z)+(edge?-.044:h),z*(1+.007*S(8*x)));
 }
 canopySnow.computeVertexNormals();
}
part(station,canopySnow,snow,0,0,0,1,1,1,0,0,0,snowSkin);
// 防滑边条退在轨道动态净空内侧，板端随曲线收回。
for(let i=-17;i<=17;i++){
 const x=i*.246,L=2.39-.018*x*x;
 beam(station,i%3?0x926348:0x785038,x,.047,.211,L,.093,.24,0,pi/2,0,deckOak);
 for(let k of [-1,1]){
  stud(station,x,.091,.21+k*(L*.5-.074),.012,0x342c28);
  plate(station,k>0?0x885b32:0x615045,x,.091,.211+k*(L*.5-.136),.239,.011,.061);
  for(let b of [-1,1])plate(station,0x3c322b,x,.096,.211+k*(L*.5-.136)+.012*b,.234,.006,.008);
 }
}
for(let i=-3;i<=3;i++)beam(station,0x685448,i*.493,.019,-1.063,.491,.059,.211,.204,0,0,sandstone);
