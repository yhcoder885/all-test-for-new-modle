"""人像、动作与雪橇，插入无依赖的本地资源。"""
from pathlib import Path
root=Path(__file__).parent
def apply(s):
 def on(a,b):
  nonlocal s
  assert a in s, 'actors缺少锚点 '+a[:54]
  s=s.replace(a,b,1)
 def span(a,b,x):
  nonlocal s
  lo=s.index(a); hi=s.index(b,lo+1);s=s[:lo]+x+s[hi:]
 def src(name):return (root/('actors_'+name+'.js')).read_text()+'\n'
 on('let people = [],',src('heads')+src('dermis')+src('face')+'let people = [],')
 span('  // 下颌连接围巾，颈部留出转动量，眼睛按面部凹槽配准。','  people.push({ g, torso, head, arms, legs, i });','''  portraitRig(g,head,i,scarf,coat);
  g.userData.carry=carry;
''')
 span('    // 眼睑时相彼此错开','    if(i===22){','')
 on('  for(let parts of wardrobe.values()){','  performPortraits(t);\n  for(let parts of wardrobe.values()){')
 on('seed=postCrowdSeed;', 'seed=postCrowdSeed;initFaces();')
 # 以局部坐标重建一套静止姿态，前臂到手腕也保留骨骼控制。
 on('let people = [],',src('coats')+src('tailor')+'let people = [],')
 on('seed=postCrowdSeed;initFaces();','seed=postCrowdSeed;initFaces();initGarments();')
 span('const overcoat = cutCloth(','// 顺时针环截面','')
 span('const portrait=atelier([','function fabricID(','')
 span('fabricID(portrait,3);','const woolWrap=fabricID(','')
 span('const cuff=fabricID(','const seatCafe=townHouses.find','')
 on('let coatPart = long ? overcoat : parka;', 'let coatPart;')
 span('  for(let side of [-1,1]){\n    for(let j=0;j<7;j++)detail(torso,', '  if (i<21&&(i%4===2||i%4===3)) {','')
 span('  tailor(torso,coatPart,coat,','  for (let side of [-1, 1]) {\n    let hip = group(torso,', '''  if(i!==22){
    tailor(torso,woolWrap,scarf,0,.111,0,.743,.81,.744,.021,.16,.034);
    if(i%3!==1)tailor(torso,stole,scarf,0,.063,-.009,.814,.918,.736,.025,-.052,-.032);
  }
''')
 on('shoulder = group(torso, 0.235 * side, 0.415, 0),','shoulder=group(torso,.194*side,.443,0),')
 span('    arms.push({ shoulder, elbow });','  portraitRig(g,head,i,scarf,coat);','''    const wrist=group(elbow,0,-.245,0);
    arms.push({shoulder,elbow,wrist});
    if(i===21)holdRein(wrist,side);
    bootFinish(ankle);if(i<5)attachBlade(ankle);
    flannelCuff(elbow,coat);
  }
  tailorPerson(g,torso,arms,legs,i,coat);
''')
 on('  performPortraits(t);','  performPortraits(t);drawGarments(t);')
 on('   if(kind>.5&&kind<1.5){\n     vMapUv+=expression.zw;','   if(kind>.5&&kind<1.5){\n     transformed.z-=.0015*expression.x;vMapUv+=expression.zw;')
 span('  if (i<21&&(i%4===2||i%4===3)) {','  for (let side of [-1, 1]) {\n    let hip = group(torso,','''  if([5,7,11,13,18].includes(i))shoulderBag(torso,i);
  neckwear(torso,coat,scarf,i);
''')
 span('function palmIK(torso,arm,side,target){','const actorLocal = V(),',src('hands'))
 on('let postCrowdSeed;', 'let postCrowdSeed;\nlet rollNeck,bootBladeTemplate,flannelTemplate;')
 on('let bootBladeTemplate,flannelTemplate;','')
 on('let rollNeck;\nfunction neckwear(', 'function neckwear(')
 on('const wait=V(.332,.882,.109)','const wait=V(.332,.87670,.109)')
 span('    const porcelain=new T.LatheGeometry(', '\n  }', '    g.userData.coffee=cafeCrema(cup);')
 # 口鼻的呼气记录在世界空间。杯雾从水平的液面上升。
 on('function puff(p, s) {','function puff(p, s, rise=.9) {')
 on('    temp.scale.set(s, s * 0.9, s);','    temp.scale.set(s, s * rise, s);')
 on('haze=smoothstep(.1,3.,-v.z);','haze=smoothstep(.095,.367,-v.z)*(.583+.417*smoothstep(.46,2.69,-v.z));')
 on('const steamMat = new T.ShaderMaterial({',src('air')+'const steamMat = new T.ShaderMaterial({')
 span('      const lips=V(.009,.498,.211)', '      for(let k=0;k<2;k++){\n        let l=legs[k];let lean=',r'''      // 举杯前先垂眸，随杯沿转过头，入口时抬头。左右眼另做小幅会聚。
      const glance=g.userData.glance=smooth((phase-.04)/.51)*(1.-smooth((phase-3.76)/1.48));
      head.rotation.x+=glance*(.186-.142*drink);
      head.rotation.y+=glance*(.407-.419*drink);
      neckJoint(head);
      cup.rotation.set(-.32*sip,.093-.793*drink,0);
      // 杯身转动时把杯中液面留在水平面。截取的椭圆长轴随倾角伸展。
      const coffee=g.userData.coffee;
      coffee.position.y=.09536;
      coffee.quaternion.copy(cup.quaternion).invert();
      coffee.scale.z=1./C(cup.rotation.x);
      const lips=V(0,-.067,.101).multiply(head.scale).applyQuaternion(head.quaternion).add(head.position)
         .applyQuaternion(torso.quaternion).add(torso.position);
      const edge=V(0,.119,-.0635).applyAxisAngle(V(0,1,0),-cup.rotation.y).applyQuaternion(cup.quaternion);
      const hot=lips.sub(edge);
      hot.z+=.017*(1-sip);hot.y-=.012*(1-sip);
      cup.position.copy(wait).lerp(hot,drink);
      cup.position.z+=.051*S(drink*pi);cup.position.y+=.036*S(drink*pi);
      const hand=V(.127,.066,-.103).applyQuaternion(cup.quaternion).add(cup.position);
      const rightGrip=cup.quaternion.clone().multiply(new T.Quaternion().setFromEuler(new T.Euler(-1.5054,-.0482,-.036,'ZXY')));
      placeHands(torso,arms[1],1,hand,rightGrip,V(.754,-1.156,-.944));
      const leftGrip=new T.Quaternion().setFromEuler(new T.Euler(-1.6,-.032,-1.563,'ZXY'));
      placeHands(torso,arms[0],-1,V(-.044,.9214,.365),leftGrip,V(-1,-.61,-.21));
''')
 on('        legs[k].hip.rotation.x=-1.55;legs[k].knee.rotation.x=1.21;legs[k].ankle.rotation.x=.33;', '''        // 让双脚由脚踏板约束，腰背和手臂可以独立前倾。
        legs[k].goal=V((2*k-1)*.117,-.124374,.4222);
        legs[k].aim=(2*k-1)*.048;legs[k].roll=-.061;legs[k].tilt=0;''')
 span('        let l=legs[k];let lean=.21', '      g.userData.near=g.position.distanceToSquared(cam.position)', '''        const leg=legs[k];
        leg.goal=V(k?.201:-.091,.13575,k?.412:.427);
        leg.roll=-.061;leg.tilt=0;leg.aim=k?.223:.053;
      }
      alignLegs(torso,legs,false);
''')
 on('      g.userData.near=sleigh.userData.near;', '      alignLegs(torso,legs,false);\n      neckJoint(head);\n      g.userData.near=sleigh.userData.near;')
 on('        palmIK(torso,arms[k],side,grip);', '''        const orientation=driveAngle(side);
        grip.sub(gripBail(side).applyQuaternion(torso.quaternion.clone().invert()));
        aimWrist(arms[k],side,grip,torso.quaternion.clone().invert().multiply(orientation));''')
 on('    // 当前视锥外不提交骨骼批次', '''    neckJoint(head);
    // 当前视锥外不提交骨骼批次''')
 on('        const grip=V(.229*side,-.036-.038*(k?0:adjust),.032).applyQuaternion(box.quaternion).add(box.position);\n        palmIK(torso,a,side,grip);', '''        const release=smooth(u/.508)*(1.-smooth((u-.532)/.657));
        const grip=(side>0?V(.2431+.013*release,-.0451-.012*release,-.038+.019*adjust):V(-.2262,-.1335,-.023+.006*adjust)).applyQuaternion(box.quaternion).add(box.position);
        const rotation=new T.Quaternion().setFromEuler(side>0?new T.Euler(-1.02,.1745,-.4009,'ZYX'):new T.Euler(-.9157,-.0197,1.4137,'ZYX'));
        aimWrist(a,side,grip,box.quaternion.clone().multiply(rotation));''')
 on('.142+.052*adjust+.006*S(1.87*t+i),.33);','.164+.045*adjust+.006*S(1.87*t+i),.329);')
 on('for (let i = 0; i < 23; i++) {','''const riderSpots=cars.flatMap(car=>(car.userData.riders||[]).map(seat=>({car,seat})));
for(let i=0;i<23+riderSpots.length;i++){''')
 on('  const driver=i===21;', '  if(i===20){coat=0x285350;scarf=0xc38f75;}\n  if(i>=23)g.scale.setScalar(.96);\n  const driver=i===21;')
 on('const actorLocal = V(),',src('motion')+'const actorLocal = V(),')
 on('    const bag=g.userData.carry,driver=i===21;', '''    const bag=g.userData.carry,driver=i===21;
    if(i>=23){trainPose(g,torso,head,arms,legs,i,t);continue;}''')
 span('      for(let k=0;k<2;k++){\n        let a=(t*.741+k*.5)%1;', '  if(sleigh.userData.near){\n    for(let [n,{head}] of team.entries())',
      '      risingCoffee(g,t,puff);\n      continue;\n    }\n    if(i<22)winterBreath(g,head,i,t,puff);\n  }\n')
 span('    // 支撑脚按路程后移，摆动脚屈膝前送，保持脚底高度和肩胯反向转动','      if(bag){\n        const box=g.userData.bundle;',src('walk'))
 span('    // 当前视锥外不提交骨骼批次', '  performPortraits(t);','    g.updateMatrixWorld(true);\n  }\n')
 on('    if(i===22){\n      // 每八秒一次慢饮','''    if(i===22){
      inViewOfCast(g,i);
      if(!g.userData.near)continue;
      // 每八秒一次慢饮''')
 span('      g.userData.near=g.position.distanceToSquared(cam.position)<33*33;', '      if(g.userData.near)g.updateMatrixWorld(true);','')
 span('personMat.onBeforeCompile = (sh) => {', 'function tailor(bone, geo, col,',src('wool'))
 on('  performPortraits(t);', '  scarfTime.value=t;performPortraits(t);')
 span('const woolWrap=fabricID(', 'const seatCafe=townHouses.find',src('inlay'))
 on('return winterCap=fabricID(cap,5);','return winterCap=fabricID(cap,6);')
 on('let postCrowdSeed;',src('goods')+src('notions')+'let postCrowdSeed;')
 span('    for (let s of [-1,1]) detail(wrap,', '\n  }', '    giftBow(wrap);')
 on('      if(bag){\n        const box=g.userData.bundle;', '      streetErrand(i,t,a,side,torso,head,now,wait);\n      if(bag){\n        const box=g.userData.bundle;')
 on('      if(child.radius*data.ppm<.39)continue;', '      if(child.radius*data.ppm<(hi.geometry.userData.minProjected||.39))continue;')
 span('// 纵轴截面以背部及腹部的解剖轮廓控制','for(let s of [-1,1])for(let i=0;i<team.length;i++){', src('hinds')+src('cervid'))
 span('   head.rotation.set(.032*S(a*.5)', ' for(let {i,s,links} of reins){',src('flight'))
 on(' sleigh.updateMatrixWorld(true);',' sleigh.updateMatrixWorld(true);drawHerd();')
 on('V(.405+.28*age-1.67*age*age,-.088-.217*age', 'V(.392+.28*age-1.67*age*age,-.157-.217*age')
 on('      }else if(k===1 && i%3===0 && !skate) {', '      }else if(k===1 && i%3===0 && !skate && salute>.01) {')
 on('a.elbow.rotation.z = salute', 'a.elbow.rotation.z += salute')
 on('    tailor(wrap,box,i===9?', '    if(!sharedParcel(wrap,.408,.224,.235,i===9?0x8e4e27:0x6b1f1a,0xdcb465)){\n    tailor(wrap,box,i===9?')
 on('    giftBow(wrap);','    giftBow(wrap);}')
 on('      const hand=V(.127,.066,-.103)', '      const hand=V(.1223,.0669,-.093)')
 on('for (let [geo, parts] of wardrobe) {','''const twoSidesCloth=personMat.clone();twoSidesCloth.side=T.DoubleSide;
twoSidesCloth.onBeforeCompile=personMat.onBeforeCompile;
for (let [geo, parts] of wardrobe) {''')
 on('new T.InstancedMesh(geo, personMat, parts.length)', 'new T.InstancedMesh(geo, geo.userData.bothSides?twoSidesCloth:personMat, parts.length)')
 span('function lacquered(s){', 'const winterTeam=',src('cutter'))
 on('function reducedPattern(geo){', src('indices')+src('cheap')+'function reducedPattern(geo){')
 on('const reduced=reducedPattern(geo);','const reduced=costumeLOD(geo)||reducedPattern(geo);')
 on('new T.InstancedMesh(reduced,personMat,parts.length)','new T.InstancedMesh(reduced,geo.userData.bothSides?twoSidesCloth:personMat,parts.length)')
 on('    variant.batch=low;scene.add(low);','''    variant.batch=low;scene.add(low);
    if(reduced.userData.tiny){
      const mini=new T.InstancedMesh(reduced.userData.tiny,low.material,parts.length);
      mini.frustumCulled=false;mini.instanceMatrix.setUsage(T.DynamicDrawUsage);
      mini.setColorAt(0,new T.Color(1,1,1));
      parts.distant=mini;scene.add(mini);
    }''')
 on('    hi.count=0;if(lo)lo.count=0;', '''    const small=parts.distant;
    hi.count=0;if(lo)lo.count=0;if(small)small.count=0;''')
 on('const batch=lo && data.ppm<72?lo:hi;', '''const meta=hi.geometry.userData;
      const batch=small&&data.ppm<meta.tinyRange?small:lo&&data.ppm<(meta.sparseRange||94)?lo:hi;''')
 on('for(let batch of [hi,lo])if(batch){','for(let batch of [hi,lo,small])if(batch){')
 on('        while(parent.parent!==world)parent=parent.parent;', '        while(parent.parent!==world&&!parent.userData.rigPart)parent=parent.parent;')
 on(' if(sleigh.userData.near){\n    for(let [n,{head}] of team.entries())', ' if(team.some(o=>o.animal.userData.near)){\n    for(let [n,{head}] of team.entries())')
 on('   tailor(joint,cyl,i?0xaa7033:0xbe8d50,0,0,0,.017,1,.017);','')
 on(' let gap=((offset-now+4000+span*.61)%40)-span*.61;', ''' // 使用非负相位。运行超过一小时后，负数余数会让对齐片段的时钟倒转。
 const phase=offset-now+span*.61;
 const gap=phase-40*Math.floor(phase/40)-span*.61;''')
 on('function handle(side,t){',src('lines')+'function handle(side,t){')
 span(' for(let {i,s,links} of reins){', ' sleigh.updateMatrixWorld(true);drawHerd();',' poseLines(t);\n')
 on('let joint=group(sleigh);links.push(joint);','let joint=group(sleigh);joint.userData.rigPart=true;links.push(joint);')
 on(' sleigh.updateMatrixWorld(true);drawHerd();', ' sleigh.updateMatrixWorld(true);drawHerd();\n for(let {links} of reins)for(let joint of links)judgeRig(joint,1.113);\n towLines.project();')
 on('  tailorPerson(g,torso,arms,legs,i,coat);', '''  tailorPerson(g,torso,arms,legs,i,coat);
  if([19,23].includes(i))spectacles(head);
  tailor(torso,coatHardware(g.userData.style),0xffffff,0,0,0,1,1,1);''')
 on('   tailor(head,beanie(),col,0,0,0,1,1,1);','''   tailor(head,beanie(),col,0,0,0,1,1,1);
   if([0,2,9,13,16,18].includes(i))badge(head,i);''')
 span('  vertexShader: `\n uniform float epoch,pixels;', '});\nconst cinders = new T.Points', (root/'actors_tail.glsl').read_text())
 return s
