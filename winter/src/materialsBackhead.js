// 驾驶室按前墙锅炉尾板、下方炉门、中部阀组与水位计、上方压力计及后壁煤仓排列。
function firingDeck(g){
 const brass=0xb88750;
 const cross=(x,y,z,r,d,c)=>machinePart(g,turnedWheel,c,x,y,z,r,d,r,0,0,pi*.5);
 // 走台铺木，侧围板与窗框间有回折压边。座椅下的储物箱支在地板上。
 for(let j=-5;j<=5;j++)machineBox(g,j%2?0x563828:0x67412b,-1.974,1.68,j*.179,1.831,.099,.176,0,0,0,carriagePanel);
 machineBox(g,0x612430,-2.827,2.049,0,.117,.821,2.192);
 machineBox(g,0x692631,-1.107,2.045,0,.121,.826,2.163);
 for(let s of [-1,1]){
  machineBox(g,0x572632,-1.98,2.042,s*1.049,1.82,.809,.102);
  machineBox(g,0x392725,-1.943,2.454,s*.988,1.669,.048,.152);
  machineBox(g,0x312728,-1.944,3.491,s*.994,1.692,.059,.105);
  for(let x of [-2.657,-1.322]){
   machineBox(g,0x5c3f2a,x,2.976,s*.989,.067,1.011,.119);
   for(let y of [2.544,3.425])machinePart(g,plateBolt,brass,x,y,s*.922,.015,.013,.015,-s*pi*.5);
  }
  // 扶手弯头锚入窗梃，水平方向拉手下方叠有固定座。
  machineDisc(g,0x6b4c36,-2.635,2.896,s*.827,.019,.626,turnedWheel);
  for(let h of [2.61,3.179]){
   machinePart(g,turnedWheel,0xa47946,-2.635,h,s*.891,.018,.151,.018,pi/2);
   machineOrb(g,0xc4904c,-2.635,h,s*.827,.024);
  }
  machineBox(g,0x302726,-2.493,1.945,s*.686,.357,.438,.431);
  machineBox(g,0x663524,-2.493,2.179,s*.686,.396,.068,.447,0,0,0,carriagePanel);
  machineBox(g,0x362824,-1.107,2.96,s*.924,.091,1.039,.039);
  machineBox(g,0x372521,-1.152,3.489,s*.917,.088,.081,.432);
  machineBox(g,0xf9d3a0,-1.132,3.001,s*.938,.429,.976,.017,0,s*pi*.5,0,carriageGlass);
 }
 machineBox(g,0x31292c,-1.213,2.141,0,.241,.827,1.518);
 machineBox(g,0x453a37,-1.35,2.222,0,.049,.485,.842);
 cross(-1.387,2.165,0,.269,.076,0x46372e);
 cross(-1.439,2.165,0,.237,.031,0x16141a);
 cross(-1.469,2.165,0,.203,.041,0x332624);
 for(let j=0;j<10;j++){
  let a=j*tau*.1;
  cross(-1.423,2.165+.251*C(a),.251*S(a),.017,.046,0x67533f);
 }
 for(let s of [-1,1]){
  machineBox(g,0x5d4938,-1.502,2.165+s*.128,-.136,.045,.042,.259);
  machineDisc(g,0x302429,-1.504,2.164,-.232,.032,.371);
 }
 machineBox(g,0x443732,-1.51,2.206,.281,.041,.033,.289);
 machineOrb(g,brass,-1.519,2.206,.409,.028);
 // 独立玻璃液位柱套在上下两只闸阀之间，外侧三根护条与短刻度。
 for(let h of [2.604,3.143]){
  cross(-1.386,h,0,.052,.216,brass);
  machineDisc(g,brass,-1.486,h,0,.043,.113,turnedWheel);
 }
 machineDisc(g,0x98afb2,-1.486,2.873,0,.024,.478,turnedWheel);
 machineDisc(g,0x46756d,-1.486,2.778,0,.026,.286,turnedWheel);
 for(let s of [-1,1])machineDisc(g,brass,-1.487,2.873,s*.039,.006,.473);
 for(let i=0;i<9;i++)machineBox(g,0x553f2e,-1.511,2.689+.045*i,.013,.005,.006,i%2?.021:.033);
 // 换向手柄和操纵枢轴。
 machineBox(g,0x3a2922,-1.641,2.014,.841,.189,.612,.111);
 machinePart(g,turnedWheel,brass,-1.641,2.281,.841,.083,.158,.083,pi/2);
 machineBox(g,0x6e5130,-1.769,2.48,.77,.04,.498,.047,0,0,.569);
 machinePart(g,turnedWheel,0x221616,-1.924,2.718,.77,.028,.175,.028,0,0,.569);
 // 小型水柜机车在后壁留煤仓。
 machineBox(g,0x292527,-2.59,1.973,0,.343,.476,.844);
 for(let s of [-1,1])machineBox(g,0x473632,-2.587,2.219,s*.413,.372,.157,.036);
 machineBox(g,0x514335,-2.413,2.227,0,.036,.091,.827);
 for(let i=0;i<45;i++){
  let x=-2.476-.219*(.5+.5*S(9.64*i)),z=.361*C(12.14*i);
  machinePart(g,ballastChip,i%3?0x19171a:0x201e22,x,2.236+.074*S(i*6.809)**2,z,.052,.048,.093,i*.214,i*.701,.347);
 }
}
