{
const overrideView=inViewOfCast;inViewOfCast=(g,i)=>{g.userData.near=true;g.userData.ppm=390;};
// 从已经装配的鞋和冰刃中提取实际可能触地的点。
const shoeCloud=[[],[]],bladeCloud=[];
const va=tailorPasses[0][0].geometry.attributes;
for(let k=0;k<va.position.count;k++){
 if(va.garment.getY(k)!==3||va.position.getY(k)>-.798)continue;
 const v=V().fromBufferAttribute(va.position,k);
 let side=Math.sign(v.x);
 shoeCloud[(side+1)/2].push(v.sub(V(.103*side,-.743,0)));
}
const blade=bootBladeTemplate.attributes.position;
for(let k=0;k<blade.count;k++){
 const v=V().fromBufferAttribute(blade,k);
 if(v.y<-.069)bladeCloud.push(v);
}
for(let side of [0,1]){
 let samples=new Set();
 for(let j=-50;j<100;j++){
   let c=C(.007*j),s=S(.007*j);
   samples.add(shoeCloud[side].reduce((a,b)=>a.y*c-a.z*s<b.y*c-b.z*s?a:b));
 }
 shoeCloud[side]=Array.from(samples);
}
function contactHeight(leg,cloud){
 const a=leg.ankle.matrixWorld.elements;
 let y=100;
 for(let p of cloud)y=min(y,p.x*a[1]+p.y*a[5]+p.z*a[9]+a[13]);
 return y;
}
console.log('48秒，每秒20次。两脚中最低点相对平地或冰面的高度、两次采样都在平稳支撑期的水平移动速度、转弯和间距。距离为米，角速度为弧度每秒。');
let nearest=Array.from({length:21},()=>[9,-1,-1]);
let maxVelocity=Array(21).fill(0),maxYaw=Array(21).fill(0),maxHover=Array(21).fill(-12),minHover=Array(21).fill(12);
let previous=[];
let slips=Array.from({length:21},()=>[]),feet=[],frameN=960,rate=20;
for(let k=0;k<frameN;k++){
 let u=k/rate;
 skyPass(u);flyTeam(u);animateCast(u);
 let out=[];
 for(let {g,head,i,legs} of people.slice(0,21)){
  let p=g.position;
  for(let j=0;j<21;j++){
   if(j===i)continue;
   let d=p.distanceTo(people[j].g.position);
   if(d<nearest[i][0])nearest[i]=[d,j,u];
  }
  if(!g.userData.near)g.updateMatrixWorld(true);
  let forward=V(0,0,1).applyQuaternion(g.quaternion);
  let ankles=legs.map(a=>V(0,i<5?-.117:-.087,.029).applyMatrix4(a.ankle.matrixWorld));
  let floor=Math.min(...legs.map((l,k)=>contactHeight(l,i<5?bladeCloud:shoeCloud[k])))-(i<5?.035:0);
  maxHover[i]=max(maxHover[i],floor);
  minHover[i]=min(minHover[i],floor);
  if(previous[i]){
    maxVelocity[i]=max(maxVelocity[i],p.distanceTo(previous[i].p)*rate);
    maxYaw[i]=max(maxYaw[i],forward.angleTo(previous[i].forward)*rate);
    for(let l=0;l<2;l++)if(legs[l].plant&&previous[i].plant[l]&&legs[l].oldV>.099&&legs[l].oldV<.401){
      const a=ankles[l],b=previous[i].ankles[l];
      slips[i].push(Math.hypot(a.x-b.x,a.z-b.z)*rate);
    }
  }
  out.push({p:p.clone(),forward,ankles,plant:legs.map(a=>!!a.plant&&a.oldV>.099&&a.oldV<.401)});
 }
 previous=out;
}
const rnd=x=>+x.toFixed(3);
for(let i=0;i<21;i++){
  slips[i].sort((a,b)=>a-b);
  let q=slips[i];
  if(maxHover[i]>.003||minHover[i]<-.003) throw new Error('脚底或冰刀明显离地 '+i+' '+minHover[i]+' '+maxHover[i]);
  console.log(i,'nearest',...nearest[i].map(rnd),'spd',rnd(maxVelocity[i]),'yaw',rnd(maxYaw[i]),'height',rnd(minHover[i]),rnd(maxHover[i]),'slip95/max',q.length?rnd(q[Math.floor(q.length*.95)]):'-',q.length?rnd(q.at(-1)):'-');
}

if(Math.min(...nearest.map(a=>a[0]))<.858)throw new Error('路线间距不足');
inViewOfCast=overrideView;
}
{
console.log('蒙皮后顶点，以下距离为毫米。feet 鞋底，hook 驾驶者手与握柄，drive 手与环柄之外的前牵索，box 手与礼盒，press 桌面，drink 杯环。');
const eyeStop=inViewOfCast;
inViewOfCast=(g,i)=>{g.userData.near=true;g.userData.ppm=990;};
const asRig=judgeRig;
judgeRig=(g,r)=>{const u=asRig(g,r);u.near=true;u.ppm=688;return u;};
function skin(g,i,region=4,side=1){
 const u=g.userData;
 const mesh=tailorPasses[u.style][0],a=mesh.geometry.attributes;
 const q=people.slice(0,i).filter(actor=>actor.g.userData.near&&actor.g.userData.style===u.style).length;
 const result=[];
 for(let k=0;k<a.position.count;k++){
   if(a.garment.getY(k)!==region)continue;
   const p=V().fromBufferAttribute(a.position,k);
   if(p.x*side<0)continue;
   const grip=V().fromBufferAttribute(a.grasp,k),weight=V().fromBufferAttribute(a.loadWeights,k);
   const f=a.pose.getZ(q)>.5&&p.x<0?.031:a.pose.getY(q);
   p.addScaledVector(grip,f);
   const wSum=weight.x+weight.y+weight.z;
   const bones=V().fromBufferAttribute(a.anchors,k);
   let pos=V();
   for(let j=0;j<3;j++){
     if(weight.getComponent(j)===0)continue;
     const base=256*i+bones.getComponent(j)*16;
     const matrix=new T.Matrix4().fromArray(coatAtlas.image.data,base);
     pos.addScaledVector(p.clone().applyMatrix4(matrix),weight.getComponent(j)/wSum);
   }
   result.push(pos);
 }
 return result;
}
function localTo(points,g){
 const m=g.matrixWorld.clone().invert();
 return points.map(p=>p.applyMatrix4(m));
}
function fmt(d){return Math.round(d*1000)}
function stats(v){return [fmt(Math.min(...v)),fmt(Math.max(...v)),fmt(v.reduce((x,y)=>x+y,0)/v.length)];}
const extreme={feet:[1,-1],hook:[1,-1],drive:[1,-1],box:[1,-1],press:[1,-1],drink:[1,-1]};
function range(k,x){extreme[k][0]=Math.min(extreme[k][0],x);extreme[k][1]=Math.max(extreme[k][1],x);}
for(let j=0;j<87;j++){
 const t=16+j*.093;
 skyPass(t);flyTeam(t);animateCast(t);
 for(let i of [0,5,9,21,22,23]){
   const {g,torso,legs,head,arms}=people[i];
   if(i===22){
     const cup=g.userData.cup;
     const points=localTo(skin(g,i),cup);
     const torus=points.map(p=>Math.hypot(Math.hypot((p.x-.073)/.928,(p.y-.063)/1.12)-.031,p.z)-.006);
     const h=skin(g,i,4,-1).map(p=>p.y-.868);
     const lip=V(0,-.067,.101).applyMatrix4(head.matrixWorld).applyMatrix4(cup.matrixWorld.clone().invert());
     const sipDistance=Math.hypot(Math.hypot(lip.x,lip.z)-.061,lip.y-.119);
     range('drink',Math.min(...torus));range('press',Math.min(...h));
     if(j===20)console.log('cup',t.toFixed(2),'finger/handle',fmt(Math.min(...torus)),torus.filter(x=>x<.002).length,'left',stats(h),'lip',fmt(sipDistance));
   }else if(i===9){
     const p=localTo(skin(g,i,4,-1).concat(skin(g,i,4,1)),g.userData.bundle);
     const d=p.map(v=>Math.max(abs(v.x)-.206,abs(v.y)-.112,abs(v.z)-.1175));
     range('box',Math.min(...d));
     if(j===20)console.log('gift',t.toFixed(2),stats(d),'through',d.filter(x=>x<-.004).length,'x',stats(p.map(v=>v.x)));
   }else if(i===21){
      for(let s of [-1,1]){
        const start=handle(-s,t);
        const end=reins.find(item=>item.s===-s&&item.i===0).links[0].position;
        const cord=new T.Line3(start,end);
        const p=localTo(skin(g,i,4,s),sleigh);
        const d=p.map(v=>v.distanceTo(cord.closestPointToPoint(v,true,V()))-.0136);
        let hand=arms[(s+1)/2].wrist.children[0];
        const center=V(-.027218*s,0,.081),axis=V(.2183*s,.88175,.41817);
        const grip=new T.Line3(center.clone().addScaledVector(axis,-.079),center.clone().addScaledVector(axis,.079));
        const points=localTo(skin(g,i,4,s),hand);
        range('hook',Math.min(...points.map(v=>v.distanceTo(grip.closestPointToPoint(v,true,V()))-.01015)));
        const anchor=gripBail(s).applyMatrix4(hand.matrixWorld).applyMatrix4(sleigh.matrixWorld.clone().invert());
        if(anchor.distanceTo(start)>.001)throw new Error('缰绳接点偏移 '+anchor.distanceTo(start));
        range('drive',Math.min(...d));
      }
   }else{
     const p=skin(g,i,3,-1).concat(skin(g,i,3,1));
     const q=p.map(o=>o.y-g.position.y);
     if(i===5)range('feet',Math.min(...q));
     if(j===0||j===33)console.log('shoe',i,fmt(Math.min(...q)));
   }
 }
}
for(let k in extreme)console.log(k,extreme[k].map(fmt));
if(Math.max(Math.abs(extreme.hook[0]),Math.abs(extreme.hook[1]))>.0025||extreme.drive[0]<.013||extreme.box[0]<-.006||extreme.drink[0]<-.002||extreme.press[0]<-.0025||extreme.feet[1]>.008)
  throw new Error('手部或鞋底明显偏离道具与水平地表');
{
// 取真实点云。保守地把托碟视作一直到最高釉边的整圆柱，检查小指是否穿过。
{
 const center=V(.332,.8767,.109).applyAxisAngle(V(0,1,0),-.716);
 const actor=people[22].g;
 const cup=actor.userData.cup;
 let clearance=20,base=20,lowestFinger=20;
 for(let k=0;k<=160;k++){
   const t=16+k*.05;
   skyPass(t);flyTeam(t);animateCast(t);
   const hand=localTo(skin(actor,22),actor);
   for(let p of hand){
     p.sub(center);
     const gap=max(Math.hypot(p.x,p.z)-.103,p.y-.0118);
     clearance=min(clearance,gap);
     lowestFinger=min(lowestFinger,p.y+.0087);
   }
   base=min(base,cup.position.y-.8767);
 }
 console.log('顾客右手对托碟、桌面最小间隙与杯座相对托碟凹槽高度（毫米）', [clearance,lowestFinger,base].map(v=>(1000*v).toFixed(2)));
 if(clearance<.0014||lowestFinger<.011||abs(base)>.0004)throw new Error('托碟、杯子或右手指姿态异常');
}

}

inViewOfCast=eyeStop;judgeRig=asRig;

}
{
console.log('静止相机横向三种偏移。角色编号、最近间距、到达时刻、初始偏移与初始时刻、最大速度');
for(let i of [0,4,5,6,7,9,13,15,18,19,20]){
 mode="walk";
 let closest=[1.5,0,0,-1],accel=0,fast=0,g=people[i].g;
 for(let t0 of [4.1,7.8,14.7,17.2,22.6,25.4,31.8,34.1]){
   for(let offset of [0,-.368,.362]){
    cam.position.copy(routeSample(i,t0));
    cam.position.x+=offset;cam.position.y=1.62;
    let old=null;
    for(let j=0;j<130;j++){
      const t=t0-3.5+j/20;
      steerPerson(i,t,g);
      const d=Math.hypot(g.position.x-cam.position.x,g.position.z-cam.position.z);
      if(d<closest[0])closest=[d,t,offset,t0];
      if(old)fast=max(fast,old.distanceTo(g.position)*20);
      old=g.position.clone();
    }
   }
 }
 if(closest[0]<.503)throw new Error('角色与静止相机距离不足');
 console.log(i,closest.map(a=>a.toFixed(3)),fast.toFixed(2));
}

}

