// 钟楼拱门和悬挂的黄铜钟
{
 const arch=wedgeBlock(17,1.287,1.658,.252,.011);
 const key=wedgeBlock(17,1.243,1.777,.344,.013);
 arcCourse(church,0,2.788,2.44,arch,17,archPalette,key,4.52);
 const archivolt=new T.TorusGeometry(1.716,.066,7,34,pi);
 part(church,archivolt,0x917a60,0,2.788,2.532,1,1,1,0,0,0,roughStone);
 const upperPanel=new T.Shape();
 upperPanel.moveTo(-1.281,2.416);upperPanel.lineTo(1.281,2.416);
 upperPanel.lineTo(1.281,2.792);upperPanel.absarc(0,2.792,1.281,0,pi,false);
 upperPanel.lineTo(-1.281,2.416);upperPanel.closePath();
 const face=new T.ShapeGeometry(upperPanel,24),a=face.attributes;
 for(let j=0;j<a.uv.count;j++)a.uv.setXY(j,a.position.getX(j)/2.562+.5,(a.position.getY(j)-2.416)/1.657);
 part(church,face,0xffffff,0,0,2.317,1,1,1,0,0,0,spandrelGlass);
 for(let j=-5;j<=5;j++){
  const x=.217*j,h=sqrt(1.274**2-x*x);
  beam(church,0x4d2f1d,x,2.605+h*.5,2.363,.061,h+.349,.104);
 }
 for(let y of [2.511,2.788])beam(church,0x5c341b,0,y,2.374,2.61,.123,.165);
 beam(church,0x503621,0,2.041,2.225,2.622,4.128,.108);
 // 中间双扇木门。锻铁门带和轴座在门框侧咬合，拉环从铜底片凸出。
 for(let k of [-1,1]){
  let x=k*.578;
  for(let j=0;j<8;j++)ashlar(church,j%2?0x98826c:0x8b7663,k*1.466,.173+.348*j,2.505,.367,.341,.424);
  ashlar(church,0xb19a7f,k*1.467,2.746,2.509,.492,.133,.501);
  ashlar(church,0xa6937e,k*1.467,.328,2.513,.466,.621,.513);
  for(let y of [.638,.737])ashlar(church,0x867260,k*1.467,y,2.546,.477,.069,.457);
  beam(church,0x4f2c1d,k*1.196,1.319,2.382,.193,2.443,.203);
  beam(church,0x784722,k*1.111,1.294,2.466,.058,2.524,.114);
  beam(church,0x372117,k*1.257,1.319,2.453,.046,2.477,.074);
  for(let j=-3;j<=3;j++){
   beam(church,0x673628,x+j*.149,1.294,2.342,.148,2.326,.074);
  }
  for(let u of [-1,1])beam(church,0x2d4035,x+u*.479,1.27,2.378,.152,2.291,.089);
  for(let y of [.243,1.074,2.319])beam(church,0x324537,x,y,2.382,.852,.178,.097);
  for(let y of [.54,2.092]){
   plate(church,0x39261a,k*.766,y,2.459,.726,.093,.044);
   for(let j=0;j<3;j++)stud(church,k*(.47+j*.23),y,2.492,.019,0x81613f);
   Y(church,0x312421,k*1.097,y,2.471,.039,.228,padlockDie,castMetal);
   for(let sign of [-1,1]){
    Y(church,0x7a582e,k*1.097,y+.096*sign,2.471,.046,.021,padlockDie,castMetal);
    plate(church,0x483428,k*.436,y+sign*.052,2.464,.209,.033,.036,0,0,k*sign*-.624);
   }
   stud(church,k*.358,y,2.464,.037,0x865530);
  }
  plate(church,0x7c582f,k*.207,1.177,2.446,.143,.286,.047);
  for(let h of [1.071,1.271])for(let t of [-1,1])stud(church,k*.207+t*.048,h,2.479,.009);
  stud(church,k*.207,1.227,2.497,.052,0xa87c42);
  part(church,slingRing,0xc3904f,k*.207,1.155,2.512,.089,.099,.246,-.159,0,0,castMetal);
  plate(church,0x261a15,k*.207,1.106,2.473,.013,.037,.009);
  // 灯臂锚在拱肩以外的砖垛上。
  let u=1.971*k;
  plate(church,0x3c3027,u,2.49,2.574,.189,.593,.191);
  plate(church,0x573722,u,2.836,2.801,.066,.072,.655);
  plate(church,0x69452a,u,2.698,2.759,.037,.049,.416,-.583);
  plate(church,0x75512d,u,2.782,3.056,.046,.173,.047);
  for(let y of [2.321,2.673])stud(church,u,y,2.677,.023);
  lantern(church,u,2.121,3.056,1.316);
 }
 ashlar(church,0x8b745f,0,.063,2.716,2.69,.134,1.194);
 ashlar(church,0x6d594a,0,.044,3.384,2.883,.091,.339);
 plate(church,0x9e7241,0,.134,2.438,2.138,.018,.121);
 block(8,-9+3.127,1.614,.227);
 beam(church,0x553323,0,4.028,2.979,1.881,.392,.147);
 for(let k of [-1,1]){
  beam(church,0x4e2a1c,k*.701,4.018,2.684,.101,.165,.618);
  stud(church,k*.884,4.026,3.068,.019,0x9f8042);
  plate(church,0x8c572f,0,4.026+k*.194,2.976,1.934,.037,.186);
 }
 label(church,"BELL TOWER",0,4.026,3.057,1.716,.339);
 capSnow(church,.114,4.249,2.976,1.473,.159,.086,7.11);
 for(let k of [-1,1]){
  beam(church,0x6a4026,k*.479,3.639,2.786,.128,.147,.981);
  beam(church,0x623926,k*.479,3.348,2.652,.101,.096,.822,-.782);
  plate(church,0x804c2a,k*.479,3.63,3.139,.163,.191,.135);
  stud(church,k*.479,3.629,3.291,.025,0x835b3d);
 }
 beam(church,0x5f3920,0,3.659,3.165,1.161,.157,.149);
 plate(church,0x673c21,0,3.623,3.165,.163,.214,.193);
 part(church,clockAxle,0x986336,0,3.519,3.165,.048,.267,.048,pi*.5,0,0,castMetal);
 // 钟房向内收进的吊灯，链节落在横梁内缘，避开上钟摆动扫过的空间。
 for(let s of [-1,1])for(let k of [-1,1]){
  const x=.776*s,z=1.826*k;
  beam(church,0x493024,x,14.468,z,.131,.103,.689);
  Y(church,0x54402e,x,14.219,z,.012,.482,cyl,castMetal);
  Y(church,0x765435,x,14.064,z,.073,.065,padlockDie,castMetal);
  part(church,shadeGeo,0x985a31,x,14.01,z,.169,.13,.169,0,0,0,castMetal);
  part(church,ceramic,0xffd989,x,13.926,z,.081,.108,.081,0,0,0,bright);
  glow(church,x,13.908,z,.827,0xffad53);
  wick(8+x,13.871,z-9,2.675);
 }
}
const bronzeBell=group(church,0,3.519,3.165);
part(bronzeBell,slingRing,0xad763c,0,-.041,0,.064,.094,.224,0,0,0,castMetal);
const porchCasting=lathe([[0,-.204],[.159,-.231],[.192,-.289],[.209,-.472],[.246,-.606],[.306,-.657],[.367,-.699],[.393,-.707],[.417,-.709],[.433,-.692],[.427,-.677],[.401,-.647],[.392,-.639],[.393,-.628],[.373,-.623],[.359,-.599],[.372,-.596],[.362,-.58],[.342,-.577],[.31,-.563],[.289,-.508],[.227,-.233],[.215,-.188],[.181,-.155],[.092,-.135],[.076,-.112],[.032,-.108],[0,-.109]],48);
part(bronzeBell,porchCasting,0x9f6d37,0,0,0,1,1,1,0,0,0,chimeBronze);
const pendulum=group(bronzeBell,0,-.222,0);
Y(pendulum,0x846134,0,-.267,0,.026,.557,cyl,castMetal);
part(pendulum,clapperBob,0x79572e,0,-.539,0,.082,.082,.082,0,0,0,chimeBronze);
// 钟冠内的吊耳夹住钟舌上端，横销穿过两耳，轴线与摆动平面垂直。
for(let [mount,y,r] of [[towerYoke,-.343,.049],[bronzeBell,-.222,.027]]){
 part(mount,cyl,0x866343,0,y+.48*r,0,r*2.694,.726*r,r*2.694,0,0,0,castMetal);
 for(let s of [-1,1]){
  part(mount,cyl,0x715337,0,y+.33*r,s*1.53*r,r*1.56,1.091*r,r*1.56,pi*.5,0,0,castMetal);
  part(mount,cyl,0xac7f38,0,y,s*2.077*r,.931*r,.37*r,.931*r,pi*.5,0,0,castMetal);
 }
 part(mount,cyl,0x3c271f,0,y,0,.667*r,4.78*r,.667*r,pi*.5,0,0,castMetal);
}
