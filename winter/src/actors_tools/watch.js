() => {
 // 只改观察方式与输入，不修改被测网格、材质、可见性判断、动作或渲染路径。
 const eye=V(),centre=V(),ahead=V(),side=V();
 const place=(x,y,z,h,az=null)=>{
   frame(x,y,z);focus.value=h===undefined?x.distanceTo(y):h;
   if(az!==null)cam.rotateZ(az);
 };
 const walker=(where,look)=>{
   user.copy(where);
   const delta=look.clone().sub(where);
   yaw=Math.atan2(-delta.x,-delta.z);
   pitch=clamp(Math.atan2(delta.y,Math.hypot(delta.x,delta.z)),-1.22,1.329);
 };
 const cameraOf=(p,a,b,lens)=>{
   const point=x=>V(...x).multiplyScalar(p.scale.x).applyQuaternion(p.quaternion).add(p.position);
   place(point(a),point(b),lens);
 };
 // 等待时瞬时速度为零，取停步前后相邻点的切向，避免相机落入演员体内。
 const walkingTangent=(i,t)=>{
   for(const dt of [.03,.12,.39,.85,1.61]){
     const delta=streetRoute(i,t+dt).sub(streetRoute(i,t-dt));
     if(delta.lengthSq()>.0000001)return delta.normalize();
   }
   return V(0,0,1);
 };
 const targetName={normalStep:5,crown:22,tea:22,ribbon:9,step:0,meet:9,snap:21,drop:22,platform:21,seated:23,cuff:22,neck:22,glance:22,driver:21,sip:22,palm:22,temple:10,follow:9,encounter:5,skate:0,letter:5,cafe:22,coach:23};
 window.castFrame=(job,k,now,u,stepTime,quality)=>{
   if(!k){
     t=now;clearInput();
     velocity.set(0,0,0);airOffset=0;airShift=0;
     if(job==='film')mode='film';
     else if(job==='detail'){mode='walk';detailTour();}
     else if(job==='sphere'){mode='walk';overview();}
     else if(['arrival','follow','encounter'].includes(job))walk();
     else mode='inspect';
   }
   t=now;
   const index=targetName[job]??-1;
   if(job==='pursuit'||job==='lines'){
     u=now-22;
     const p=flightPose(t);
     // 两个四十秒周回。观察点不停顿地从右后经过侧面到左后，穿过尾部上方，
     // 在斜前方看鹿队迎面接近，最后回到初始相位。高度远离屋顶，半径避开球壁。
     ahead.copy(p.d).setY(0).normalize();
     side.set(-ahead.z,0,ahead.x);
     const theta=1.89+.79*C(tau*u/40)+.71*S(tau*u/80);
     const radius=13.2+1.29*S(tau*u/20);
     centre.copy(p.p).addScaledVector(ahead,3.41);
     eye.copy(centre).addScaledVector(ahead,radius*C(theta)).addScaledVector(side,radius*S(theta));
     eye.y+=3.64+2.11*S(tau*u/16);
     const origin=V(0,16,0),d=eye.distanceTo(origin);
     if(d>46)eye.lerp(origin,1.-(46+5*(1.-Math.exp((46-d)/5)))/d);
     place(eye,centre,56);
   }else if(['harness','driver','antlers','runner','wake','wing','rack','platform','band','cargo'].includes(job)){
     skyPass(t);flyTeam(t);
     const h=smooth(u/4);
     const stag=team[job==='antlers'?3:1].animal;
     const focus=(part,a,b,z)=>{
       const point=x=>V(...x).applyMatrix4(part.matrixWorld);
       place(point(a),point(b),z);
     };
     if(job==='harness')focus(stag,[-.881+1.938*h,.336-.392*h,.923+.46*S(pi*h)],[.041+.15*(h-.5),.074,.254],57);
     if(job==='cargo')focus(sleigh,[-1.63+.969*h,1.66+.47*S(pi*h),.769-1.242*h],[-.827,.684,.028],55);
     if(job==='rack')focus(team[2].head,[.511+.667*h,.777+.159*S(h*pi),-.706+1.471*h],[.01,.457,.026],58);
     if(job==='platform')focus(sleigh,[.712-.159*h,.322+.161*h,.294-.209*h],[.472,-.133,0],61);
     if(job==='band')focus(stag,[-.871+.967*smooth(u/3.),.452+.146*S(u*.96),.433+.123*S(u*1.17)],[-.524+.407*smooth(u/3.),.162,.138],63);
     if(job==='driver')focus(sleigh,[1.031-.43*h,.729+.659*h,1.174-.668*h],[.092,.773,.139],57);
     if(job==='runner')focus(sleigh,[.843-1.831*h,-1.339-.489*S(pi*h),1.379-.758*h],[-.014,-.29,.083],66);
     if(job==='antlers')focus(stag,[2.32-.489*h,.828+.38*S(pi*h),-1.367+2.94*h],[.237,.293,.0],59);
     if(job==='wake')focus(sleigh,[-4.878+.9*h,-.544+1.718*h,2.281-4.67*h],[-.96,-.096,0],58);
     if(job==='wing')focus(sleigh,[5.67,-1.68+3.379*h,-12.4],[5.2,.024,0],54);
   }else if(job==='arrival'){
     walker(V(-14.7,1.65,4.14),flightPose(t).p);
   }else if(job==='sphere'){
     orbit.a=.07+.022*u;
   }else if(job==='follow'){
     // 真实步行模式，在抱礼物的人面前、侧面、身后通过。原始角色自行做绕行与停步。
     const p=streetRoute(9,t),z=2.24-3.79*smooth((u-.88)/7.44);
     eye.set(p.x-1.08-.173*C(u),1.65,p.z+z);
     centre.copy(people[9].g.position).setY(1.077);
     if(k===0)centre.copy(p).setY(1.077);
     walker(eye,centre);
   }else if(job==='encounter'){
     // 邮差行进方向上的静止镜头，观察侧身、回望、绕开及恢复。
     const p=k?people[5].g.position:streetRoute(5,t);
     walker(V(1.403,1.65,18.82),centre.copy(p).setY(1.133));
   }else if(job==='snap'){
     const p=flightPose(t);
     ahead.copy(p.d).setY(0).normalize();side.set(-ahead.z,0,ahead.x);
     centre.copy(p.p).addScaledVector(ahead,.56);
     eye.copy(centre).addScaledVector(side,2.12+13.51*smooth(u/5)).addScaledVector(ahead,-.952);
     eye.y+=.663+1.47*smooth(u/5);
     place(eye,centre,53);
   }else if(job==='normalStep'){
     const p=streetRoute(5,t),tangent=walkingTangent(5,t);
     const a=smooth(u/3.25);
     const lateral=V(-tangent.z,0,tangent.x);
     eye.copy(p).addScaledVector(lateral,.703+.205*S(pi*a)).addScaledVector(tangent,.689-1.248*a);
     eye.y=.124+.101*S(pi*a);centre.copy(p).setY(.148);
     place(eye,centre,43);
   }else if(job==='ribbon'){
     const p=streetRoute(9,t),tangent=walkingTangent(9,t);
     const a=smooth(u/3);
     const lateral=V(tangent.z,0,-tangent.x);
     eye.copy(p).addScaledVector(lateral,-.83+1.61*a).addScaledVector(tangent,.638+.458*S(pi*a));
     const size=people[9].g.scale.x;
     eye.y=(1.14+.219*C(2*pi*a))*size;
     centre.copy(p).addScaledVector(tangent,.346*size).setY(.927*size);
     place(eye,centre,46);
   }else if(job==='crown'){
     const f=smooth(u/3.);
     cameraOf(people[22].g,[.341-.701*f,1.449+.304*S(f*pi),.387-.222*S(f*pi)],[0,1.382,.089],42);
   }else if(job==='tea'){
     const f=smooth(u/2.5),g=people[22].g;
     const pos=V(.332,.8767,.109).applyAxisAngle(V(0,1,0),-.716);
     cameraOf(g,pos.clone().add(V(.271-.516*f,.102+.309*S(pi*f),.197+.168*S(f*pi))).toArray(),pos.clone().add(V(.026,.076,.011)).toArray(),38);
   }else if(job==='meet'){
     const p=streetRoute(9,t);
     const a=smooth(u/3);
     place(p.clone().add(V(-.529+1.041*a,1.053+.28*S(pi*a),.981)),p.clone().add(V(0,.986,.206)),43);
   }else if(job==='drop'){
     const pos=V(.332,.8767,.109).applyAxisAngle(V(0,1,0),-.716);
     cameraOf(people[22].g,pos.clone().add(V(.33,.129,.247)).toArray(),pos.clone().add(V(.041,.067,0)).toArray(),43);
   }else if(job==='step'){
     const p=skatingRoute(0,t);
     const tangent=skatingRoute(0,t+.044).sub(skatingRoute(0,t-.044)).normalize();
     const lateral=V(-tangent.z,0,tangent.x);
     const phase=smooth(u/4);
     eye.copy(p).addScaledVector(lateral,.929).addScaledVector(tangent,.481-1.012*phase);
     eye.y=.095+.096*S(phase*pi);
     centre.copy(p).setY(.174);
     place(eye,centre,47);
   }else if(job==='skate'){
     const p=skatingRoute(0,t);
     const tangent=skatingRoute(0,t+.044).sub(skatingRoute(0,t-.044)).normalize();
     const lateral=V(-tangent.z,0,tangent.x);
     const phase=smooth((u-.52)/5.68);
     eye.copy(p).addScaledVector(lateral,1.71).addScaledVector(tangent,.79-2.01*phase);
     eye.y=.137+.954*phase;
     centre.copy(p).setY(.432+.397*phase);
     place(eye,centre,62);
   }else if(job==='letter'){
     const p=streetRoute(5,t);
     eye.copy(p).add(V(-.873,1.22,-.91));
     centre.copy(p).add(V(-.133,1.084,.0));
     place(eye,centre,59);
   }else if(job==='temple'){
     animateCast(t);
     const f=smooth(u/2.25);
     cameraOf(people[10].g,[-.18-.262*f,1.359+.172*f,.48-.358*f],[0,1.494,.055],43);
   }else if(job==='neck'){
     const f=smooth(u/3.);
     cameraOf(people[22].g,[-.363+.893*f,1.143+.125*f,.323+.116*S(f*pi)],[0,1.268,.102],43);
   }else if(job==='glance'){
     const f=smooth(u/5.);
     cameraOf(people[22].g,[.231-.329*f,1.367+.065*S(f*pi),.458],[.015,1.318,.139],37);
   }else if(job==='cuff'){
     const f=smooth(u/2.75);
     animateCast(t);
     const g=people[22].g;
     const cup=g.userData.cup;
     const eye=V(.239+.139*f,.244-.069*f,.185+.068*S(f*pi)).applyQuaternion(cup.quaternion).add(cup.position);
     const finger=V(.128,.053,-.104).applyQuaternion(cup.quaternion).add(cup.position);
     cameraOf(g,eye.toArray(),finger.toArray(),49);
   }else if(job==='sip'){
     cameraOf(people[22].g,[.407,1.397,.546],[.08,1.237,.228],41);
   }else if(job==='palm'){
     const f=smooth(u/1.75);
     const g=people[22].g;
     animateCast(t);
     const cup=g.userData.cup;
     const eye=V(.312-.281*f,.173+.192*f,.196-.075*f).applyQuaternion(cup.quaternion).add(cup.position);
     const finger=V(.107,.064,.001).applyQuaternion(cup.quaternion).add(cup.position);
     cameraOf(g,eye.toArray(),finger.toArray(),49);
   }else if((job==='fixed'||job==='cafe'&&u>=5.749)&&typeof warmCups!=='undefined'&&warmCups.length){
     // 咖啡馆组的第二机位靠近固定杯，观察热气与手里那一杯的差别。
     const m=warmCups[0],local=V(.117,.196,.336).applyQuaternion(seatCafe.g.quaternion);
     place(m.clone().add(local),m.clone().add(V(0,.036,0)),48);
   }else if(job==='cafe'){
     cameraOf(people[22].g,[.62-.98*smooth((u-.54)/5.327),1.356,.859],[.082,1.126,.212],52);
   }else if(job==='seated'){
     const {car,seat}=riderSpots[0];
     const p=groupForCamera(car,seat);
     cameraOf(p,[.142-.327*smooth(u/3.),.286,.838],[0,.194,.327],58);
   }else if(job==='coach'){
     const {car,seat}=riderSpots[0];
     const p=groupForCamera(car,seat);
     cameraOf(p,[.279,1.218,.928],[0,1.11,.033],66);
   }
   renderer.info.reset();
   draw(stepTime);
   const camera=cam.position.toArray();
   const seen=[sleigh,...team.map(o=>o.animal)].map(o=>+o.userData.near);
   const actor=people[index],g=actor&&actor.g;
   return {
     frame:k,job,mode,cut:job==='cafe'&&u>=5.749?'fixed':job,time:t,air:flightTime(t),tail:tailClock.value,position:sleigh.position.toArray(),
     visible:seen.join(''),camera,rotation:cam.quaternion.toArray(),lens:cam.fov,
     size:[view.width,view.height],calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,
     actor:index,pose:g?g.position.toArray():null,eyeDistance:g?Math.hypot(g.position.x-cam.position.x,g.position.z-cam.position.z):null,
     safe:mode==='walk'?safe(user.x,user.z):null,
     jpg:view.toDataURL('image/jpeg',quality)
   };
 };
 function groupForCamera(car,seat){
   const u=angleAt(t)-cars.indexOf(car)*.195;
   return {
     position:V(seat.x,seat.y-.401,seat.z).applyAxisAngle(V(0,1,0),u).add(railPoint(u,33,0)),
     quaternion:new T.Quaternion().setFromAxisAngle(V(0,1,0),u+seat.yaw),scale:V(1,1,1)
   };
 }
}
