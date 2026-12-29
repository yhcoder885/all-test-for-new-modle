// 车票柜面朝街道。木板和金属格栅在柜台中央围出交付票据的半圆口。
{
 const x=1.971,f=-.284,b=.84,w=1.279,z=(f+b)*.5;
 const body=0x573626,trim=0x693b21,creamPaper=0xe0c08d;
 const left=x-w*.5,right=x+w*.5;
 for(let side of [-1,1]){
  let u=x+side*(w*.5-.03);
  for(let t of [f,b]){
   beam(station,trim,u,1.262,t,.093,2.367,.107);
   plate(station,0x4e351f,u,.221,t,.112,.235,.119);
  }
  for(let i=0;i<7;i++)beam(station,stationGreen,u,1.252,z+(i-3)*.145,.052,2.286,.142);
  for(let y of [.301,1.126,2.25])beam(station,body,u, y,z,.089,.109,1.096);
  beam(station,trim,x+.283*side,.624,f-.052,.052,.693,.056);
 }
 // 内面的票架连在后门上。侧扇向站台开启，挂钩和门栓在外侧。
 beam(station,0x281d18,x,1.233,b-.025,w-.108,2.291,.046);
 for(let j=-4;j<=4;j++)beam(station,j%2?0x5d3622:0x593120,x+.122*j,1.218,b+.024,.12,2.194,.049);
 for(let k of [-1,1]){
  beam(station,0x3a2217,x+.543*k,1.238,b+.051,.091,2.307,.084);
  beam(station,0x694226,x,1.221+1.033*k,b+.058,1.135,.124,.081);
  plate(station,0x342622,x-.406,1.221+.811*k,b+.104,.352,.072,.023);
  Y(station,0x463930,x-.565,1.221+.811*k,b+.131,.022,.115,stationCuff,castMetal);
  for(let t of [-1,1])stud(station,x-.423+t*.133,1.221+.811*k,b+.117,.01,0x82552d);
 }
 beam(station,0x73482c,x,1.057,b+.063,1.037,.143,.066);
 plate(station,0x8a562f,x+.389,1.139,b+.098,.096,.231,.027);
 forged(station,brassPull,0xab7643,x+.389,1.172,b+.109,1,pi/2);
 for(let k of [-1,1])stud(station,x+.389,1.139+k*.093,b+.117,.007);
 for(let t of [1.408,1.886])beam(station,0x72462f,x,t,b+.06,.362,.031,.014);
 for(let k of [-1,1])beam(station,0x72462f,x+.167*k,1.647,b+.06,.028,.472,.014);
 // 消光黄铜工牌
 plate(station,0x805b38,x,1.653,b+.067,.283,.172,.027);
 for(let k of [-1,1])stud(station,x+k*.121,1.653,b+.083,.007,0x462e21);
 const badge=canvas(392,184,c=>{
  c.fillStyle="#93643a";c.fillRect(0,0,392,184);
  c.strokeStyle="#372817";c.lineWidth=4;c.strokeRect(5,5,382,174);
  c.fillStyle="#302115";c.textAlign="center";
  c.font="bold 58px Georgia,serif";c.fillText("STAFF",196,88);
  c.font="32px Georgia,serif";c.fillText("O N L Y",196,138);
 });
 mesh(station,new T.PlaneGeometry(.219,.119),basic(0xc3b79e,badge),x,1.653,b+.082);

 beam(station,0x392118,x,2.412,z,w+.046,.083,b-f+.19);
 beam(station,trim,x,2.476,z,w+.114,.067,b-f+.233);
 plate(station,0x7c542b,x,2.507,z,w+.139,.027,b-f+.261);
 for(let i=-4;i<=4;i++)beam(station,stationGreen,x+i*.126,.609,f,.125,.948,.082);
 for(let y of [.226,.987])beam(station,trim,x,y,f-.053,w+.033,.115,.061);
 beam(station,body,x,2.246,f,w-.041,.262,.094);
 waitingSign("TICKETS",x,2.255,f-.053,1.044,.19,pi);
 beam(station,trim,x,1.062,f+.124,w+.147,.087,.736);
 plate(station,0x885731,x,1.056,f-.248,w+.143,.034,.013);
 for(let side of [-1,1])beam(station,body,x+side*.516,.906,f-.102,.081,.317,.079,-.616);
 const slot=new T.TorusGeometry(.119,.013,8,14,pi);
 part(station,slot,0x966d36,x,1.169,f,1,1,1,0,0,0,castMetal);
 for(let n=-6;n<=6;n++){
  let h=abs(n)<=1?1.168+sqrt(.119**2-(n*.085)**2):1.105;
  Y(station,0x866641,x+n*.085,(h+2.132)*.5,f,.009,2.132-h,cyl,castMetal);
  plate(station,0x664939,x+n*.085,1.658,f,.032,.036,.034);
 }
 for(let k of [-1,1])Y(station,0x966d36,x+.119*k,1.135,f,.013,.091,cyl,castMetal);
 plate(station,0x7e5731,x,1.658,f,w-.101,.017,.019);
 plate(station,0x65492f,x,1.351,f,w-.101,.017,.019);
 // 内侧一排分格票架，铜夹和挂灯
 for(let j=0;j<4;j++)beam(station,0x493122,x,1.098+.193*j,b-.139,w-.124,.027,.216);
 for(let j=-3;j<=3;j++)beam(station,0x493122,x+j*.172,1.385,b-.139,.019,.576,.214);
 for(let i=0;i<18;i++){
  let u=x+((i%6)-2.5)*.172,y=1.115+Math.floor(i/6)*.193;
  const h=.089+.04*C(i*1.39);
  beam(station,i%3?0x916f49:0x4a6a61,u,y+h*.5,b-.157,.135,h,.113);
  for(let j=0;j<3;j++){
   let v=y+h*(j+.83)/3;
   beam(station,i%3?0x634326:0x313b38,u,v,b-.215,.127,.004,.008);
  }
  plate(station,0x714931,u,y+.04,b-.218,.03,.014,.02);
 }
 Y(station,bronze,x,2.202,.217,.009,.331,cyl,castMetal);
 part(station,shadeGeo,0xac6e31,x,2.021,.217,.173,.093,.173,0,0,0,castMetal);
 part(station,ceramic,0xffdfa2,x,1.967,.217,.057,.067,.057,0,0,0,bright);
 glow(station,x,1.939,.217,.504,amber);
 wick(x,1.925,29.64+.217,1.477);
 for(let q of [-1,1])beam(station,0x582e1c,x-.3,1.143+q*.027,f+.179,.237,.009,.336,0,.233);
 beam(station,0xad8358,x-.299,1.141,f+.177,.231,.047,.327,0,.233);
 Y(station,0x261f22,x+.36,1.162,f+.107,.054,.111,stationCuff,castMetal);
 Y(station,0x643f25,x+.36,1.217,f+.107,.046,.024,stationCuff,castMetal);
 block(x,29.64+z-.054,w*.5+.022,.68);
 // 公告板顶下沿封边，铆钉避开文字
 for(let k of [-1,1]){
  plate(station,0x987343,3.06,1.967+.455*k,-.203,.716,.019,.021);
  plate(station,0x987343,3.06+k*.347,1.967,-.203,.017,.911,.018);
  for(let r of [-1,1])stud(station,3.06+k*.347,1.967+.454*r,-.219,.008);
 }
}
// 风雪从街道一侧飘进来，长凳的上沿和鞋边踏板薄薄挂了一层。
{
 const x=-1.596,z=-.406,leg=0x31382e;
 const armBow=new T.TubeGeometry(new T.CatmullRomCurve3([
  V(0,.493,-.163),V(0,.617,-.137),V(0,.653,-.19),V(0,.687,-.197),
  V(0,.718,-.14),V(0,.725,.131),V(0,.748,.218)
 ]),18,.023,9);
 const castBack=new T.TubeGeometry(new T.CatmullRomCurve3([
  V(0,.252,-.181),V(0,.302,-.178),V(0,.391,-.14),V(0,.454,-.052),V(0,.46,.079),
  V(0,.51,.206),V(0,.595,.22),V(0,.794,.264),V(0,1.058,.283)
 ]),18,.026,9);
 const saddle=railStamp([[-269,488],[-229,458],[-47,442],[46,442],[231,458],[268,491],[268,534],[246,538],[198,535],[99,523],[0,519],[-99,523],[-198,535],[-245,538],[-269,535]],74);
 saddle.userData.tiny=false;
 for(let side of [-1,1]){
  let u=x+.654*side;
  for(let k of [-1,1]){
   Y(station,leg,u,.296,z+k*.181,.027,.371,stationCuff,castMetal);
   for(let y of [.154,.186,.376])Y(station,0x625038,u,y,z+k*.181,.034,.024,stationCuff,castMetal);
   plate(station,0x5d4631,u,.112,z+k*.201,.089,.042,.124);
   Y(station,0x956539,u,.133,z+k*.235,.012,.013,plateBolt,castMetal);
  }
  Y(station,0x404432,u,.273,z-.181,.037,.061,stationCuff,castMetal);
  Y(station,0x715235,u,.301,z-.181,.038,.008,stationCuff,castMetal);
  part(station,saddle,leg,u,0,z,1,1,1,0,0,0,castMetal);
  part(station,castBack,leg,u,0,z,1,1,1,0,0,0,castMetal);
  part(station,armBow,leg,u,0,z,1,1,1,0,0,0,castMetal);
  beam(station,0x785236,u,.763,z+.036,.084,.053,.397);
  for(let k of [-1,1])stud(station,u,.789,z+.036+.131*k,.007,0xb99461);
  capSnow(station,u,.798,z+.117,.065,.141,.018,4.69+side);
 }
 for(let j=-2;j<=2;j++){
  const f=z+.101*j,y=.546+.004*j*j;
  beam(station,0x795237,x,y,f,1.714,.057,.098,.01*j);
  for(let k of [-1,1])stud(station,x+.654*k,y+.029,f,.009,0x5d3e28);
 }
 for(let n=0;n<3;n++){
  const y=.714+n*.148,f=z+.182+n*.022;
  beam(station,0x795237,x,y,f,1.715,.139,.061,.149);
  for(let k of [-1,1])stud(station,x+.654*k,y,f-.031,.01,0x7e5229);
 }
 capSnow(station,x+.171,1.078,z+.244,1.284,.079,.036,1);
 capSnow(station,x-.534,.589,z-.21,.31,.091,.016,1.34);
 capSnow(station,x-.476,.589,z-.214,.139,.087,.025,1.28);
 plate(station,leg,x,.282,z,1.326,.056,.042);
 for(let k of [-1,1])plate(station,leg,x+.654*k,.282,z,.048,.056,.356);
 block(x,29.64+z+.019,.867,.297);
}
