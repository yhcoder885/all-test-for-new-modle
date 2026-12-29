// 湖口堆积的雪有贴水的薄唇、受风的脊和向路面渐矮的背坡。视线走低时最内圈始终没入冰下。
// a 为沿湖岸的弧角，r 为近似向外法距（米），与世界坐标的转换不依赖相机或缩放。
function shoreProfile(a,r){
 const tide=.106*S(7*a+.88)+.073*S(17*a)+.034*S(38*a+1.77)+.022*S(71*a+.64);
 const ridge=.164+.066*S(5*a+.5)+.052*S(12*a)+.029*C(23*a+.65)+.013*S(71*a);
 const inner=.294+.113*S(6*a+.56)+.041*C(23*a)+.027*S(77*a+.51);
 const rear=.545+.204*S(9*a)+.103*C(17*a)+.063*C(37*a+.76);
 const q=r-tide;
 const shape=Math.exp(-Math.pow(q/max(.15,q<0?inner:rear),2));
 const changes=.018*S(34*a+r*4.1)+.013*S(48*a-r*6.53)+.009*S(91*a+8.31*r)+.006*C(176*a-.34+r*5.1);
 let h=-.116+(.228+ridge*.697+changes)*Math.pow(shape,.742);
 h+=.058*Math.exp(-Math.pow((q+.213+C(3*a)*.078)/.168,2))*(.51+.54*C(25*a));
 h=max(h,-.126+(.231+.017*S(14*a))*Math.exp(-r*r*8.26));
 // 码头的落脚端：路面铲平，最下方两道梁插进两侧的积雪。
 let x=-17+8*(1+r/7)*S(a),z=6*(1+r/7)*C(a);
 const board=(1-smooth((abs(z-1.95)-.775)/.494))*smooth((x+12.)/.69);
 if(board>0)h=mix(h,min(h,.132+.017*S(a*76.6)-.028*r),board);
 return h;
}
function bankAt(x,z){
 const qx=(x+17)/8,qz=z/6;
 const s=Math.hypot(qx,qz);
 if(s<.837||s>1.24)return -.169;
 return shoreProfile(Math.atan2(qx,qz),7*(s-1));
}
const shoreBody=(()=>{
 const g=new T.BufferGeometry(),p=[],idx=[],N=672,W=27;
 for(let i=0;i<N;i++){
  const a=tau*i/N;
  for(let j=0;j<W;j++){
   const u=2*j/(W-1)-1,v=u<0?u*.862:u*1.636;
   const d=v*(.569+.431*u*u);
   const y=shoreProfile(a,d);
   p.push(-17+8*(1+d/7)*S(a),y,6*(1+d/7)*C(a));
   const k=i*W+j,b=(i+1)%N*W+j;
   if(j<W-1)idx.push(k,k+1,b,b,k+1,b+1);
  }
 }
 g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(idx);
 g.computeVertexNormals();
 const m=mesh(world,g,snowRoad.material);
 m.name='镜湖 · 双坡与挂冰';return m
})();
// 两圈连续索引允许从任一角度跨过 0°。每次找出最长一段不可见岸线，以一次绘制
// 提交其余部分，避免拆开两条不同雪线，也不需要每帧搬运顶点。
const rangeShore=(()=>{
 const full=shoreBody.geometry,N=672,W=27,L=32,stride=N/L;
 const p=full.attributes.position,bounds=[];
 for(let i=0;i<L;i++){
   let box=new T.Box3(),v=V();
   for(let k=0;k<(stride+1)*W;k++)box.expandByPoint(v.fromBufferAttribute(p,(stride*i*W+k)%p.count));
   box.expandByScalar(.071);bounds.push(box.getBoundingSphere(new T.Sphere()));
 }
 function version(step,rings){
  const geo=new T.BufferGeometry(),index=[];
  geo.attributes={...full.attributes};
  for(let i=0;i<2*N;i+=step){
   const u=i%N*W,v=(i+step)%N*W;
   for(let j=0;j<W-1;j+=rings){
    const k=min(j+rings,W-1);
    index.push(u+j,u+k,v+j,v+j,u+k,v+k);
   }
  }
  geo.setIndex(index);
  const per=index.length/(2*L);
  geo.setDrawRange(0,per*L);
  return {geo,per};
 }
 const levels=[version(1,1),version(3,2),version(7,3)];
 const seen=new Uint8Array(L);
 return (eye,mirror)=>{
   let near=1e8,first=0,largest=0,hidden=0;
   for(let i=0;i<L;i++){
     const b=bounds[i];
     seen[i]=+(viewCull.intersectsSphere(b)&&!behindMasonry(b));
     if(seen[i])near=min(near,b.distanceToPoint(eye.position));
   }
   shoreBody.visible=near<1e8;
   if(!shoreBody.visible)return;
   for(let i=0;i<L*2;i++){
    if(seen[i%L])hidden=0;
    else if(++hidden>largest){first=(i+1)%L;largest=hidden}
   }
   const ratio=eye.userData.focal*(mirror?.63:1)/max(.02,near);
   const {geo,per}=levels[ratio>18.5?0:ratio>5.43?1:2];
   shoreBody.geometry=geo;
   geo.setDrawRange(first*per,(L-largest)*per);
 }
})();
function bindShore(){
 const old=snowRoad.material;
 shoreBody.material=new T.ShaderMaterial({
   uniforms:{...old.uniforms,shore:{value:1}},
   vertexShader:old.vertexShader,fragmentShader:old.fragmentShader
 });
 for(let m of world.children)if(m.userData.mountainPass)m.material=shoreBody.material;
}
{
 for(let i=0;i<190;i++)rand();
 const states=seed;seed=354765688;
 const pebbles=[0x514942,0x534940,0x505057,0x484546,0x655547,0x5f605d,0x887365,0x767470];
 const sprigs=[0xaf7443,0xbd8c59,0x886446,0xad794e,0x796437,0xaf9368,0xb48949,0xc0a365];
 const point=(a,d)=>[-17+8*(1+d/7)*S(a),6*(1+d/7)*C(a)];
 const rocky=[];
 const keep=(x,z)=>x<-12.05||x>-8.81||z<.664||z>3.22;
 function schist(w,x,z,width,yaw,open){
  // 碎裂岩石保留同一层理方向，临水面较黑，顶端有风压后的不完整覆雪。
  const hh=width*(.461+.513*rand()),thick=width*(.54+.461*rand());
  let y=max(.014,bankAt(x,z))-.265*hh;
  for(let a=0;a<6.26;a+=.79)y=min(y,.052*hh+max(.014,bankAt(x+.58*width*C(a),z+.58*width*S(a))));
  rocky.push([x,z,width]);
  const f=rand()*tau,a0=.12+.93*rand(),lean=.4*(rand()-.5);
  const nx=width>.243?26:width>.116?18:11;
  const ny=width>.162?15:9;
  const bend=(t)=>Math.sign(t)*Math.pow(abs(t),.807+.115*C(f));
  const ca=C(yaw),sa=S(yaw);
  const snowHeight=width*(.092+.294*rand());
  function skin(u,v,cap){
   const a=tau*u,lo=.304+.225*C(f)+.34*S(a-f)+.218*C(2*a+f)+.134*S(3*a+.7)+.075*C(7*a);
   const lat=cap?mix(lo,pi*.5,v):pi*(v-.5);
   const rad=bend(max(0.,C(lat))),dy=bend(S(lat));
   const area=rad*(1+.115*S(2*a+f)+.053*C(4*a+2*f)+.049*S(5*a+1.6*lat));
   const step=(.063*S(lat*5.31+f)+.029*C(a*5+lat*9.8))*rad;
   const ch=cap?rad*(-.073+.166*smooth(v*7.5)+.081*S(pi*v)):0;
   let dx=width*((area+step+ch)*bend(S(a))+.17*dy),dz=thick*((area+.8*step+ch)*bend(C(a))+lean*dy);
   let dis=cap?(-.092*hh*(1-smooth(v*6.7))+snowHeight*smooth(v*3.92)*(1+.18*rad*S(3*a+f)+.206*step)):0;
   let h=y+hh*(dy+.064*rad*S(3*a+f)+.053*step)+dx*lean*.86+dis;
   h-=hh*smooth((-dy-.1)*1.27);
   let shade=cap?.49+.364*smooth(v*4):.437+.563*smooth((h-.018)/.093);
   return [x+ca*dx+sa*dz,h,z+ca*dz-sa*dx,shade,dy+.816*f,a0+dx+.56*dz]
  }
  const tier=width>.146?0:(width>.064?1:2);
  w.coat(pebbles[Math.floor(rand()*pebbles.length)],8,tier).surface(nx,ny,(u,v)=>skin(u,v,false),false,true,null,[9,6]);
  if(width>.071&&(!open||rand()>.61)&&!(width<.23&&a0>.865)){
   w.coat(0xe9f2ff,3,tier).surface(nx,Math.ceil(ny*.788),(u,v)=>skin(u,v,true),false,true,null,[9,5]);
  }
 }
 function thicket(w,x,z,h){
  if(rocky.some(([a,b,r])=>Math.hypot(a-x,b-z)<.093+r))return;
  // 一小束莎草。每片残叶先直立，顺沿湖的主风向从不同高度折弯。截面呈 V 形。
  const count=Math.floor(11+14*rand());
  for(let j=0;j<count;j++){
   const a=tau*rand(),r=.093*Math.sqrt(rand()),p=x+r*C(a),q=z+r*S(a);
   const height=h*(.37+rand()*.93);
   const root=max(.029,bankAt(p,q))-.074;
   const bend=rand(),angle=C(a)*.93,side=S(a),split=.71+.191*rand();
   const b=.0046+.007*rand(),seedhead=j<1&&height>.462;
   const curve=t=>{
    const lean=height*(.063*t+t*t*(.083+bend*.588)),fold=(t>split?(t-split)**2:0)*height*bend*17;
    return [p+angle*lean+.086*t*height,root+t*height-.59*lean*bend-fold,q+side*lean-.045*t*height];
   };
   let stalk=sprigs[Math.floor(rand()*sprigs.length)];
   const tier=j>7?2:1;
   if(seedhead){
    w.coat(stalk,7,1).line([curve(0),curve(.25),curve(.5),curve(.75),curve(1)],.004,10,5);
    const size=.013+.007*rand(),ends=curve(1),g=curve(.86);
    const incline=Math.atan2(ends[2]-g[2],ends[1]-g[1]);
    const curl=-Math.atan2(ends[0]-g[0],Math.hypot(ends[1]-g[1],ends[2]-g[2]));
    w.coat(0x684128,9,1).turn([[.001,-.034],[size,-.025],[size*1.07,.015],[size*.94,.081],[size*.86,.123],[size*.61,.133],[0,.138]],9,...ends,incline,0,curl);
   }else{
    w.coat(stalk,7,tier).surface(3,7,(u,v)=>{
     const r=curve(v),wid=b*(1-v**2),k=tau*u+v*1.93+a;
     return [r[0]+wid*(C(k)*side-S(k)*angle*.273),r[1],r[2]-wid*(C(k)*angle+S(k)*side*.273),.54+v*.58,u,v*height]
    },false,true);
   }
  }
 }
 const total=10;
 for(let s=0;s<total;s++){
  const w=new Workshop();
  const rockcount=s===9||s===0?5:2+Math.floor(3*rand());
  for(let j=0;j<rockcount;j++){
    const a=tau*(s+rand())/total,d=-.48+.927*rand();
    const scale=.129+.193*rand(),orientation=tau*rand();
    const count=3+Math.floor(rand()*4);
    for(let k=0;k<count;k++){
     let [x,z]=point(a+(k?rand()-.5:0)*scale*.568,d+(k?rand()-.5:0)*scale*2.51);
     if(!keep(x,z))continue;
     const r=scale*(k?(.122+.629*rand()):1);
     schist(w,x,z,r,orientation+.81*(rand()-.5),d<-.29);
    }
  }
  const rushes=(s===8?5:1+Math.floor(2.6*rand()));
  for(let j=0;j<rushes;j++){
   const a=tau*(s+rand())/total;
   const d=-.3+.773*rand();
   let [x,z]=point(a,d);
   if(!keep(x,z))continue;
   thicket(w,x,z,.214+.659*rand());
  }
  if(w.i.length)w.finish(world,'镜湖 · 片岩与莎草 '+s,craftMaterial,.0078)
 }
 seed=states;
}
