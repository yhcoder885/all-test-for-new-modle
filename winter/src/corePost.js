// 雪松镇的铸铁邮筒，筒宽 55 厘米。前门和筒体各自闭合，投信口直通内侧的斜槽。
// 翻片、信封分别以轴套和折面为基准，开合期间仍然受橱窗与煤气灯照亮。
const mailbox=group(world,4.22,0,17.57);
mailbox.rotation.y=-pi/2;
block(4.22,17.57,.39,.392);
const flap=group(mailbox,0,1.196,.306),slip=group(mailbox,0,1.136,.174);
let mailCycle=-50,mailShownAt=-60;
{
 const box=new Workshop(),hinge=new Workshop(),paper=new Workshop();
 const red=0xa51020,cherry=0x8d1621,lacquer=0xb91823,iron=0x292c32,oxide=0x431518,black=0x171315,gilt=0xd6a051;
 const r=.273;
 box.coat(iron,2).turn([[0,-.041],[.331,-.041],[.334,.038],[.331,.046],[.325,.05],[.301,.05],[.298,.053],[.298,.074],[.315,.085],[.316,.092],
  [.313,.098],[.301,.103],[.298,.108],[.294,.116],[.286,.227],[.287,.248],[.297,.257],[.301,.265],[.301,.269],[.297,.277],
  [.293,.279],[.282,.28],[.278,.285],[.277,.295],[.274,.299],[.223,.299],[.223,.198],[.008,.186],[0,-.041]],96);
 box.coat(0x6c4430,2).turn([[.285,.242],[.29,.244],[.29,.249],[.286,.251]],80);
 // 外板两侧 16 mm 壁厚，前门两边留胶缝。门顶和门槛向内折，雨水沿框外流。
 function wall(r,y0,y1,a,b,thick=.018,tint=red,n=38){
   box.coat(tint).turn([[r-thick,y0],[r-.003,y0],[r,y0+.002],[r,y1-.002],[r-.003,y1],[r-thick,y1]],n,0,0,0,0,0,0,a,b-a);
   box.coat(0x37171a).turn([[r-thick,y1],[r-thick,y0]],n,0,0,0,0,0,0,a,b-a);
   if(b-a>6.28)return;
   for(let k of [a,b])box.coat(tint).surface(1,1,(u,v)=>{
    let t=mix(r-thick,r,u);return [t*S(k),mix(y0,y1,v),t*C(k),.36+.64*u];
   },k===a);
 }
 wall(r,.288,.329,0,tau,.027,cherry,96);
 wall(r,.325,1.297,.958,tau-.958,.019,red,71);
 wall(r,1.257,1.317,0,tau,.022,cherry,96);
 wall(r-.002,.332,1.066,-.941,.941,.021,lacquer);
 wall(r-.002,1.06,1.23,-.941,-.70,.021,lacquer,7);
 wall(r-.002,1.06,1.23,.70,.941,.021,lacquer,7);
 wall(r-.002,1.222,1.254,-.941,.941,.021,lacquer);
 for(let side of [-1,1]){
  const a=side*.951;
  box.coat(oxide).board(.245*S(a),.792,.245*C(a),.052,.929,.018,.003,0,a);
  box.coat(cherry).board(.272*S(a),.79,.272*C(a),.021,.929,.019,.004,0,a);
 }
 for(let j=0;j<4;j++){
  let u=pi*.25+j*pi*.5;
  let x=.316*S(u),z=.316*C(u);
  box.coat(0x2b2327,2,1).turn([[0,.037],[.015,.037],[.015,.049],[.013,.051],[0,.051]],22,x,0,z);
  box.coat(0x544638,2,1).turn([[.012,.049],[.011,.059],[.009,.061],[0,.061]],6,x,0,z);
 }
 // 大帽口原是铸件，局部磨光。齿饰从两根环线之间长出，盖顶略鼓。
 box.coat(cherry).turn([[.19,1.285],[.27,1.285],[.279,1.288],[.283,1.295],[.284,1.308],[.29,1.313],[.302,1.326],
 [.304,1.337],[.307,1.342],[.326,1.343],[.33,1.349],[.331,1.36],[.324,1.367],[.323,1.417],[.348,1.419],[.351,1.426],
 [.351,1.433],[.348,1.437],[.313,1.446],[.237,1.465],[.129,1.482],[0,1.491]],96);
 box.coat(0x611827).turn([[.27,1.272],[.278,1.275],[.28,1.278],[.274,1.283]],96);
 box.coat(0xc48b47,1).turn([[.278,1.29],[.281,1.293],[.281,1.298],[.28,1.301]],96);
 box.coat(lacquer,0,1);
 for(let j=0;j<48;j++){
  let a=j*tau/48;
  box.board(.325*S(a),1.392,.325*C(a),.022,.054,.017,.004,0,a);
 }
 // 能托雪的帽面。局部堆厚、熔退和溢边保持不同频段，弧面两端缝合。
 const frostPath=[[.025,1.469],[.237,1.447],[.318,1.44],[.34,1.439],[.347,1.445],[.346,1.46],[.341,1.469],[.323,1.48],
 [.295,1.492],[.242,1.512],[.163,1.531],[.099,1.54],[.051,1.542],[0,1.542]];
 box.coat(0xe3effe,3).surface(116,frostPath.length-1,(u,v,i,j)=>{
   let a=u*tau,[r,y]=frostPath[j],x=S(a)*r,z=C(a)*r;
   let wave=.48*S(3*a+.4)+.243*S(9*a+1.84)+.167*S(17*a-.7)+.114*C(32*a);
   let drift=.24*C(4*a-.58)+.49*S(6*a+.66)+.22*S(13*a)+.124*C(38*a+.52);
   let face=smooth((j-1)/3),edge=face*smooth((10-j)/4);
   let k=r+edge*(.019*wave+.016*drift-.013);
   y+=face*(.016*drift*edge+.005*S(17*x-21*z)*C(z*14)+.0023*S(31*z+41*x)+.004*wave*r);
   return [k*S(a),y,k*C(a),.522+.478*smooth((j-3)/3)];
 },false,true);
 // 投信口内衬、导纸板和接收袋。黑色只给内腔底部，斜视能看见侧壁和后槽。
 box.coat(black,2).board(0,1.133,.074,.382,.213,.036,.012);
 box.coat(0x3f2825,2).board(0,1.082,.207,.36,.013,.251,.004,.045);
 for(let s of [-1,1])box.coat(oxide).board(s*.178,1.144,.211,.026,.177,.256,.007);
 box.coat(red).board(0,1.23,.237,.384,.044,.19,.009);
 for(let s of [-1,1]){
  box.coat(cherry).board(s*.178,1.143,.264,.053,.158,.142,.009,0,.096*s);
  box.coat(0xc72129).board(s*.178,1.135,.333,.037,.139,.027,.006);
  box.coat(0x69402a,1,1).button(s*.178,1.093,.347,.006,.006,.0035,12);
 }
 box.coat(red).board(0,1.065,.272,.378,.045,.149,.009);
 box.coat(lacquer).board(0,1.072,.341,.399,.023,.034,.007);
 box.coat(0x82512f,1).board(0,1.083,.329,.332,.009,.04,.004);
 box.coat(cherry).board(0,1.231,.293,.411,.032,.154,.012,.116);
 box.coat(lacquer).board(0,1.22,.37,.421,.026,.028,.009,.074);
 box.coat(0x56151a).board(0,1.21,.302,.34,.016,.052,.004);
 box.coat(0xdfebff,3).surface(56,9,(u,v)=>{
  let fall=Math.pow(Math.max(.0,S(u*pi)),.54)*Math.pow(Math.max(.0,S(v*pi)),.51);
  let x=(u-.46)*.351,z=.267+v*.109+.004*S(16*u);
  return [x,1.253-.124*(z-.223)+.014*fall+.0031*C(41*u)+.001*S(27*v),z,.73+.23*fall];
 },true);
 // 黄铜轴上套筒交错固定，中央三节随盖板摆动。销头略凸。
 box.coat(iron,2).turn([[0,-.196],[.006,-.196],[.006,.196],[0,.196]],16,0,1.196,.338,0,0,pi/2);
 for(let k=-3;k<=3;k++){
  let target=k%2?box:hinge,b=k%2;
  target.coat(k%2?0x86502f:0xb08248,1).turn([[.007,-.023],[.011,-.022],[.011,.022],[.007,.023]],20,k*.048,b?1.196:0,b?.338:0,0,0,pi/2);
 }
 hinge.coat(0x865435,1).board(0,-.053,0,.311,.098,.007,.002);
 hinge.coat(0xbc8546,1).board(0,-.053,.003,.294,.083,.006,.002);
 hinge.coat(0xdba35d,1).board(0,-.098,.004,.309,.008,.011,.002);
 for(let x of [-.132,.132])hinge.coat(0x754122,1,1).button(x,-.044,.008,.004,.004,.002);
 // 外铰链、门扇下沿的收边和锁眼防雨罩。
 for(let y of [.465,.912]){
  let a=-.954,x=.29*S(a),z=.29*C(a);
  for(let k of [-1,0,1]){
   let b=k*.042;
   box.coat(k?cherry:red).turn([[.009,-.02],[.017,-.018],[.017,.018],[.01,.02]],18,x,y+b,z);
   box.coat(red).board(x+(k?-.017:.017),y+b,z+(k?-.021:.022),.055,.032,.019,.004,0,a);
  }
  box.coat(0x584138,2,1).turn([[.011,-.069],[.01,.066],[.008,.071],[0,.072]],14,x,y,z);
 }
 let lock=.781;
 function keyPiece(distance,y,rd,deep,metalColor,finish){
  const d=.271+distance;
  box.coat(metalColor,finish).turn([[0,0],[rd*.94,0],[rd,.004],[rd,deep-.003],[rd*.85,deep],[0,deep]],30,d*S(lock),y,d*C(lock),pi/2,lock);
 }
 keyPiece(-.003,.682,.036,.016,cherry,0);
 keyPiece(.012,.682,.026,.016,0x8f6235,1);
 keyPiece(.026,.682,.019,.008,gilt,1);
 keyPiece(.033,.686,.0062,.004,black,2);
 box.coat(black,2,1).board(.307*S(lock),.678,.307*C(lock),.006,.015,.002,.0007,0,lock);
 for(let y of [.363,1.021])box.coat(cherry).turn([[.269,y-.009],[.277,y-.006],[.278,y+.005],[.269,y+.009]],39,0,0,0,0,0,0,-.932,1.864);
 // 烤瓷时刻牌贴合圆柱曲率，螺丝、边框和实物镀金雪纹都在独立深度上。
 const plaque=canvas(768,768,(ctx,w,h)=>{
  ctx.fillStyle='#f2e6c6';ctx.fillRect(0,0,w,h);
  ctx.strokeStyle='#22322d';ctx.lineWidth=6;ctx.strokeRect(24,24,w-48,h-48);
  ctx.lineWidth=2;ctx.strokeRect(38,38,w-76,h-76);
  ctx.fillStyle='#122f31';ctx.fillRect(48,48,w-96,209);
  ctx.fillStyle='#fbefcc';ctx.textAlign='center';
  ctx.font='bold 73px Georgia,serif';ctx.fillText('EVERGREEN',384,147);
  ctx.font='bold 58px Georgia,serif';ctx.fillText('P O S T',384,218);
  ctx.fillStyle='#762b22';ctx.font='bold 39px Georgia,serif';ctx.fillText('COLLECTIONS',384,331);
  ctx.fillStyle='#253133';ctx.font='bold 76px Georgia,serif';
  ctx.fillText('8.30   ·   14.00',384,428);
  ctx.fillText('17.30   ·   21.00',384,521);
  ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(139,570);ctx.lineTo(629,570);ctx.stroke();
  ctx.font='italic 42px Georgia,serif';ctx.fillText('Winter service',384,636);
  ctx.font='bold 30px Georgia,serif';ctx.fillText('No. 07     /     STATION ROAD',384,698);
 });
 plaque.colorSpace=T.SRGBColorSpace;plaque.anisotropy=onCPU?1:4;craftLabel.value=plaque;
 const y=.835;
 function stripMat(tint,kind,r0,r1,y0,y1,a){
  box.coat(tint,kind).turn([[r0,y0],[r1-.002,y0],[r1,y0+.002],[r1,y1-.002],[r1-.002,y1],[r0,y1]],31,0,0,0,0,0,0,-a,2*a);
 }
 stripMat(cherry,0,.269,.281,y-.151,y+.151,.546);
 stripMat(0x54161b,0,.279,.286,y-.139,y+.139,.485);
 box.coat(0xfffdf9,5).surface(34,6,(u,v)=>{
  let a=.915*(u-.5);return [.287*S(a),y+.259*(v-.5),.287*C(a),1,u,v];
 });
 for(let s of [-1,1]){
  stripMat(lacquer,0,.272,.293,y+.136*s-.01,y+.136*s+.01,.532);
  let a=.494*s;
  box.coat(lacquer).board(.285*S(a),y,.285*C(a),.018,.278,.017,.004,0,a);
  for(let d of [-1,1]){
   let a=.522*s;
   box.coat(0x633c2e,2,1).button(.293*S(a),y+.12*d,.293*C(a),.006,.006,.0043);
  }
 }
 // 以同一枚星印贯穿桌上的信、投递口与树下的回信。
 const ornament=(x,y)=>[x,.516+y,Math.sqrt(.274*.274-x*x)];
 if(typeof winterRays==='function')winterRays(([x,y],[u,v],w)=>{
  box.coat(gilt,1,1).line([ornament(x*.082,y*.082),ornament(u*.082,v*.082)],w*.042,2,6);
 });
 box.coat(gilt,1).line(Array.from({length:64},(_,j)=>ornament(.099*S(j*tau/64),.099*C(j*tau/64))),.0027,64,6,true);
 box.coat(0xf8bd65,1).button(0,.516,.275,.012,.012,.006,14);
 // 铸口向弯曲的门板内收，根部用拔模角接回圆弧，封住侧帮。
 for(let i=0;i<box.p.length;i+=3){
   let y=box.p[i+1];
   if(y>1.036&&y<1.259&&box.p[i+2]>.265)box.p[i+2]-=.032*smooth((box.p[i+2]-.265)/.068);
 }
 box.finish(mailbox,'Evergreen · 07',craftMaterial,.0067);
 hinge.finish(flap,'回信口',craftMaterial,.003);
 // 封舌折线有实际纸厚。滑出过程中最里端始终留在导纸板上。
 paper.coat(0xf5e6c3,4).board(0,0,0,.212,.0032,.135,.00096);
 paper.coat(0xc7956a,4).board(0,-.0009,-.001,.211,.0017,.134,.00044);
 paper.coat(0xffeacc,4).surface(24,4,(u,v)=>{
  let x=(u-.5)*.209,z=.0668-(1.-v)*(.074-.066*abs(2*u-1));
  return [x,.00196+.00167*(1.-v),z];
 },true);
 for(let s of [-1,1])paper.coat(0xb09367,4,1).line([[s*.102,.0025,.062],[s*.053,.00295,.025],[s*.009,.0033,-.0017]],.00069,8,4);
 paper.finish(slip,'折叠的信封',craftMaterial,.002);
 if(typeof winterSeal==='function'){
  const seal=winterSeal(.0173);
  seal.rotation.x=-pi/2;seal.position.set(0,.00332,-.002);
  slip.add(seal);
 }else{
  const wax=new Workshop();
  wax.coat(0x8e1c1d).button(0,.0034,-.002,.016,.004,.016,23).finish(slip,'印蜡');
 }
 slip.visible=false;
}
