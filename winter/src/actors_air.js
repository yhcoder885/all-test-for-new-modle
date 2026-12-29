// 只在一次呼气的起点采样唇线与方向。人物随后扭头时，已经呼出的雾不再跟着脸旋转。
function winterBreath(g,head,i,t,puff){
 const u=g.userData,r=g.position;
 const center=V(0,-.063,.104).applyMatrix4(head.matrixWorld);
 const axis=V(0,-.024,1).transformDirection(head.matrixWorld);
 const period=(i<5?2.743:3.34)+.228*S(i*9.31);
 const memory=u.mist||(u.mist={samples:[]});
 const dt=t-memory.time;
 if(!(dt>=0&&dt<.413))memory.samples.length=0;
 for(let k=0;k<2;k++){
   const age=(t+period*2+i*1.823-.217*k)%period;
   if(age>1.379)continue;
   const born=t-age;
   let stamp=memory.samples[k];
   if(!stamp||abs(stamp.time-born)>.0001){
     const blend=dt>.001&&dt<.413?clamp(age/dt):0.;
     const fixed=point=>point.clone();
     const mouth=fixed(center),forward=fixed(axis),base=fixed(r);
     if(blend>0){
       mouth.lerp(memory.mouth,blend);base.lerp(memory.base,blend);
       forward.lerp(memory.forward,blend).normalize();
     }
     stamp=memory.samples[k]={mouth,base,forward,time:born};
   }
   const size=g.scale.x;
   const offset=r.clone().sub(stamp.base);
   const drag=(i===21?.414:.197)*smooth(age/1.253);
   const lag=offset.clone().clampLength(0,drag);
   const origin=stamp.mouth.clone().add(offset).sub(lag);
   origin.addScaledVector(stamp.forward,size*(.276*(1.-Math.exp(-2.676*age))+.039*age));
   origin.x+=.064*age*S(.816*born+i)+.039*age*age;
   origin.y+=.132*age*age+.041*age;
   origin.z+=.046*age*S(.631*t+i)+.018*age*age;
   const strength=smooth(age/.188)*(1.-smooth((age-.51)/.869));
   puff(origin,(.024+.099*age)*strength*size,.954+.246*S(age*4+i));
 }
 memory.time=t;
 memory.mouth=center;memory.base=r.clone();memory.forward=axis;
}
function risingCoffee(g,t,puff){
 const surface=g.userData.coffee.matrixWorld;
 for(let k=0;k<2;k++){
   let age=(t*.763+k*.5)%1;
   const swing=.008+.024*age;
   const steam=V(swing*S(t*3.88-age*4.74),.023+.197*age,swing*C(t*3.51+age*2.63)).applyMatrix4(surface);
   puff(steam,(.0143+.032*age)*S(pi*age),1.79-.515*age);
 }
}
