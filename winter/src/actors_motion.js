// 每个街区按弧长和停步时刻规划行走。零速等待后用平滑加速与减速接入下一个行程。
const squareStops=[.535,4.29];
const pathLane=16.08,cornerRadius=.75,halfTrip=pathLane+pi*cornerRadius;
const routeActors=[
  [halfTrip+8.72,11.2,1.94],[11.7,27.4,2.53],[18.41,33.1,1.53],[22.52,24.4,2.9],
  [8.55,21.95,1.7],[32.47,8.46,2.27],[36.06,3.25,1.86],[3.23,38.4,2.78]
];
function loopDistance(now,i){
 const period=44.9,[where,pause,hold]=routeActors[i-5],ramp=1.12,active=period-hold;
 let tau=(now-pause+period*8)%period;
 let revolutions=Math.floor((now-pause)/period);
 const q=clamp(tau-hold,0,active);
 const d=q<ramp?.5*q*q/ramp:q>active-ramp?active-ramp-.5*(active-q)**2/ramp:q-.5*ramp;
 const delta=2*halfTrip*d/(active-ramp);
 return revolutions*2*halfTrip+delta+.092*S(delta*.83+i)*S(delta*pi/(2*halfTrip));
}
function streetRoute(i,t){
 const west=i%2===0, sign=west?-1:1,r=cornerRadius;
 const arc=loopDistance(t,i)-loopDistance(22.8,i)+routeActors[i-5][0];
 const p=(arc+64*halfTrip)%(2*halfTrip),s=p%halfTrip;
 let x,z;
 if(s<pathLane){x=r;z=s-pathLane*.5;}
 else{
   const k=(s-pathLane)/r;
   x=r*C(k);z=pathLane*.5+r*S(k);
 }
 if(p>=halfTrip){x=-x;z=-z;}
 x+=2.09+.057*C(3.26*i+z*.722)+.061*S(1.7*i+.43*z);
 z+=17.08;
 if(west)x-=(1.04-.29*smooth((2.74-x)/.9))*Math.exp(-.27*(z-24)**2);
 if(i===9)x+=.166*Math.exp(-.69*(z-17.56)**2);
 return V(sign*x,0,z);
}
function squareRoute(i,t){
 if(i===16||i===19){
    const a=squareStops[i===16?0:1];
    return V(3.93*S(a),0,3.93*C(a));
 }
 const u=t*.173+.122*S(.663*t+i*4.24)+(i-13)*pi*.25;
 let r=4.7+.155*S(i*2.34)+.078*S(3*u+i);
 const west=Math.atan2(S(u+.785),C(u+.785));
 r-=.638*Math.exp(-west*west*12.);
 for(let a of squareStops)r+=.347*Math.exp(-14*(1-C(u-a)));
 return V(r*S(u),0,r*C(u));
}
function skatingRoute(i,t){
 let a=t*.427+(i*tau)/5+.118*S(.7*t+i)+.103*S(.45*t)*S(i);
 // 最外圈减速看岸灯，沿同一条边弧再次起步。
 if(i===4){
   const q=.427*t+1.229;
   const cycle=Math.atan2(S(q),C(q)),u=abs(cycle);
   const mapped=(u-.534*S(u)-.201*S(2*u))*smooth((u-.302)/.461);
   a=.427*t+(i*tau)/5-cycle+Math.sign(cycle)*mapped;
 }
 const r=3.7+.32*i+.31*S(a*3+i);
 let x=-17+r*S(a),z=(2.73+.124*i)*C(a);
 if(i>=3){
   // 东岸新码头和西北泉眼前的入弯。先把外侧长弧收进来，落刃前已经完成换向。
   x-=(i===3?.811:1.117)*smooth((x+15.83)/4.1)*smooth((z+2.66)/2.88);
   z-=(i===3?.255:.394)*Math.exp(-.205*(x+19.5)**2)*smooth((z-1.34)/1.27);
 }
 return V(x,.035,z);
}
// 码头 x[-11.63,-8.82]、z[.84,3.081]。以向外凸的抛物线守住四角的手臂与刀尖余量。
function eastReach(z){return -12.86+.363*max(.84-z,z-3.081,0.)**2;}
function springReach(x){return 2.669+.371*max(abs(x+20.132)-1.22,0.)**2;}
function easeLimit(p,q){return min(p,q)-.061*max(0.,1.-abs(p-q)/.244)**2;}
function routeSample(i,t){return i<5?skatingRoute(i,t):i<13?streetRoute(i,t):squareRoute(i,t);}
function snowHeight(x,z){
 return typeof terrainHeight==='function'?terrainHeight(x,z):0;
}
function angularDifference(a,b){return Math.atan2(S(a-b),C(a-b));}
function easeTurn(a,b,f){return b+angularDifference(a,b)*f;}
// 预测玩家相对路线的最近点，走弯时用最近点处的法向。提前选好左右侧，擦肩后才自然回线。
function castLane(i,t,root,turn,speed,dt,fresh,data){
 const x=cam.position.x,z=cam.position.z;
 const dist=Math.hypot(x-root.x,z-root.z);
 let desire=0.;
 const radius=i<5?.953:i<13?.813:.753;
 if(fresh)data.passSide=null;
 if(mode==='walk'&&dist<3.451){
    let best=dist,bestTime=t,point=root;
    if(i!==16&&i!==19){
      const step=i<5?.23:.393;
      for(let k=-2;k<9;k++){
        const when=t+k*step,q=routeSample(i,when);
        const d=Math.hypot(x-q.x,z-q.z);
        if(d<best){best=d;bestTime=when;point=q;}
      }
    }
    const ahead=routeSample(i,bestTime+.143),back=routeSample(i,bestTime-.143);
    const angle=ahead.distanceToSquared(back)>.00004?Math.atan2(ahead.x-back.x,ahead.z-back.z):turn;
    const across=(x-point.x)*C(angle)-(z-point.z)*S(angle);
    if(best<radius+.48){
       const sideCost=side=>{
         const offset=side*max(0.,radius+side*across);
         const tx=point.x+offset*C(angle),tz=point.z-offset*S(angle);
         let cost=abs(offset);
         if(i<5)cost+=7.92*max(0,tx-eastReach(tz),tz-springReach(tx));
         if(i>=13)cost+=7.41*max(0,3.981-Math.hypot(tx,tz));
         if(i>=5&&typeof obstacles!=='undefined'){
            for(let [ox,oz,hx,hz] of obstacles){
              if(abs(ox-tx)>hx+.35||abs(oz-tz)>hz+.35)continue;
              cost+=4.72*(.33-max(abs(ox-tx)-hx,abs(oz-tz)-hz));
            }
         }
         // 玩家与前方行人同时占道时留出双臂的宽度。提前看擦肩点前后约一秒，
         // 让迎面的一对行人优先选靠自己外侧的空隙。只有近处有玩家时才额外预测。
         if(i>=5&&abs(offset)>.054){
            let edge=1.;
            for(let lag of [-.84,0,.84]){
              const tc=bestTime+lag;
              const p=routeSample(i,tc);
              const strength=smooth((3.369-Math.hypot(x-p.x,z-p.z))/2.14);
              const X=p.x+strength*offset*C(angle),Z=p.z-strength*offset*S(angle);
              for(let k=i<13?5:13;k<(i<13?13:21);k++){
                if(k===i||(k+i)%2&&i<13)continue;
                const other=routeSample(k,tc);
                edge=min(edge,Math.hypot(X-other.x,Z-other.z));
              }
            }
            cost+=5.48*max(0.,.858-edge);
         }
         if(data.passSide&&side!==data.passSide)cost+=.207+.56*smooth((1.12-dist)/.66);
         return cost;
       };
       if(dist>.883||!data.passSide)data.passSide=sideCost(-1)<sideCost(1)?-1:1;
       const side=data.passSide;
       const support=smooth((3.369-dist)/(i<5?2.38:2.14));
       const width=clamp(radius+side*across,0.,1.311);
       desire=side*width*support*(1.-smooth((best-radius)/.45));
    }else if(dist>1.638)data.passSide=null;
 }else data.passSide=null;
 const previous=fresh?0.:data.dodge;
 let lateral=fresh?desire:mix(previous,desire,1.-Math.exp(-dt*(i<5?7.12:4.81)));
 const limit=(i<5?1.781:1.044)*dt;
 if(!fresh)lateral=clamp(lateral,previous-limit,previous+limit);
 if(!fresh&&dt>0)data.changing=mix(data.changing,(lateral-previous)/dt,1.-Math.exp(-dt*5.2));
 else if(fresh)data.changing=0.;
 data.dodge=lateral;
 return lateral;
}
function steerPerson(i,t,g){
 const data=g.userData;
 let root=routeSample(i,t),next=routeSample(i,t+.073),prev=routeSample(i,t-.073);
 const vel=next.clone().sub(prev),v=vel.length()/.146;
 const gap=t-data.lastTime;
 const fresh=!(gap>=0&&gap<.372&&data.previousRoot);
 if(fresh&&v<=.014)vel.copy(routeSample(i,t+2.88)).sub(routeSample(i,t-2.88));
 let turn=i===16||i===19?Math.atan2(-root.x,-root.z):!fresh&&v<=.014?data.heading:Math.atan2(vel.x,vel.z);
 if(!fresh&&v>.014)turn=easeTurn(turn,data.heading,1.-Math.exp(-gap*18));
 const lateral=castLane(i,t,root,turn,v,gap,fresh,data);
 root.x+=lateral*C(turn);root.z-=lateral*S(turn);
 if(i<5){
   root.x=easeLimit(root.x,eastReach(root.z));
   root.z=easeLimit(root.z,springReach(root.x));
 }else{
   const r=Math.hypot(root.x,root.z);
   let clearRadius=3.883;
   if(i>=13&&i!==16&&i!==19){
     // 仰望树顶的人停在树下，其他人绕行时保留一条向外的弧线。
     for(let a of squareStops){
       const chord=1.-(root.x*S(a)+root.z*C(a))/r;
       clearRadius=max(clearRadius,3.909+.804*Math.exp(-22.45*chord));
     }
   }
   if(r<clearRadius+.053)root.multiplyScalar((max(r,clearRadius)+.01325*max(0.,1.-abs(r-clearRadius)/.053)**2)/r);
   root.y=snowHeight(root.x,root.z);
 }
 let dist=0.,speed=v,yaw=0.;
 if(!fresh){
   const old=data.previousRoot;
   dist=Math.hypot(root.x-old.x,root.z-old.z);
   if(gap>0){
     speed=mix(data.speed,dist/gap,1.-Math.exp(-gap*13));
     yaw=mix(data.turnRate,angularDifference(turn,data.heading)/gap,1.-Math.exp(-gap*11));
   }else{speed=data.speed;yaw=data.turnRate;}
 }
 g.position.copy(root);g.rotation.y=turn+clamp(.574*Math.atan2(data.changing,max(v,.42)),-.526,.526);
 data.heading=turn;data.lastTime=t;data.previousRoot=root;data.speed=speed;data.turnRate=yaw;
 const cycleLen=clamp(.583+.495*speed-.169*abs(yaw),.468,1.109);
 const size=g.scale.x;
 if(fresh){
   data.cycle=.29*i+tau*(i<5?.439*t:.863*t);
   data.resetPlant=true;
 }else data.cycle+=tau*dist/(i<5?3.68:cycleLen*size);
 const dodge=abs(lateral)>.019;
 const gait=smooth((speed-.013)/(i<5?.836:.218));
 return {phase:data.cycle,amp:gait,v:speed,yaw,dist,cycleLen,dodge,fresh};
}
const reflectedActor=V(),mirrorLocal=V();
function seesReflection(p,r){
  const near=(point)=>{
    const q=mirrorLocal.copy(point).sub(cam.position).applyQuaternion(inverseEye);
    const h=Math.tan(cam.fov*pi/360),m=r*(1.15+.43*h*max(1.,cam.aspect));
    return q.z<r&&abs(q.x)<max(0,-q.z)*h*cam.aspect+m&&abs(q.y)<max(0,-q.z)*h+m;
  };
  if(typeof currentWindow!=='undefined'&&currentWindow){
    const n=currentWindow.normal,d=n.dot(p)-n.dot(currentWindow.center);
    if(d>-r&&near(reflectedActor.copy(p).addScaledVector(n,-2*d)))return true;
  }
  // 眼睛到镜像的平面投影必须经过镜湖。按整条线段和湖岸外包半径
  // 保守测试，保留岸边可能露出半身的情况，也包含角色脚下的冰面。
  const eye=cam.position,x=eye.x+17,z=eye.z;
  if(eye.y>.077&&x*x+z*z+eye.y*eye.y<30.8*30.8){
     const dx=p.x-eye.x,dz=p.z-eye.z;
     const t=clamp(-(x*dx+z*dz)/max(.00001,dx*dx+dz*dz));
     const u=x+t*dx,v=z+t*dz;
     if(u*u+v*v<(8.26+r)*(8.26+r)){
       const q=reflectedActor.copy(p);q.y=.07-q.y;
       if(near(q))return true;
     }
  }
  return false;
}
function inViewOfCast(g,i){
 const u=g.userData;
 const local=actorLocal.copy(g.position);
 local.y+=i>=22?1.01:.88;
 local.sub(cam.position).applyQuaternion(inverseEye);
 const dist=local.length(),f=-local.z;
 const halfH=Math.tan(cam.fov*pi/360),halfW=halfH*cam.aspect;
 const onScreen=f>-.89&&abs(local.x)<f*halfW+1.3&&abs(local.y)<f*halfH+1.46;
 u.near=onScreen||seesReflection(g.position,2.08);
 u.ppm=innerHeight*ratio*.5*cam.projectionMatrix.elements[5]*g.scale.x/max(.39,dist-.56);
}
// 取靴底跟部两角、内外沿、跖球和鞋尖的最低边界。用左右鞋一致的本地坐标，
// 三元组按靴宽方向、踝下深度和向前距离排列。单位米。
const soleEnvelope=new Float32Array([
 -.00277,.06893,-.07190, -.04227,.07590,-.05737, -.04607,.07770,-.03840,
  .03487,.06773,-.03837, -.04217,.07900,-.02300, -.04213,.07967,-.00010,
  .02920,.07127,.00237, -.03967,.08177,.06297, .03973,.07230,.06553,
 -.05210,.08491,.08540, -.05723,.08597,.10207, .02360,.07570,.09970,
  .05830,.07067,.10550, -.05837,.08650,.10897, -.05500,.08507,.12800,
  .04537,.07183,.12333, -.05017,.08207,.14650, .01633,.07193,.14973,
 -.03833,.07383,.17487, .02337,.06623,.17063, -.03147,.06813,.18573,
 -.02500,.06433,.19117, .00817,.05980,.18943
]);
function raisedSole(g,x,z,facing,heading,side,c,s){
 const r=g.position,size=g.scale.x,dx=C(facing),dz=S(facing);
 const fx=r.x+(dx*x+dz*z)*size,fz=r.z+(dx*z-dz*x)*size;
 const a=C(facing+heading)*size,b=S(facing+heading)*size;
 let rest=-.3;
 for(let j=0;j<soleEnvelope.length;j+=3){
   const u=side*soleEnvelope[j],depth=soleEnvelope[j+1],reach=soleEnvelope[j+2];
   const advance=c*reach-s*depth;
   const h=snowHeight(fx+a*u+b*advance,fz-b*u+a*advance);
   rest=max(rest,(h-r.y)/size+c*depth+s*reach);
 }
 return rest;
}
function jogFoot(i,k,g,l,move,animateBody){
 const {phase,amp,yaw,cycleLen,fresh}=move;
 const side=k*2-1,angle=phase+k*pi;
 const facing=g.rotation.y,size=g.scale.x;
 let v=angle/tau-Math.floor(angle/tau),stance=.553;
 let x=.093*side,z=0,roll=0,heel=0,tilt=0,ice=i<5;
 let heading=.058*side;
 if(ice){
   const recovery=smooth((C(angle)-.064)/.925)*amp;
   // 支撑时先向外压刃。蹬伸结束后回收，鞋尖顺小腿方向向下，避免踝关节反折。
   const push=(.5-.5*S(angle+.42))*amp;
   x=side*(.095+.137*push+.057*recovery);
   z=.11+.026*amp-.417*recovery+.071*S(angle)*amp;
   heel=.092*recovery;roll=.616*recovery;
   tilt=clamp(.062*yaw+.071*C(phase)*amp+side*(.151*push+.237*recovery),-.46,.46);
   heading=side*(.051+.224*push+.067*recovery);
 }else{
   if(fresh){l.plant=null;l.oldV=undefined;l.startX=x;l.startZ=-.255*cycleLen;}
   const stanceGap=cycleLen*(.261-v);
   if(v<stance){
     if(!l.plant||l.oldV>v+.1){
       const step=amp*stanceGap;
       const facingToe=facing+.067*yaw;
       l.plant=V(x,0,step).applyAxisAngle(V(0,1,0),facingToe).multiplyScalar(size).add(g.position);
       l.face=facingToe+heading;
       if(!fresh&&mode!=='intro'&&v<.256&&move.v>.095)
         newTrack(l.plant.x+.05*S(l.face),l.plant.z+.05*C(l.face),l.face+pi,-side,.631*size);
     }
     let delta=l.plant.clone().sub(g.position).applyAxisAngle(V(0,1,0),-facing).multiplyScalar(1/size);
     x=side*clamp(delta.x*side,.017,.277);
     z=clamp(delta.z,-.389,.358);
     heading=clamp(angularDifference(l.face,facing),-.641,.641);
     roll=amp*(-.139*(1.-smooth(v/.09))+.355*smooth((v-.424)/.129));
     l.startX=x;l.startZ=z;l.startHeading=heading;
   }else{
     let s=clamp((v-stance)/(1-stance));
     if(l.plant){
        l.startZ+=clamp(stance-(l.oldV||stance),0,.088)*(-cycleLen);
        l.plant=null;
     }
     x=mix(l.startX??x,x,smooth(s))+.022*side*S(pi*s);
     const start=l.startZ??(-.294*cycleLen),end=.261*cycleLen;
     z=mix(start,end,smooth(s))+(smooth(s)-s)*(1.-stance)*cycleLen-.016*S(pi*s)**2*smooth((s-.34)/.34);
     roll=(.355-.494*smooth(s)+.123*S(2*pi*s))*amp;
     heel=.062*Math.pow(max(0,S(pi*s)),1.446)*amp;
     heading=mix(l.startHeading??heading,heading,smooth(s));
   }
   l.oldV=v;
   if(v>=stance&&amp<1.){
     x=mix(.097*side,x,amp);z*=amp;heading=mix(.049*side,heading,amp);
   }
 }
 const pivot=roll<0?-.047:ice?.134:.15,base=ice?.117:.0865;
 const advance=pivot*(1-C(roll))+base*S(roll);
 z+=advance*C(heading);x+=advance*S(heading);
 if(!ice&&!animateBody)return;
 const c=C(roll),s=S(roll);
 const h=heel+(ice?max(.117*c*C(tilt)+.084*s,.113*c*C(tilt)+.141*s,.099*c*C(tilt)+.176*s,.071*c*C(tilt)+.202*s)+.0012*abs(S(tilt)):
   raisedSole(g,x,z,facing,heading,side,c,s));
 l.goal=V(x,h,z);l.roll=roll;l.tilt=tilt;l.aim=heading;
}
function alignLegs(torso,legs,skate){
 // 支撑期先求两腿共同可达的骨盆高度，防止伸直时的脚底悬空。
 let ceiling=torso.position.y;
 for(let l of legs){
   const hip=l.hip.position.clone().applyQuaternion(torso.quaternion);
   const dx=l.goal.x-hip.x-torso.position.x,dz=l.goal.z-hip.z-torso.position.z;
   const y=l.goal.y-hip.y+sqrt(max(.181,.7286**2-dx*dx-dz*dz));
   // 高度上限用连续斜率接入。硬钳制会让膝关节在落脚前一瞬间绷直。
   const blend=skate?.019:.044;
   const soft=max(0.,1.-abs(y-ceiling)/blend);
   ceiling=min(y,ceiling)-.25*blend*soft*soft;
 }
 torso.position.y=ceiling;
 const inv=torso.quaternion.clone().invert();
 for(let l of legs){
   const req=l.goal.clone().sub(torso.position).applyQuaternion(inv).sub(l.hip.position);
   const plane=Math.hypot(req.x,req.y),d=clamp(req.length(),.28,.73099);
   const knee=Math.acos(clamp((d*d-.371**2-.36**2)/(.742*.36),-1,1));
   const hip=-Math.atan2(req.z,plane)-Math.atan2(.36*S(knee),.371+.36*C(knee));
   l.hip.rotation.set(hip,0,Math.atan2(req.x,-req.y),'ZXY');
   l.knee.rotation.x=knee;
   l.ankle.quaternion.copy(torso.quaternion).multiply(l.hip.quaternion).multiply(l.knee.quaternion).invert();
   l.ankle.rotateY(l.aim);l.ankle.rotateX(l.roll);l.ankle.rotateZ(l.tilt);
 }
}
function trainPose(g,torso,head,arms,legs,i,t){
 const {car,seat}=riderSpots[i-23];
 g.position.copy(V(seat.x,seat.y-.401,seat.z).applyQuaternion(car.quaternion).add(car.position));
 g.rotation.y=car.rotation.y+seat.yaw;
 inViewOfCast(g,i);
 if(!g.userData.near)return;
 const side=seat.z*S(seat.yaw)>0?-1:1;
 const reading=.5+.5*S(.91*t+i*1.714);
 torso.position.set(.008*C(t+i),.528,-.078);
 torso.rotation.set(.017+.065*reading,.027*S(i+.74*t),.015*S(2.42*t+i));
 head.rotation.set(-.061+.294*reading,.649*side*(1.-reading)+.171*S(.65*t+i),.019*C(t*1.5));
 neckJoint(head);
 for(let k=0;k<2;k++){
   let a=arms[k],l=legs[k],s=k*2-1;
   l.goal=V(.103*s,.08026,k?.366:.326);
   l.roll=-.061;l.tilt=0;l.aim=.071*s;
   const gesture=new T.Quaternion().setFromEuler(new T.Euler(-1.445,-s*.44,1.391*s,'ZXY'));
   aimWrist(a,s,V(.126*s,.106,.227+.027*s),gesture);
 }
 alignLegs(torso,legs,false);
 g.updateMatrixWorld(true);
}
