// 窗扇和洞口分开制作。内挡口压住玻璃边缘，竖梃贯通，横档止于竖梃肩部。
function sashJoinery(side,u,d,y,H,l,bottom,top,face,level,id,name){
 const shopWindow=face===0&&!level&&!!name;
 const trim=name?housePaint[name][0]:[0x553926,0x56432d,0x37433a,0x5d3130][id%4];
 const red=shopWindow?0x74442b:0x63422e;
 for(let r of [-1,1]){
  let jamb=u+r*(l*.5+.041);
  beam(side,red,jamb,y-.002,d-.025,.122,H+.047,.344);
  beam(side,red,u,y+r*(H*.5+.055),d-.028,l+.211,.091,.353);
  beam(side,0x633624,u+r*(l*.5-.037),y,d-.006,.046,H+.011,.122);
  beam(side,0x643b22,u,y+r*(H*.5-.023),d-.006,l-.114,.052,.123);
  if(shopWindow){
   // 外收口、窄挡水条、靠玻璃的油灰线和五金底片。
   beam(side,trim,jamb+r*.025,y-.004,d+.138,.041,H+.059,.061);
   beam(side,0xa46c3f,jamb-r*.036,y+.002,d+.147,.02,H+.038,.016);
   beam(side,0xaa8056,u+r*(l*.5-.065),y,d-.005,.012,H-.086,.036);
   beam(side,0x3e2219,jamb+r*.063,y-.01,d+.067,.026,H+.075,.149);
   beam(side,trim,jamb,y+.5*H-.048,d+.156,.158,.177,.055);
   plate(side,0x805a31,jamb,y+.5*H+.032,d+.184,.144,.013,.024);
   beam(side,trim,jamb,y-.5*H+.039,d+.15,.144,.126,.046);
  }
 }
 const barHeight=y+(name==="BAKERY"?.306:.23);
 for(let r of [-1,1]){
  let len=l*.5-.079;
  beam(side,0x6e4226,u+r*(.024+len*.5),barHeight,d+.017,len,.055,.097);
  if(shopWindow)beam(side,0xa57145,u+r*(.024+len*.5),barHeight,d+.063,len,.021,.018);
 }
 beam(side,0x6e4226,u,y,d+.015,.049,H-.081,.109);
 if(shopWindow){
  beam(side,0xa06a41,u,y,d+.065,.022,H-.081,.017);
  beam(side,trim,u,top+.072,d+.142,l+.279,.054,.082);
  beam(side,0x48291c,u,top+.113,d+.085,l+.34,.059,.231);
  plate(side,0x956432,u,top+.15,d+.103,l+.371,.017,.274,.071);
  beam(side,0x4a281b,u,bottom-.127,d+.339,l+.287,.012,.016);
  plate(side,0x947044,u,bottom-.091,d+.376,l+.368,.012,.024,.067);
  // 榫接撑木。斜料两端分别埋进背板和窗台。
  for(let j of [-1,1]){
   let xx=u+j*(l*.5-.139);
   beam(side,0x603922,xx,bottom-.257,d+.145,.082,.306,.081,.657);
   beam(side,0x54311b,xx,bottom-.273,d+.023,.115,.331,.059);
   beam(side,0x432618,xx,bottom-.164,d+.144,.114,.05,.303,.018);
   for(let v of [-1,1])stud(side,xx+v*.03,bottom-.093,d+.384,.007);
   stud(side,xx,bottom-.406,d+.055,.01,0x6e5336);
  }
  forged(side,espagnolette,0xb88242,u,y-.047,d+.073);
 }
 // 5% 外排坡，压顶鼻口及滴水槽在同一截面上。
 const narrow=name&&face%2===1;
 beam(side,0x6f442b,u,bottom-.089,d+(narrow?.059:.131),l+.369,.101,narrow?.349:.496,.051);
 beam(side,0x422719,u,bottom-.153,d+(narrow?.161:.263),l+.254,.061,.094);
 // 融化后的退界和积雪的偏置由窗洞本身决定。
 const phase=id*23+face*11+level+u*9;
 capSnow(side,u-.061*C(phase),bottom-.047,d+(narrow?.132:.188),l+.226,narrow?.197:.347,shopWindow?.084:.092,phase);
 if(shopWindow){
  capSnow(side,u+.308*l*S(phase*5),bottom-.058,d+.279,l*.31,.218,.036,phase+2.1);
  capSnow(side,u-.366*l,bottom-.051,d+.236,l*.242,.278,.053,phase+8.3);
 }
}
const brassPull=lathe([[.001,0],[.052,.001],[.058,.005],[.056,.008],[.049,.009],[.047,.012],[.031,.013],[.024,.023],[.019,.03],[.019,.047],[.024,.049],[.026,.052],[.026,.057],[.022,.06],[.035,.067],[.042,.074],[.045,.084],[.044,.093],[.04,.101],[.031,.107],[.026,.109],[.019,.108],[.017,.112],[.001,.115]],26);
const slingRing=new T.TorusGeometry(1,.067,5,32);
const padlockDie=new T.CylinderGeometry(1,1,1,18);
function threshold(g,w,d,name,X){
 const f=d*.5, half=w*.5;
 // 围砌勒脚让出室内地坪，避免石基穿过桌椅。正门退入墙洞。
 for(let side of [-1,1]){
  beam(g,0x766251,side*(half-.086),.24,0,.257,.5,d+.076,0,0,0,sandstone);
  let span=half-.819;
  beam(g,0x766251,side*(.615+span*.5),.24,f-.087,span,.5,.246,0,0,0,sandstone);
 }
 if(yardExit(townHouses.length-1)){
  for(let side of [-1,1]){
   let span=half-.735;
   beam(g,0x756150,side*(.537+span*.5),.24,-f+.079,span,.5,.234,0,0,0,sandstone);
  }
 }else beam(g,0x756150,0,.24,-f+.079,w-.392,.5,.234,0,0,0,sandstone);
 beam(g,0x775e50,0,.095,f+.273,1.606,.192,.887,0,0,0,sandstone);
 beam(g,0x5e4233,0,.197,f+.059,1.341,.051,.34);
 plate(g,0xa27543,0,.221,f+.142,1.25,.015,.113);
 if(name){
  beam(g,0x39302b,0,.198,f+.458,1.188,.022,.376);
  for(let i=0;i<11;i++)beam(g,0x866248,0,.209,f+.308+i*.03,1.149,.009,.019);
 }
 const paint=name?housePaint[name][0]:[0x5f3827,0x513831,0x23433b,0x412931,0x38414d][Math.floor(abs(X))%5];
 // 门扇厚 74 mm。两框间留设开启缝，锁座在外框内，靠铰链一侧加深背衬。
 beam(g,0x281916,0,1.267,f-.096,1.324,2.218,.103);
 for(let k=-3;k<=3;k++)beam(g,paint,k*.17,1.298,f-.015,.17,2.145,.074);
 for(let k of [-1,1]){
  beam(g,paint,k*.529,1.297,f+.043,.117,2.144,.059);
  beam(g,0x56301c,k*.661,1.275,f-.019,.13,2.311,.35);
  beam(g,0x3c2218,k*.646,1.28,f+.155,.117,2.282,.031);
  beam(g,0x714728,k*.646,1.28,f+.171,.081,2.279,.023);
  beam(g,0x4b3023,k*.661,.36,f+.078,.166,.361,.232);
  beam(g,0x583720,k*.661,.54,f+.108,.181,.052,.195);
  for(let y of [.409,2.24])stud(g,k*.661,y,f+.193,.012,0x78552e);
 }
 for(let y of [.347,.861,2.187])beam(g,paint,0,y,f+.043,.946,.121,.059);
 beam(g,0x503023,0,2.407,f+.021,1.55,.135,.311);
 beam(g,0x704629,0,2.498,f+.083,1.64,.073,.301);
 beam(g,0x90613b,0,2.467,f+.217,1.581,.02,.039);
 for(let z of [.023,.039])beam(g,0x704525,0,2.274,f+z,.947,.043,.031);
 plate(g,0x6c4b2c,0,.288,f+.081,1.095,.093,.014);
 for(let r of [-1,1])stud(g,r*.502,.288,f+.085,.007);
 plate(g,0x805225,.521,1.049,f+.075,.101,.292,.017);
 for(let y of [.927,1.174])stud(g,.521,y,f+.085,.006);
 forged(g,brassPull,0xb3864a,.521,1.087,f+.084,1,pi/2);
 part(g,padlockDie,0x231814,.521,.989,f+.084,.009,.008,.009,pi/2,0,0,castMetal);
 plate(g,0x241917,.521,.976,f+.086,.009,.018,.007);
 for(let y of [.594,1.954]){
  plate(g,0x342a24,-.416,y,f+.076,.375,.039,.017);
  part(g,padlockDie,0x402d23,-.591,y,f+.096,.022,.135,.022,0,0,0,castMetal);
  for(let k of [-1,1]){
   stud(g,-.421+k*.139,y,f+.086,.01,0x654728);
   part(g,cyl,0x90613a,-.591,y+k*.059,f+.092,.024,.011,.024,0,0,0,castMetal);
  }
 }
 // 双股花环骨架和吊点，枝尖顺旋向织入。
 part(g,slingRing,0x48261d,0,1.64,f+.089,.338,.338,.352);
 plate(g,0x703b2b,0,2.08,f+.059,.045,.2,.013);
 part(g,hook,bronze,0,2.006,f+.079,.046,.043,.044,0,pi/2,0,castMetal);
 stud(g,0,2.151,f+.072,.01);
 for(let n=0;n<28;n++){
  let a=n*tau/28,r=.344+.014*S(n*15+X);
  festive(g,r*S(a),1.64+r*C(a),f+.119,.112+.015*S(n*9),a);
 }
}
