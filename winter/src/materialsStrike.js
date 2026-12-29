// 钟舌圆头沿枢轴下方的圆弧摆动。逐段求它首次碰到钟腹内壁的极角，禁止继续穿进铜壁。
function strokeLimit(points,pivot,length,radius){
 function airGap(q){
  const x=length*S(q),y=pivot-length*C(q);
  let closest=Infinity;
  for(let i=1;i<points.length;i++){
   let a=points[i-1],b=points[i],dx=b.x-a.x,dy=b.y-a.y;
   let u=clamp(((x-a.x)*dx+(y-a.y)*dy)/max(1e-9,dx*dx+dy*dy));
   closest=min(closest,Math.hypot(x-a.x-dx*u,y-a.y-dy*u));
  }
  return closest-radius;
 }
 let left=0,right=.019;
 while(right<1.2&&airGap(right)>0){left=right;right+=.019}
 for(let j=0;j<24;j++){
  let a=(left+right)*.5;
  if(airGap(a)>0)left=a;else right=a;
 }
 return {angle:left,airGap};
}
const smallStrike=strokeLimit(porchCasting.parameters.points.slice(0,6),-.222,.539,.082);
const largeStrike=strokeLimit(towerBell.parameters.points.slice(0,6),-.343,1.031,.167);
const midnightChime=28.585;
let attackSeconds=0,manualStrike=.339;
let restPorch=0,restBelfry=0,restBall=0,restTower=0;
function chimeAttack(){
 if(attackSeconds>0)return attackSeconds;
 let b=buffers.fx2;
 if(!b||!b.length)return .339;
 const a=b.getChannelData(0),n=min(a.length,Math.floor(b.sampleRate*.89));
 let peak=0;
 for(let i=0;i<n;i++)peak=max(peak,abs(a[i]));
 for(let i=0;i<n;i++)if(abs(a[i])>.083*peak)return attackSeconds=clamp(i/b.sampleRate,.285,.406);
 return .339;
}
function swingClappers(ding){
 let stage=mode==="film"?t-28.4:ding;
 let contact=mode==="film"?midnightChime-28.4:manualStrike;
 let small=0,large=0,prior=0;
 if(typeof loosenedSnow!=="undefined")loosenedSnow(stage-contact);
 if(stage>0&&stage<5.67){
  if(stage<contact){
   let u=stage/contact;
   small=large=u*u*(2.-u);
   prior=1.-smooth(u);
  }else{
   let t=max(0,stage-contact-.014);
   // 两支钟舌各有自己的有效悬长，撞击后释放，不再和吊架同相。
   const tone=(length,damping)=>{
    let w=sqrt(9.81/length);
    return (C(w*t)-.078*S(w*t))*Math.exp(-damping*t);
   };
   small=tone(.539,2.09);
   large=tone(1.031,1.731);
  }
 }else if(stage===0)prior=1;
 if(mode==="film")prior=0;
 // 前一记尚有角位移时，从已显示的吊架和钟舌位置重新加力。
 bronzeBell.rotation.z+=restPorch*prior;
 towerYoke.rotation.z=restBelfry*prior+(stage>0&&stage<8?.44*S(3.63*stage)*Math.exp(-stage*.626):0);
 towerClapper.rotation.z=restTower*prior-largeStrike.angle*large;
 pendulum.rotation.z=restBall*prior-smallStrike.angle*small;
 hammerPose.value.set(.539*S(pendulum.rotation.z),-.222-.539*C(pendulum.rotation.z),
  1.031*S(towerClapper.rotation.z),-.343-1.031*C(towerClapper.rotation.z));
}
