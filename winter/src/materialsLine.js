// 暖黄色线旁灯落在护墙压顶上，通风帽、油盏、围框、纱罩和检修扣件共用近景灯具的做法。
const signalPost=lathe([[.09,0],[.133,.023],[.131,.057],[.117,.076],[.107,.123],[.078,.166],[.065,.246],[.052,.805],[.061,.837],[.061,.883],[.088,.926],[.09,.978],[.122,1]],16);
const signalHood=lathe([[.056,-.155],[.131,-.145],[.162,-.119],[.168,-.109],[.155,-.081],[.137,-.067],[.118,-.057],[.108,-.063]],16);
const signalTop=lathe([[.112,.142],[.151,.149],[.176,.162],[.173,.179],[.073,.244],[.072,.284],[.081,.294],[.081,.307],[.057,.315],[.048,.342],[.028,.368],[.001,.389]],18);
const signalLens=new T.CylinderGeometry(.143,.123,.231,8,1,true);
const lampSoot=new T.MeshLambertMaterial({color:0x594532,side:T.DoubleSide,transparent:true,opacity:.216,depthWrite:false});
const lineSeed=seed;
for(let i=0;i<22;i++){
 const a=.37+i*.205+.015*S(4*i),r=35.25,x=r*S(a),z=r*C(a);
 const h=1.6+.16*C(i*3.4),body=i%3?0x362f2a:0x283739;
 part(world,signalPost,body,x,.637,z,1,h-.72,1,0,a,0,castLamp);
 forged(world,signalHood,0x54402c,x,h,z,1,0,a);
 forged(world,signalTop,body,x,h,z,1,0,a);
 part(world,signalLens,0xffd597,x,h+.039,z,1,1,1,0,a,0,lampSoot);
 part(world,mantle,0xffcf7f,x,h+.031,z,.79,.72,.79,0,a,0,mantleLit);
 forged(world,burner,bronze,x,h+.044,z,.58,0,a);
 capSnow(world,x+.017*S(a*4),h+.292,z,.18,.174,.053,h);
 for(let t=0;t<4;t++){
  let b=a+t*pi*.5;
  Y(world,body,x+.141*S(b),h+.044,z+.141*C(b),.014,.245,cyl,castMetal);
  Y(world,0x866235,x+.084*S(b),.765,z+.084*C(b),.018,.093,plateBolt,castMetal);
  stud(world,x+.154*S(b),h+.117,z+.154*C(b),.013,0xb89362);
 }
 for(let y of [h-.051,h+.153])Y(world,0x926a42,x,y,z,.15,.021,turnedWheel,castMetal);
 glow(world,x,h+.074,z,1.131,0xffb459);
 wick(x,h+.074,z,.683);
 shade(x,z,2.16,"#ffad575d");
 if(i%3===1){
  for(let n=0;n<7;n++){
   const r=30.971,b=a+.024*n,X=r*S(b),Z=r*C(b),h0=1.021+.042*S(n*3);
   beam(world,n===0||n===6?0x593725:0x614233,X,.477,Z,.116,h0+.114,.146,0,b);
   plate(world,0x4e453b,X,.093,Z,.13,.19,.158,0,b);
   plate(world,0x88643b,X,h0+.023,Z,.15,.045,.17,0,b);
   capSnow(world,X,h0+.044,Z,.176,.197,.072,n*17+b);
   for(let k of [0,1]){
    let y=.378+.409*k;
    plate(world,0x432d23,X,y,Z,.127,.093,.158,0,b);
    for(let s of [-1,1])part(world,plateBolt,0x77513c,X+.077*s*S(b),y,Z+.077*s*C(b),.016,.014,.016,pi*.5*s,b,0,castMetal);
    if(n===6)continue;
    let m=b+.012,U=r*S(m),W=r*C(m);
    beam(world,k?0x674633:0x513726,U,y,W,.706,.123,.069,0,m);
    if(k){
     let j=(i*7+n)*1.391;
     part(world,snowGeo(n%5),snow,U,.844,W,.83,.042+.017*S(j),.108,0,m,0,snowSkin);
    }
   }
  }
 }
}
