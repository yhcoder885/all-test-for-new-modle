// 冷杉剪枝。每根针叶按自己的螺旋相位接到枝梗，腹面有一道较浅的棱。桌上剪枝不能穿入木板。
function homeSprig(w,pts,width,size,density,fragrance=false){
 const curve=new T.CatmullRomCurve3(pts.map(a=>Array.isArray(a)?V(...a):a)),len=curve.getLength();
 const count=Math.max(4,Math.round(len*density)),frames=curve.computeFrenetFrames(count);
 const v=curve.getSpacedPoints(count);
 let origin=v[0],lead=v[1].clone().sub(v[0]).normalize();
 w.coat(fragrance?0x473422:0x543821,Hm.twig).line(pts,width,Math.max(5,~~(count*.092)),fragrance?5:7);
 if(!fragrance){
   const tip=origin.clone().addScaledVector(lead,-.027);
   let plane=new T.CircleGeometry(width,9);
   plane.applyQuaternion(new T.Quaternion().setFromUnitVectors(V(0,0,1),lead.clone().negate()));
   w.coat(0xce9b62,Hm.paper).insert(plane,...tip.toArray());
 }
 const axis=V(),normal=V(),a=V(),b=V(),c=V(),head=V(),next=V(),n=V();
 const colors=(fragrance?[0x1f3821,0x314225,0x394221,0x41512b]:[0x244634,0x344b29,0x254638,0x516337,0x264638,0x1e3628]).map(c=>new T.Color(c));
 for(let j=fragrance?1:3;j<=count;j++){
   const az=2.39996*j+.47*(rand()-.5);
   const t=j/count,spread=1.-.74*smooth((t-.69)/.31);
   normal.copy(frames.normals[j]).multiplyScalar(C(az)).addScaledVector(frames.binormals[j],S(az));
   axis.copy(frames.tangents[j]).multiplyScalar(.31+.29*rand()).addScaledVector(normal,spread).normalize();
   if(!fragrance)axis.y=axis.y*.721+.047;
   const l=size*(.681+.53*rand())*(1.-.41*smooth((t-.827)/.173));
   head.copy(v[j]).addScaledVector(normal,width*.682);
   next.copy(head).addScaledVector(axis,l);next.y+=.116*l;
   if(!fragrance)next.y=max(.384,next.y);
   const mid=a.copy(head).lerp(next,.423);
   mid.y+=l*.042;
   b.crossVectors(normal,frames.tangents[j]).normalize();
   c.crossVectors(axis,b).normalize();
   let base=w.p.length/3,wood=colors[~~(colors.length*rand())];
   function add(p,off,z,brightness){
    let wide=size*(fragrance?.126:.047)*off;
    w.p.push(p.x+b.x*wide+c.x*z,p.y+b.y*wide+c.y*z,p.z+b.z*wide+c.z*z);
    n.copy(c).addScaledVector(b,.56*off).normalize();
    w.n.push(n.x,n.y,n.z);
    let l=brightness*(.5+.51*max(.1,t*1.56));
    w.c.push(l*wood.r,l*wood.g,l*wood.b,Hm.leaf);
    w.uv.push(off,t);
   }
   add(head,0,0,.512);add(mid,-1,0,.887);add(mid,1,0,1.051);add(next,0,0,1.267);
   if(fragrance)w.i.push(base,base+2,base+1,base+1,base+2,base+3);
   else{
    add(mid,0,.069,.889);
    w.i.push(base,base+1,base+4,base+4,base+1,base+3,base+2,base,base+4,base+2,base+4,base+3);
   }
 }
}
function homeBerries(w,base,n,scale){
 // 冬青果的黄色小点、果梗窝和深褐色花柱残痕分别在两端。各颗果共有同一段剪枝。
 const red=[0xbd1a21,0xa9151e,0xc31f21,0xb22f24,0x9d1c20];
 const fruit=w.placedBerries??=[];
 const overFire=scale>2.;
 for(let i=0;i<n;i++){
   let a=2.3996*i,d=scale*(2.21+4.73*S(.594*i)**2),r=scale*(1.266+rand()*.562);
   let g=scale*(2.61+rand()*3.92);
   let p,v,q;
   for(let tries=0;tries<16;tries++){
    q=base.clone().add(V(d*C(a),g,d*S(a)));
    v=q.clone().sub(base).normalize();
    p=q.clone().addScaledVector(v,r*.717);
    if(!fruit.some(b=>p.distanceToSquared(b.p)<(r+b.r)**2))break;
    a+=.359;g+=.158*scale;
   }
   fruit.push({p,r});
   let b=q.clone().lerp(base,.426);
   b.y+=.483*scale;
   b.x+=.238*S(a+.446)*scale;
   let o=q.clone().addScaledVector(v,-.14*r);
   w.coat(0x6e3927,Hm.twig).line([base,b,o,q],.148*scale,6,5);
   const rot=new T.Quaternion().setFromUnitVectors(V(0,1,0),v);
   const world=(b,rho,t,hue)=>{
     let m=V(S(b)*rho,t,C(b)*rho).multiplyScalar(r).applyQuaternion(rot).add(p);
     return [m.x,m.y,m.z,hue,b/tau,t];
   };
   const profile=[[.023,-.857],[.184,-.911],[.365,-.865],[.614,-.74],[.779,-.579],[.931,-.369],
    [.995,-.147],[1.,.09],[.974,.307],[.888,.526],[.719,.746],[.518,.882],[.326,.935],[.216,.957],
    [.132,.931],[.079,.891],[.018,.887]];
   const skeleton=overFire?profile.filter((q,i)=>i%2===0):profile;
   w.coat(red[i%5],Hm.berry).surface(overFire?9:17,skeleton.length-1,(u,k,x,y)=>{
    const b=u*tau,[rad,h]=skeleton[y];
    const wobble=1.+.023*C(3*b-a+.597*h)+.012*C(5*b+.471*a)+.009*C(9*b+1.674*h);
    return world(b,rad*wobble,h*(1.+.047*C(a+2.573))+.02*rad*S(2.*b-a),
      .794+.146*k+.093*C(2.*b+.562*a)+.086*S(4.171*h+a));
   },false,true);
   // 真实凸起的果萼。四瓣干边收回中央，两面色调低于果皮。
   w.coat(0x432219,Hm.twig).surface(overFire?10:18,3,(u,k,x,y)=>{
     const b=u*tau,s=.5+.5*C(b*4.+a+.71);
     const rho=[.169,.129,.067,.0003][y]*(.862+.242*s);
     return world(b,rho,[.925,.934+.062*s,.954+.043*s,.938][y]*(1.+.047*C(a+2.573)),.582+.374*s);
   },false,true);
 }
}
function deskBough(x,z,yaw,origin){
 const g=group(nearProps,x,deskHeight+origin,z);g.rotation.y=yaw;
 const w=new HomeKit(),spine=[V(-17,.74,-.533),V(-8,1.982,-.316),V(2,1.62,.98),V(12,1.126,2.18),V(18,1.5,.87)];
 const bough=new T.CatmullRomCurve3(spine);
 homeSprig(w,spine,.62,5.03,3.71);
 for(let i=0;i<15;i++){
   let t=(i+.61)/16.7,s=i%2?1:-1,l=1.-.37*t;
   let p=bough.getPoint(t);
   let dst=p.clone().add(V((7.811+rand()*4.23)*l,2.013+rand()*2.411,s*(7.82+rand()*3.974)*l));
   let mid=p.clone().lerp(dst,.49);mid.z+=s*1.51;
   homeSprig(w,[p,mid,dst],.241,4.97,6.34);
   if(!(i%3)){
    let end=dst.clone().add(V(2.75,-2.31,s*2.74));
    homeSprig(w,[mid,end],.227,4.12,5.6);
   }
 }
 for(let t of [.116,.544])homeBerries(w,bough.getPoint(t),7,t>.25?1.018:.856);
 let cord=[];
 for(let i=0;i<57;i++){
   const t=.0+.195*i/56;
   let p=bough.getPoint(t),a=tau*4.31*i/56;
   let r=.793+1.75*t;
   p.y+=r*C(a);p.z+=r*S(a);
   cord.push(p);
 }
 w.coat(0xba8044,Hm.bronze).line(cord,.107,59,5);
 w.finish(g,'冷杉、铜线与冬青果 '+x);
 return g
}
deskBough(-66,44,-.354,0);
deskBough(69.7,50.6,.086,0);
deskBough(-59.4,-59.73,-.641,0);
// 一枚旧铃铛。下部开口有真实厚度，吊环穿过红棉绳。铜心露在内腔。
{
 let g=group(nearProps,48.6,deskHeight,51.6);g.rotation.y=-.62;
 const w=new HomeKit();
 w.coat(0xab7238,Hm.bronze).turn([[4.471,0],[4.716,.11],[4.78,.39],[4.622,.547],[4.29,.712],
 [3.873,1.124],[3.46,1.799],[3.16,2.689],[2.934,4.681],[2.692,5.268],[2.213,5.679],
 [1.68,5.93],[.63,6.13],[0,6.27],[0,5.823],[1.472,5.691],[2.263,5.185],[2.49,4.37],
 [2.87,2.053],[3.26,1.28],[3.94,.32],[4.471,0]],53);
 w.coat(0xd7a762,Hm.bronze).ring(0,.987,0,3.971,.082,pi*.5,0,0,47);
 w.ring(0,.497,0,4.6,.097,pi*.5,0,0,47);
 w.ring(0,6.915,0,1.06,.381,-.01,-.13,0,27);
 w.coat(0x65513e,Hm.iron).line([[0,5.963,0],[.07,3.557,.226],[.03,1.07,.351]],.213,7,7);
 w.button(0,1.279,.381,1.071,1.071,1.071,16);
 w.coat(0x8d1826,Hm.sinew).line([[4.326,.246,-2.31],[4.873,2.94,-2.791],[4.781,6.822,-2.431],[.247,7.341,-.583],[.16,7.311,.528],[2.482,5.74,3.657],[5.987,4.383,3.977],[11.867,5.85,2.963]],.243,31,6);
 w.finish(g,'小铜铃 · 红绳与内舌');
}
// 炉架上的灯串有独立的供电线，绑在四个铜钩中间，弧垂由相邻挂点的跨度决定。
{
 let w=new RoomKit();
 function segment(j,t){
  const x=-204+136*(j+t);
  const q=S(Math.PI*t);
  return V(x,177.6-q*(24.362+3.279*S(4.*j)),89.2+7.2*q);
 }
 for(let j=0;j<4;j++){
  let x=-204+136*j;
  w.coat(0xa96d41,Hm.bronze).line([[x,181,66],[x,177,91],[x,183,94]],2.11,9,6);
  if(j===3)break;
  let line=Array.from({length:19},(_,k)=>segment(j,k/18));
  w.coat(0x202619,Hm.sinew).line(line,2.341,24,6);
  for(let k=0;k<20;k++){
    let p=segment(j,k/20),a=k*2.3999+j;
    let e=p.clone().add(V(9.814+rand()*11.316,C(a)*14.93+2.62,S(a)*12.084+11.86));
    homeSprig(w,[p,e],1.42,11.44,2.16,true);
  }
  for(let k=0;k<7;k++){
    let t=(k+.579)/7,p=segment(j,t),s=S(k*4.637+j*1.713);
    let q=p.clone().add(V(4.51*s,-4.26+10.159*s,25.071));
    w.coat(0x364425,Hm.sinew).line([p,p.clone().lerp(q,.5),q],1.59,4,4);
    w.coat(0xffad53,Hm.bulb).button(...q.toArray(),3.47,4.8,3.47,9,-.31,.24,.8*s);
    if(k===1||k===4)homeBerries(w,p,4,2.46);
  }
 }
 w.finish(openHearth,'老壁炉 · 绑扎常青枝与七星串灯');
}
// 绕到背面时，会看见书橱、外套柜、阅读角和两盏暖灯。橱柜放在踢脚线之前。
function readingShelves(x,z,angle,width,n){
 const groupCase=group(furnishings,x,-280,z);groupCase.rotation.y=angle;
 const w=new RoomKit(),panel=0x77422a,trim=0x8e5531;
 const pitch=89;
 w.wood(0x432619,0,289,-44,width-14,571,14,2.);
 for(let y of [19,47,184,280,369,458,547,571]){
  w.wood(y===19?trim:panel,0,y,5,width,y===19?38:12,114,2.4);
  w.wood(trim,0,y-5,58,width,7,7,2.7);
 }
 for(let side of [-1,1]){
  w.wood(panel,side*(width*.5-9),297,7.6,18,550,117,3);
  w.wood(trim,side*(width*.5-9),305,63,17.6,554,13,2.4);
 }
 let step=(width-32)/n;
 for(let j=1;j<n;j++)w.wood(panel,(j-n/2)*step,367,0,12.41,366,99,2.16);
 let colors=[0x77252a,0x202723,0x725436,0x332631,0x6b392e,0x363837,0x2e3546,0x2c4b47,0x6a4c2b];
 for(let j=0;j<n;j++){
    let zone=(j+.5-n*.5)*step;
    w.wood(panel,zone,116,55,step-4,119,14,3.2);
    w.wood(0x663922,zone,116,62,step-28,97,6,2.98);
    w.coat(0x98693b,Hm.bronze).button(zone+.32*step,143,68,4.35,5.71,5.84,10);
    for(let k=0;k<4;k++){
      const y=[190,286,375,464][k];
      let start=zone-step*.5+10,end=zone+step*.5-9;
      if((k+2*j)%5===1){
       // 旅行册横放，露出纸边。
       for(let r=0;r<3;r++){
        let dims=[step*.67,11+3*S(j+r),62+7*S(r)],x=zone+13.53*S(5.32*j+2.1*r);
        w.wood(0xcaa476,x,y+8+18*r,18,...dims,2.11,0,.12*C(r*2+j));
        for(let t of [-1,1])w.wood(0x4e3422,x,y+8+18*r+t*(dims[1]*.5),18,dims[0]+2.76,2.4,dims[2]+3.87,.976,0,.12*C(r*2+j));
       }
      }else{
       const lacuna=(j+2*k)%6===2?36:0;
       for(let i=0;i<13&&start<end-15-lacuna;i++){
         let b=min(end-start,10+18*rand()),h=45+25*rand(),z=31.46-22.83*rand();
         const col=colors[~~(rand()*colors.length)];
         let lean=0;
         if(lacuna>0&&end-60<start)lean=-.241;
         let x=start+b*.5-lean*h*.5;start+=b+1;
         w.coat(col,Hm.leather).board(x,y+h*.5,z,b,h,48,2.63,0,0,lean);
         for(let u of [.269,.789]){
          w.coat(i%3?0xb87d39:0x8b7552,Hm.bronze).board(x-lean*(u-.5)*h,y+h*u,z+24,b*.795,1.37,.531,.186,0,0,lean);
         }
       }
      }
    }
 }
 w.finish(groupCase,'冬夜书橱 '+angle);
}
readingShelves(-597,17,pi/2,514,3);
readingShelves(595,-111,-pi/2,337,2);
readingShelves(-183,548,pi,322,2);
{
 // 后壁拼板门与细长玻璃，铜件位置和门框相配。
 const w=new RoomKit(),door=group(furnishings,218,-280,578);door.rotation.y=pi;
 w.wood(0x67402b,0,309,-27,327,619,37,3.67);
 for(let s of [-1,1]){
  w.wood(0x654331,s*158,316,-4,38,629,56,2.967);
  w.wood(0x916142,s*146,321,21,11,632,18,2.224);
  for(let [h,y] of [[151,113],[242,342],[76,538]]){
    w.wood(0x4d3326,s*64,y,-3,111,h,6.24,2.24);
    for(let k of [-1,1]){
      w.wood(0x795037,s*64+k*54,y,1,8,h,9,.98);
      w.wood(0x795037,s*64,y+k*(h*.5-3),1,115,8,9,.98);
    }
  }
 }
 w.wood(0x72442b,0,627,3,361,44,48,4.141);
 w.coat(0x9f6c33,Hm.bronze).board(128,305,11,16.4,79.3,8,3.);
 w.button(128,316,22,12,12,13,12);
 w.line([[127,316,23],[112,316,32],[81,313,29]],5.06,13,8);
 w.finish(door,'嵌板门 · 蚀纹铜把');
}
function chairAt(x,z,a,col){
 const w=new RoomKit(),g=group(furnishings,x,-280,z);g.rotation.y=a;
 for(let s of [-1,1]){
  for(let t of [-1,1]){
   w.coat(0x43281d,Hm.burl).turn([[0,0],[11,0],[14,3],[14,11],[9,15],[8,22],[16,39],[18,74],[0,78]],16,s*131,0,t*104);
  }
 }
 w.wood(0x5c3d2c,0,68,0,295,47,238,8.9);
 w.coat(col,Hm.leather).board(0,105,0,314,73,269,23.8);
 w.coat(col,Hm.leather).board(0,158,23,235,61,225,27.14);
 w.coat(col,Hm.leather).board(0,254,-110,302,312,81,37.61,-.121);
 for(let s of [-1,1]){
  w.coat(col,Hm.leather).board(s*138,178,0,49,146,249,22.43,-.031);
  w.coat(col,Hm.leather).board(s*138,246,-1,74,64,264,29.35,-.027);
  w.coat(0x684732,Hm.sinew).line([[s*116,178,-75],[s*118,181,76],[s*113,177,118],[s*71,179,132],[0,177,128]],1.62,19,6);
  w.line([[s*153,197,-121],[s*151,211,74],[s*154,211,100]],1.92,12,5);
 }
 for(let row=0;row<3;row++)for(let j=-2;j<=2;j++){
  let h=227+59*row;
  w.coat(0x523026,Hm.leather).button(48*j,h,-67-.121*(h-254),5.92,5.13,4.56,9);
 }
 w.coat(0xad8546,Hm.velvet).board(36,249,-38,122,123,55,24,-.278,.216,-.167);
 w.finish(g,'阅读角 · 铜钉扶手椅');
}
chairAt(422,203,-2.034,0x62352b);
chairAt(-433,212,2.482,0x2c4939);
function standLamp(x,z){
 const g=group(furnishings,x,-280,z),w=new RoomKit();
 w.coat(0x876137,Hm.bronze).turn([[0,0],[53,0],[58,6],[53,14],[24,21],[19,29],[13,37],[9,49],[7,58],[5,74],[5,282],[13,289],[11,303],[5,309],[10,329],[12,341],[8,354],[0,361]],28);
 w.coat(0xf8bc63,Hm.bulb).button(0,366,0,19,29,19,13);
 for(let j=0;j<5;j++){
   let a=tau*j/5;
   w.coat(0x704f27,Hm.patina).line([[0,342,0],[12*S(a),344,12*C(a)],[81*S(a),321,81*C(a)]],1.629,7,5);
 }
 w.coat(0xb1733c,Hm.bulb).surface(144,7,(u,v,i)=>{
   let a=tau*u,r=81-v*43+(i%2?2.19:-2.31);
   return [r*S(a),320+106*v,r*C(a),(.687+.216*S(pi*v))*(i%2?.892:1.),u,v];
 },false,true);
 for(let [y,r] of [[320,82],[425,39]]){
   w.coat(0xc0945e,Hm.bronze).ring(0,y,0,r,2.863,pi/2,0,0,52,6);
 }
 w.finish(g,'阅读角 · 褶裥灯罩与铜灯架');
}
standLamp(-414,449);standLamp(461,416);
