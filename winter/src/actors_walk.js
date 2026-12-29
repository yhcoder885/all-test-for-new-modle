    const skate=i<5,move=steerPerson(i,t,g);
    const {phase,amp,yaw,v}=move;
    inViewOfCast(g,i);
    // 屏幕外的邻近居民仍需更新影子。更远处只推进步相及落脚印。
    const animateBody=g.userData.near||g.position.distanceToSquared(cam.position)<=6.8*6.8;
    for(let k=0;k<2;k++)jogFoot(i,k,g,legs[k],move,animateBody);
    if(!animateBody)continue;
    const dx=cam.position.x-g.position.x,dz=cam.position.z-g.position.z;
    const greeting=mode==='walk'&&!skate&&[6,8,11,15,18,20].includes(i)?smooth((4.82-Math.hypot(dx,dz))/1.92)*smooth((C(Math.atan2(dx,dz)-g.rotation.y)+.17)/.28):0;
    const now=t+i*5.81, salNow=(now+3.17)%6.14;
    const salute=greeting*(i===18?smooth((((now+.3)%12.71)-2.79)/.86):1.)*smooth(salNow/.72)*(1.-smooth((salNow-1.88)/.86));
    const still=skate?1.-amp:0.;
    const tilt=skate?-.148*yaw-.075*C(phase+.15)*amp:.023*amp*S(phase-.168)-.015*yaw;
    const groundY=skate?.802-.044*amp*C(phase-1.34)**2:.833-.052*amp*C(phase+.039)**2;
    const wait=smooth(.997-amp);
    const breath=.0024*S(1.91*t+i);
    torso.position.set((skate?.073*C(phase):-.026*S(phase-.04))*amp+.014*wait*C(.91*now),groundY+breath,0);
    torso.rotation.set(skate?.119+.135*amp+.048*S(phase):.022+.016*amp+.005*S(now*2.46),
      (skate?.136*C(phase):-.105*C(phase-.043))*amp+.024*S(1.12*now),tilt+.009*C(now*.73));
    const tree=i===16||i===19;
    const present=bag?smooth((S(.91*t+i)+.11)/.95):0;
    const upward=tree?-.432-.118*S(.823*now):skate?-.151+.414*still:-.026+.102*present;
    let glance=.158*S(.71*t+i*3.)+.045*C(now*1.27);
    if(skate)glance+=clamp(.231*yaw,-.317,.317);
    else if(i<13){
      const atCafe=smooth((2.6-abs(g.position.z-12.47))/1.94)*S(pi*.5-g.rotation.y);
      glance+=(i%2===1?.544:-.344)*atCafe;
      glance+=wait*(i===9?.89:i%2===1?.568:-.47)*C(g.rotation.y);
    }else if(!tree)glance+=.36;
    const friend=([7,8,5,6,11,null,9])[i-5];
    if(friend!=null){
      // 擦肩后有短暂的回望。用刚才两条路线的相对位置触发，回应慢半拍。
      const lag=i<friend?.127:.391;
      const between=streetRoute(friend,t-lag).sub(streetRoute(i,t-lag));
      const look=smooth((2.66-between.length())/1.2);
      const direction=(i%2===1?-1:1);
      glance=mix(glance,direction*(.882+.139*look),look);
      torso.rotation.y+=direction*.183*look;
    }
    head.rotation.set(upward+.025*C(now*.77)+salute*.073,
      mix(glance,.762*S(Math.atan2(dx,dz)-g.rotation.y),greeting),-tilt*.54+.026*C(now*.94));
    if(i===10||i===19){
      // 冬装的重量压在肩背。抬眼时颈部仅作小幅补偿。
      torso.rotation.x+=.064+.019*S(now*.84);
      torso.rotation.z-=.013*C(now*.61);
      head.rotation.x+=.013+.029*S(now*.779);
      head.rotation.z+=.036*C(now*.711);
    }
    alignLegs(torso,legs,skate);
    for(let k=0;k<2;k++){
      const side=k*2-1,angle=phase+k*pi,a=arms[k];
      const swing=C(angle+.076)*amp;
      const bladePush=smooth((.85*S(.52*t+5.61*i)+.5)/1.);
      // 摆臂与对侧跨步同时前送，停止时回到有松弛量的肘弯。
      a.shoulder.rotation.set(skate?.177-.364*swing:.126+.242*swing+.028*wait*S(t*.92+i),
        side*(skate?-.055:-.018), side*(skate?.169+.185*amp+.345*bladePush*amp+.196*amp*S(angle-.28):.121+.022*S(angle)));
      a.elbow.rotation.set((skate?-.406:-.311)+.093*swing,-side*.048,-side*.098);
      a.wrist.rotation.set(.055*S(1.25*now),.087*side,-side*.021);