{
 let maxTravel=0,worst=0,anchor=airLine(34).distanceTo(V(0,16,-4));
 let initial=airLine(0);
 for(let j=0;j<2400;j++){
   let u=j/30;
   maxTravel=max(maxTravel,airLine(u+1/30).distanceTo(airLine(u)));
 }
 for(let j=0;j<=400;j++){
   let t0=j*.1;
   airOffset=0;airShift=0;
   let start=flightPose(t0).p;
   alignAir(flightTime(t0)-t0,t0,10,34-(t0+14));
   worst=max(worst,flightPose(t0).p.distanceTo(start),flightPose(t0+14).p.distanceTo(airLine(34)));
 }
 let slowest=1;
 for(let t0 of [102.493,4029.414,7782.676,12943.66,26372.382,86400,864012.197]){
   airOffset=0;airShift=0;
   let start=flightPose(t0).p;
   alignAir(flightTime(t0)-t0,t0,10,34-(t0+14));
   worst=max(worst,flightPose(t0).p.distanceTo(start),flightPose(t0+14).p.distanceTo(airLine(34)));
   for(let j=0;j<300;j++){
      let now=t0+j/30;
      slowest=min(slowest,30*(flightTime(now+1/30)-flightTime(now)));
   }
 }
 console.log("长时间运行后切入近景的最小时间倍率",slowest);
 if(slowest<.084)throw new Error("长时间运行后近景时钟倒转");
 const loop=airLine(80).distanceTo(initial);
 console.log("双圈路径闭合、主片锚点、近景切入和跟随最大误差",loop,anchor,worst,"速度样本每帧最大位移",maxTravel);
 if(max(loop,anchor,worst)>1e-7||maxTravel>.194)throw new Error('雪橇轨迹偏差');
}
{
mode='inspect';
const previousGate=inViewOfCast;
inViewOfCast=(g,i)=>{g.userData.near=i<5;g.userData.ppm=100;};
const gapMin=Array.from({length:5},()=>({pier:[9],spring:[9],shore:[9]}));
const pierDistance=(x,z)=>Math.hypot(max(-11.63-x,x+8.82,0.),max(.84-z,z-3.081,0.));
const springDistance=(x,z)=>Math.hypot(max(0,abs(x+20.132)-1.22),max(0,abs(z-4.711)-.814));
const point=V();
let ankleAngle=0;
const shank=V(0,1,0);
function record(actor,where,r,label,t){
 const {g,i}=actor,lim=gapMin[i];
 const x=where.x,z=where.z,d=pierDistance(x,z)-r*g.scale.x,h=springDistance(x,z)-r*g.scale.x;
 if(d<lim.pier[0])lim.pier=[d,t,x,z,label];
 if(h<lim.spring[0])lim.spring=[h,t,x,z,label];
 if(label==='root'&&d<lim.shore[0])lim.shore=[d,t,x,z,label];
}
for(let j=0;j<2850;j++){
 const u=j/30;
 animateCast(u);
 inspectHands(u);
}
function inspectHands(u){
 for(let actor of people.slice(0,5)){
  const {g,arms,legs}=actor;
  record(actor,g.position,0,'root',u);
  for(let l of legs){
    record(actor,l.ankle.getWorldPosition(point),.232,'blade',u);
    ankleAngle=max(ankleAngle,shank.angleTo(point.copy(shank).applyQuaternion(l.ankle.quaternion))*180/pi);
  }
  for(let a of arms){
    record(actor,a.wrist.getWorldPosition(point),.187,'glove',u);
    record(actor,a.elbow.getWorldPosition(point),.081,'sleeve',u);
  }
 }
}
function report(msg){
 console.log(msg);
 gapMin.forEach(({pier,spring},i)=>{
    console.log(i,'码头',pier[0].toFixed(3),pier[4],pier[1].toFixed(2),'泉眼',spring[0].toFixed(3),spring[4],spring[1].toFixed(2));
    if(Math.min(pier[0],spring[0])<.24)throw new Error('滑冰者手脚距岸边构筑物不足 24 厘米');
 });
}
report('滑冰者 95 秒，每秒 30 次。手套、袖、冰刀使用关节外包半径，泉眼按矩形包围框检查。米，秒。');
mode='walk';
for(let i=0;i<5;i++)for(let edge of ['pier','spring']){
 const [dist,t0]=gapMin[i][edge];
 for(let shift of [-.677,-.327,0,.33,.686]){
    cam.position.copy(routeSample(i,t0));
    if(edge==='pier')cam.position.x+=shift;
    else cam.position.z+=shift;
    cam.position.y=1.61;
    for(let j=0;j<63;j++){
       let u=t0-2.4+j/15;
       animateCast(u);
       inspectHands(u);
    }
 }
}
report('加入静止玩家在边界内外五组位置的绕行，累计最小净空。');
console.log('滑冰时靴筒相对小腿最大偏角（度）',ankleAngle.toFixed(1));
if(!(ankleAngle<36))throw new Error('冰靴过度弯折');
inViewOfCast=previousGate;
mode='inspect';

}
{
const previous=inViewOfCast;
inViewOfCast=(g,i)=>{g.userData.near=true;g.userData.ppm=482;};
const farthest=new Map(),axis=V(0,-1,0);
let residual=0,lip=0,skinGap=1,skinDistance=0,noseGap=1,kneePeak=0;
const past=new Map();
for(let j=0;j<480;j++){
  const now=j/30;
  skyPass(now);
  flyTeam(now);
  animateCast(now);
  for(let {g,i,arms,head,legs} of people){
    if(i>=5&&i<21)for(let l of legs){
      const q=l.knee.quaternion,prior=past.get(l);
      if(prior)kneePeak=max(kneePeak,prior.angleTo(q)*30*180/pi);
      past.set(l,q.clone());
    }
    for(let arm of arms){
      const delta=axis.angleTo(axis.clone().applyQuaternion(arm.wrist.quaternion))*180/pi;
      if(!farthest.has(i)||delta>farthest.get(i))farthest.set(i,delta);
    }
    if(i===22){
      const {cup,coffee}=g.userData;
      let up=V(0,1,0).transformDirection(coffee.matrixWorld);
      residual=max(residual,up.distanceTo(V(0,1,0)));
      if(cup.rotation.x<-.31){
        const batch=facePasses[g.userData.profile][0];
        const a=batch.geometry.attributes;
        const faceMap=cup.matrixWorld.clone().invert().multiply(head.matrixWorld);
        let rim=1.;
        for(let k=0;k<a.position.count;k++){
          if(a.region.getY(k)!==0)continue;
          const v=V().fromBufferAttribute(a.position,k);
          if(v.y>-.012||v.z<.034||abs(v.x)>.057)continue;
          const q=v.clone().addScaledVector(V().fromBufferAttribute(a.smile,k),a.expression.getY(0)/7500.).applyMatrix4(faceMap);
          const side=Math.hypot(q.x,q.z)-(.064+min(0.,q.y-.111)*.094);
          const gap=max(q.y-.12,side);
          skinGap=min(skinGap,gap);
          if(v.y<-.053&&v.y>-.075)rim=min(rim,gap);
          if(v.y>-.053)noseGap=min(noseGap,gap);
        }
        skinDistance=max(skinDistance,rim);
        const p=V(0,-.067,.101).applyMatrix4(head.matrixWorld).applyMatrix4(cup.matrixWorld.clone().invert());
        lip=max(lip,Math.hypot(Math.hypot(p.x,p.z)-.061,p.y-.119));
      }
    }
  }
}
let peak=Math.max(...farthest.values());
console.log("每秒 30 帧，采样 16 秒。手掌轴与前臂最大夹角（度），演员全体、顾客、三名邮差",
  [peak,farthest.get(22),farthest.get(5),farthest.get(11),farthest.get(18)].map(a=>a.toFixed(2)));
console.log("水平液面向上单位向量偏差、饮用段口沿最大间距（米）",residual,lip);
console.log('饮用段脸部最深接触、口唇顶点与杯沿最远间隙、鼻尖最近间隙（毫米）',
  [skinGap,skinDistance,noseGap].map(x=>(x*1000).toFixed(2)));
console.log('走路时膝关节每秒最大角度变化（度）',kneePeak.toFixed(1));
if(!(skinGap>-.002&&skinDistance<.003&&noseGap>.002&&kneePeak<430))throw new Error('脸与茶杯的接触或步态弯膝速度异常');
if(!(peak<72&&residual<.000001&&lip<.004))throw new Error('手腕弯曲、杯身或液面约束异常');
inViewOfCast=previous;

}
{
mode="walk";
console.log("同排和邻道同时避让的最小距离。当前角色、最近人距、双方编号、放置时刻、横向偏移、最挤时刻、最小相机距离。单位米、秒。");
let worst=[3],samples=0;
for(let i of [0,3,4,5,6,7,9,10,12,13,15,18,19,20]){
 let closest=[4],worstUser=[4];
 const zone=i<5?[0,5]:i<13?[5,13]:[13,21];
 for(let at of [4.12,9.06,15.14,20.87,24.52,31.79,39.71]){
   for(let offset of [0,-.386,.368]){
    cam.position.copy(routeSample(i,at));cam.position.x+=offset;cam.position.y=1.62;
    for(let j=0;j<77;j++){
      const t=at-3.3+j/12;
      for(let k=zone[0];k<zone[1];k++)steerPerson(k,t,people[k].g);
      let center=people[i].g.position;let dx=center.x-cam.position.x,dz=center.z-cam.position.z,d=Math.hypot(dx,dz);
      if(d<worstUser[0])worstUser=[d,i,at,offset,t];
      for(let k=zone[0];k<zone[1];k++){
        if(k===i)continue;
        const other=people[k].g.position,dist=other.distanceTo(center);
        const row=[dist,i,k,at,offset,t];
        if(dist<closest[0])closest=row;
        if(dist<worst[0])worst=row;
        samples++;
      }
    }
   }
 }
 console.log(i,closest.map(x=>Math.round(x*1000)/1000).join(' '),'user',worstUser[0].toFixed(3));
}
console.log('同时擦肩样本数、最小间距与双方编号',samples,worst.slice(0,3));
if(worst[0]<.625)throw new Error("绕行玩家时两位居民未留足肩宽");
mode="inspect";

}
{
// 车夫、顾客与乘客双脚在同一时间窗内保持接地。取鞋跟、前掌两个区域内的几何最低点。
const rideDraw=judgeRig,rideView=inViewOfCast;
judgeRig=(o,r)=>{let u=rideDraw(o,r);u.near=true;u.ppm=489;return u;};
inViewOfCast=g=>{g.userData.near=true;g.userData.ppm=489;};
const flatSets=[];
for(let i of [21,22,23]){
 const {g,legs}=people[i];
 const a=tailorPasses[g.userData.style][0].geometry.attributes;
 const clouds=[[],[],[],[]];
 for(let k=0;k<a.position.count;k++){
   if(a.garment.getY(k)!==3||a.position.getY(k)>-.792)continue;
   const v=V().fromBufferAttribute(a.position,k);
   const s=Math.sign(v.x);
   if(v.z<.022||v.z>.068)clouds[(s+1)+(v.z>.068?1:0)].push(v.sub(V(.103*s,-.743,0)));
 }
 flatSets.push({i,g,legs,clouds,min:1,max:-1});
}
for(let frame=0;frame<480;frame++){
 const t=frame/30;
 skyPass(t);flyTeam(t);animateCast(t);
 for(let item of flatSets){
   const {i,g,legs,clouds}=item;
   for(let k=0;k<4;k++){
     const basis=legs[k>>1].ankle.matrixWorld.clone();
     if(i===21)basis.premultiply(sleigh.matrixWorld.clone().invert());
     const a=basis.elements;
     let h=1;
     for(let p of clouds[k])h=Math.min(h,p.x*a[1]+p.y*a[5]+p.z*a[9]+a[13]);
     h-=i===21?-.221:i===22?.0555:g.position.y;
     item.min=Math.min(item.min,h);item.max=Math.max(item.max,h);
   }
 }
}
for(let {i,min:lo,max:hi} of flatSets){
 console.log('16 秒坐姿测试，演员编号、鞋跟与前掌间隙范围（毫米）',i,[lo,hi].map(x=>(x*1000).toFixed(2)));
 if(lo<-.001||hi>.001)throw new Error('乘客靴底悬空或穿过地面');
}
judgeRig=rideDraw;inViewOfCast=rideView;

}
{
// 首帧有近旁屏外角色，随后急转进视锥。检查脚踝求解与远处印迹更新是否共享正确的状态。
{
 const saved=cam.position.clone(),orientation=cam.quaternion.clone();
 for(let actor of people.slice(0,21))for(let l of actor.legs)l.goal=undefined;
 for(let k=0;k<12;k++){
   const tt=46+k*.067;
   frame(V(.15,1.36,18),V(.15+S(k*.634)*4,1.61,18+C(k*.634)*4),57);
   cam.updateMatrixWorld();cam.updateProjectionMatrix();
   skyPass(tt); flyTeam(tt); animateCast(tt);
   for(let actor of people.slice(0,21)){
     if(!actor.g.userData.near)continue;
     for(let l of actor.legs)if(!Number.isFinite(l.ankle.matrixWorld.elements[13]))throw new Error('居民转入视锥时脚踝无效');
   }
 }
 cam.position.copy(saved);cam.quaternion.copy(orientation);
}

}
