// 门襟和袋口依两套外衣本身的截面裁制。所有饰件均附着于同一胸椎骨，手臂运动由下方衣料承担。
const notionPattern=[];
function coatHardware(style){
 if(notionPattern[style])return notionPattern[style];
 const {add,ribbon,build}=accessories();
 const brass=0xc19560,tape=0x342632,leather=0x472e25,thread=0x968572;
 function pipe(path,dye,r,id=11,n=16){
   ribbon(path,dye,r,r,[0,0,1],id,n,5);
 }
 if(style===1){
   const teeth=[[.041,.164],[.063,.171],[.096,.186],[.122,.193],[.161,.193],[.21,.192],[.251,.195],[.304,.203],[.324,.198],[.342,.187],[.36,.173],[.383,.151],[.398,.135]];
   const row=(x,z)=>teeth.map(([v,u],j)=>[x-.001*S(j*2.8),v,u+z]);
   ribbon(row(.001,-.004),tape,.009,.0048,[1,0,0],11,32,8);
   pipe(row(.0049,.0006),0x8c6a52,.0018,9,24);
   pipe(row(-.0017,.0002),0x6a5145,.0016,9,24);
   // 环形拉头、压边、上下止挡和拉环内的穿带。
   add(new T.TorusGeometry(.0084,.00168,6,14),brass,9,V(.005,.349,.191),V(.74,1.41,1),new T.Euler(-.335,.119,.155));
   add(small,0xb18852,9,V(.003,.359,.178),V(.006,.007,.006));
   add(small,0x907153,9,V(.001,.044,.165),V(.008,.005,.003));
   pipe([[.006,.347,.191],[.014,.339,.201],[.009,.321,.208],[.015,.307,.208]],leather,.0037,11,8);
   for(let side of [-1,1]){
     const seam=[[.124,.117,.149],[.108,.151,.156],[.093,.183,.173],[.078,.215,.184],[.07,.229,.187]].map(([x,y,z])=>[x*side,y,z]);
     ribbon(seam,leather,.004,.0027,[side,.33,.3],11,9,6);
     pipe(seam.map(([x,y,z])=>[x+.0025*side,y+.002,z+.002]),thread,.0008,11,10);
     for(let j of [0,4])add(small,0x9c7447,9,V(...seam[j]),V(.0037,.004,.0036));
   }
 }else{
   const path=[[.004,-.011,.136],[.004,.047,.157],[.005,.088,.165],[.006,.128,.175],[.003,.166,.185],[.002,.211,.187],[.002,.247,.186],[.001,.288,.189]];
   pipe(path,0x45312b,.0012,11,20);
   for(let [x,y,z] of [path[1],path[3],path[5],path[7]]){
     add(small,0x41261c,11,V(x+.006,y,z+.003),V(.011,.011,.003));
     add(new T.TorusGeometry(.0078,.0014,5,12),0x82644f,9,V(x+.006,y,z+.005),V(1,1,1));
     for(let m of [-1,1])add(small,0x221814,11,V(x+.006+.0027*m,y,z+.006),V(.0017,.0017,.001));
   }
 }
 const cloth=build();
 cloth.userData.minProjected=8.83;
 return notionPattern[style]=cloth;
}
let badgeThread;
function badge(head,i){
 if(!badgeThread){
   const {add,ribbon,build}=accessories();
   // 举镜靠近帽边时可辨的六针雪花。贴着翻边弧面缝入，针角交错形成亮暗。
   const yarn=0xe3c790;
   for(let i=0;i<6;i++){
      const a=i*tau/6,Sx=S(a),Cy=C(a);
      const pt=(r,d=0)=>[r*Sx+d*Cy,r*Cy-d*Sx,-.003*(r/.012)**2];
      ribbon([pt(0),pt(.0055),pt(.0124)],yarn,.00086,.00068,[0,0,1],5,4,5);
      for(let side of [-1,1])ribbon([pt(.0055),pt(.007,.002*side),pt(.0089,.0038*side)],yarn,.00066,.00055,[0,0,1],5,3,4);
   }
   badgeThread=build();badgeThread.userData.minProjected=1.134;
 }
 const a=i%2===0?.42:-.5;
 tailor(head,badgeThread,0xffffff,.096*S(a),.051,.121*C(a)-.011,1,1,1,.067,a,-.141);
}
// 两位住客的挂耳金属镜架。鼻托、铰链与镜腿从鼻梁和耳轮实测截面起形。
let readingFrame;
function spectacles(head){
 if(!readingFrame){
   const {add,ribbon,build}=accessories();
   const bronze=0x805732,iron=0x4e3927,brass=0xcd9a56;
   const tube=(points,color,r,axis=[0,0,1],n=15)=>ribbon(points,color,r,r,axis,9,n,6);
   tube([[-.0114,.001,.102],[-.007,.0056,.103],[0,.007,.104],[.007,.0056,.103],[.0114,.001,.102]],bronze,.00117);
   for(let s of [-1,1]){
     const Vx=(x,y,z)=>V(s*x,y,z);
     const sides=pts=>pts.map(([x,y,z])=>[s*x,y,z]);
     const circle=Array.from({length:41},(_,k)=>{
       const a=k*tau/40,x=.0345+.02391*C(a),y=-.004+.0181*S(a);
       return [s*x,y,.106-.017*Math.pow(x/.059,2.)+.0016*S(a)];
     });
     tube(circle,iron,.001215,[0,0,1],46);
     tube(sides([[.011,-.002,.105],[.012,-.006,.099],[.011,-.007,.092],[.009,-.008,.089]]),bronze,.00078,[1,0,0],7);
     add(small,0xad8b6f,11,Vx(.011,-.009,.088),V(.0018,.0056,.0029),new T.Euler(-.15,.33*s,.21*s));
     tube(sides([[.0563,.0034,.091],[.063,.0035,.088],[.068,.003,.081],[.072,.002,.061],[.076,.003,.027],[.077,.003,.008],[.079,.002,-.012]]),bronze,.0015,[0,1,0]);
     add(cyl,brass,9,Vx(.065,.003,.086),V(.0024,.006,.0024));
     tube(sides([[.078,.003,.001],[.078,.002,-.009],[.081,.001,-.021],[.081,-.003,-.034],[.079,-.012,-.042]]),0x51331f,.0021,[1,0,0],8);
   }
   readingFrame=build();readingFrame.userData.minProjected=2.816;readingFrame.userData.bothSides=true;
 }
 tailor(head,readingFrame,0xffffff,0,0,0,1,1,1);
}
