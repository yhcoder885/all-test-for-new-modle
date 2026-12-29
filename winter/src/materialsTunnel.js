// 铁路雪廊。沿整段 33 米恒定曲率建立拱腹，不在弯道内重复拼直洞。
// 洞口与钟楼共用的楔石按各自拱半径放样。
{
 const lo=-1.354,hi=-1.016,spring=3.118,arch=2.297,wide=3.265;
 const archRadius=2.228;
 const gallery=(a,r,h)=>V((33+r)*S(a),h,(33+r)*C(a));
 const vault=finishMaterial(7);
 vault.side=T.DoubleSide;
 const barrel=(fn,mat,c,rows=28,cols=41)=>{
  const g=new T.BufferGeometry(),p=[],tri=[],uv=[];
  for(let i=0;i<=rows;i++){
   for(let j=0;j<=cols;j++){
    let k=p.length/3;
    let a=mix(lo,hi,i/rows);
    const pt=fn(a,j/cols,i/rows);
    p.push(...pt.toArray());uv.push(i/rows,j/cols);
    if(i&&j)tri.push(k-cols-2,k,k-1,k-cols-2,k-cols-1,k);
   }
  }
  g.setAttribute("position",new T.Float32BufferAttribute(p,3));
  g.setAttribute("uv",new T.Float32BufferAttribute(uv,2));
  g.setIndex(tri);g.computeVertexNormals();
  part(world,g,c,0,0,0,1,1,1,0,0,0,mat);
 };
 barrel((a,t)=>{
  let q=t*45;
  if(q<=3||q>=42)return gallery(a,q<=3?-arch:arch,-.074+(spring+.074)*min(q,45-q)/3);
  let u=((q-3)/39-.5)*pi;
  return gallery(a,arch*S(u),spring+arch*C(u));
 },vault,0x6c5651,25,45);
 for(let side of [-1,1]){
  barrel((a,t)=>gallery(a,side*wide,-.097+t*5.207),vault,0x886c5c,25,4);
  for(let j=0;j<13;j++){
   let a=mix(lo,hi,(j+.5)/13),len=(hi-lo)*(33+side*wide)/13;
   for(let [offset,y,w,h] of [[0,.283,.296,.623],[.013,4.843,.277,.148],[.052,5.014,.435,.191]]){
    let [x,_,z]=gallery(a,(wide+offset)*side,y).toArray();
    ashlar(world,j%3?0x66524a:0x7d6657,x,y,z,len+.008,h,w,0,a);
   }
   if(j%3===0){
    let [x,_,z]=gallery(a,side*(wide+.075),0).toArray();
    ashlar(world,0x68574b,x,2.656,z,.377,4.315,.238,0,a);
    ashlar(world,0x8c7965,x,.649,z,.516,.286,.311,0,a);
    ashlar(world,0x8c7965,x,4.709,z,.553,.321,.293,0,a);
   }
   // 检修踏道下的排水槽。石板铺到轨肩，沟槽有连续压边和间断检修盖。
   const dr=side*1.924,drain=gallery(a,dr,0),run=(hi-lo)*(33+dr)/13;
   ashlar(world,j%3?0x463c35:0x4a413c,drain.x,.045,drain.z,run+.013,.119,.761,0,a);
   const ledge=gallery(a,dr+.132*side,.104);
   ashlar(world,j%2?0x706255:0x786a63,ledge.x,.134,ledge.z,run-.004,.088,.497,0,a);
   const groove=gallery(a,dr-.234*side,.113);
   B(world,0x21191a,groove.x,.108,groove.z,run+.016,.021,.177,0,a,0,castMetal);
   for(let k=-2;k<=2;k++){
    const lip=gallery(a+k*run/(5*(33+dr)),dr-.22*side,.12);
    plate(world,0x564a41,lip.x,.125,lip.z,.047,.034,.221,0,a);
   }
   if(side<0){
    const p=gallery(a,-wide+.483,.2);
    block(p.x,p.z,.578,.372);
   }
  }
 }
 // 拱顶保留中间厚、阴面边檐较重的积雪层。雪面的接缝都压在石檐内。
 barrel((a,t,v)=>{
  let j=t*42,k=j<2||j>40;
  let q=clamp((j-2)/38);
  let d=(2*q-1)*3.61;
  let fade=smooth(min(v,1-v)*11);
  let y=5.131+1.391*pow(max(0,1-(d/3.61)**2),1.23);
  let dx=.039*S(91*a+d*.87)+.022*S(41*a+d*3.61);
  if(k){
   let e=min(j,42-j);
   d*=e<.3?.948:.981;y=5.054+.025*e;
  }else y+=.184+fade*(dx+.069*S(a*73+d*1.22)+.017*C(a*131+d*3));
  return gallery(a,d+dx*.697,y);
 },snowSkin,snow,42,42);
 const labelTex=canvas(768,214,c=>{
  c.fillStyle="#2b2422";c.fillRect(0,0,768,214);
  c.strokeStyle="#93632c";c.lineWidth=7;c.strokeRect(7,7,754,199);
  c.textAlign="center";c.fillStyle="#dcb874";c.font="bold 137px Georgia,serif";
  c.fillText("1 8 9 1",384,151,438);
  for(let s of [-1,1]){
   c.beginPath();c.arc(384+s*259,105,18,0,tau);c.stroke();
  }
 });
 const shape=new T.Shape();
 shape.moveTo(-3.471,-.112);shape.lineTo(-3.471,6.438);shape.lineTo(3.471,6.438);shape.lineTo(3.471,-.112);
 shape.lineTo(arch,-.112);shape.lineTo(arch,spring);
 shape.absarc(0,spring,arch,0,pi,false);shape.lineTo(-arch,-.112);shape.closePath();
 const portalFace=new T.ExtrudeGeometry(shape,{depth:.668,bevelEnabled:false,curveSegments:21});
 const wedge=wedgeBlock(21,archRadius,2.745,.256,.012);
 const key=wedgeBlock(21,2.146,2.954,.348,.011);
 const ringedge=new T.TorusGeometry(2.821,.073,7,41,pi);
 const weldment=lathe([[.001,0],[.128,.008],[.139,.039],[.139,.188],[.116,.244],[.061,.267],[.001,.283]],13);
 for(let end of [-1,1]){
  let a=end<0?lo:hi;
  let g=group(world,33*S(a),0,33*C(a));g.rotation.y=a+end*pi/2;
  let pier=gallery(a+end*.0091,-2.899,.08);
  block(pier.x,pier.z,.694,.674);
  part(g,portalFace,0x83655a,0,0,-.314,1,1,1,0,0,0,gableBrick);
  part(g,ringedge,0x8f7e6c,0,spring,.391,1,1,1,0,0,0,roughStone);
  arcCourse(g,0,spring,.339,wedge,21,[0x958470,0xc1a887,0x938272,0xb8a28b,0x817368],key,3+end);
  for(let k of [-1,1]){
   const u=k*2.489,xx=k*3.181;
   ashlar(g,0x816d61,u,1.51,.38,.483,3.28,.211);
   for(let j=0;j<8;j++){
    ashlar(g,j%2?0xa68b71:0x99846c,u,.133+j*.382,.501,.519,.369,.267);
    ashlar(g,j%3?0x726055:0x90806c,xx,.35+j*.752,.284,.627,.742,.492);
   }
   ashlar(g,0x7a6b5c,xx,6.186,.047,.701,.491,1.011);
   ashlar(g,0xb19c86,u,.226,.401,.582,.508,.613);
   ashlar(g,0xa89379,u,.516,.432,.574,.117,.527);
   for(let [h,width,depth] of [[3.027,.65,.477],[3.156,.736,.512],[3.259,.674,.473]])
    ashlar(g,h>3.05?0xafa08e:0x958076,u,h,.461,width,.111,depth);
   ashlar(g,0x877363,xx,.269,.114,.694,.671,1.091);
   ashlar(g,0xa28c74,xx,.611,.179,.793,.137,1.058);
   ashlar(g,0x8f7868,xx,3.137,.198,.735,.318,.94);
   ashlar(g,0x8f7868,xx,5.917,.119,.769,.261,1.047);
   for(let j=0;j<2;j++)plate(g,0x452d24,xx,2.395+.223*j,.569,.181,.199,.114);
   plate(g,0x46352c,xx,2.532,.781,.127,.067,.522);
   plate(g,0x645039,xx,2.739,1.011,.133,.437,.133);
   lantern(g,xx,3.007,1.011,.969);
   for(let q of [1,2])part(g,weldment,0x524539,xx,2.351+.213*q,.58,.419,.44,.424,pi*.5,0,0,castMetal);
   capSnow(g,xx,3.302,.546,.661,.317,.1,k*1.37);
  }
  for(let [h,w,d,c] of [[6.071,.157,1.064,0x9f8f7e],[6.277,.266,.941,0x725745],[6.471,.143,1.143,0xa29384]])
   ashlar(g,c,0,h,0,7.182,w,d);
  capSnow(g,.013,6.524,.053,7.264,1.348,.278,end*1.76);
  ashlar(g,0x958469,0,6.216,.552,1.802,.571,.224);
  plate(g,0x705332,0,6.214,.679,1.62,.457,.065);
  mesh(g,new T.PlaneGeometry(1.551,.401),basic(0xb6a17e,labelTex),0,6.214,.714);
  for(let s of [-1,1])stud(g,s*.738,6.214,.723,.027);
  for(let j=-14;j<=14;j++){
   let x=j*.231+.065*C(j*3.14),h=.107+.364*abs(S(j*9.857+.884*end));
   if(abs(x)<1.13||S(j*7.499)<-.451)continue;
   part(g,shard,0xadc6dc,x,6.546,.546,.029+.017*h,h,.027+.025*h,0,j,.069*S(j),glacier);
  }
 }
 // 垂直砖面上的搪瓷壁灯，面向轨心，收进第一圈拱石的净空线。
 for(let j=1;j<9;j+=2){
   const a=-1.035-j*.038;
   for(let side of [-1,1]){
    const g=group(world,33*S(a),0,33*C(a));g.rotation.y=a;
    const f=side*2.053,y=2.872;
    plate(g,0x281f20,0,y,side*2.241,.327,.548,.155);
    for(let b of [-1,1]){
     plate(g,0x654a34,0,y+.191*b,side*2.141,.228,.053,.245);
     Y(g,0x6d482a,0,y+.175*b,f,.14,.063,cyl,castMetal);
     for(let k of [-1,1])stud(g,k*.117,y+.171*b,side*2.158,.013,0x6f4e2b);
    }
    Y(g,0xffc674,0,y,f,.103,.312,cyl,bright);
    for(let k=0;k<6;k++)Y(g,0x422e21,.117*S(tau*k/6),y,f+.117*C(tau*k/6),.009,.319,cyl,castMetal);
    glow(g,0,y,f-side*.086,.993,0xffb563);
    wick((33+f)*S(a),y,(33+f)*C(a),1.47);
   }
 }
}
