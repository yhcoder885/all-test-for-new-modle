"""物件脚本按语义锚点改写早期展览版，原工程与资源保持不变。"""
from pathlib import Path

def fragment(name):
    return Path(__file__).with_name("materials"+name+".js").read_text(encoding="utf-8")

def apply(s):
    def rep(old, new):
        nonlocal s
        assert s.count(old) == 1, (old[:80], s.count(old))
        s = s.replace(old, new)
    def section(start, end, new):
        a = s.index(start)
        rep(s[a:s.index(end,a)],new)
    # 乘客骨骼由角色模块装配。坐标均为客车本地坐标，y 在座垫顶面。
    section("  for(let [x,s] of [[-1,1],[1,-1],[2,1]]){", "\n}\nfor (let i = 0; i < 4; i++) {",'''  g.userData.riders=(i===1?[[-1,1],[2,1]]:i===2?[[1,-1],[-2,1]]:[[-1,-1]]).map(([x,s])=>({x,y:2.088,z:.657*s,yaw:x>0?-pi/2:pi/2}));''')
    # 棱边按世界尺度截取。消除箱形构件在非等比缩放下的倒角黑线。
    section("function chamferGeometry()", "const roundStock",fragment("Bevel"))
    rep("  sandstone = finishMaterial(3);","  sandstone = finishMaterial(3),\n  brassPlate = finishMaterial(4);")
    rep("function finishMaterial(role) {","function finishMaterial(variant) {\n  const role=variant===4?2:variant;")
    rep('() => "finish_" + role;', '() => "finish_" + variant;')
    rep('      tRough: texset.brickRough,','''      tRough: texset.brickRough,
      gritMap:texset.snow_02_nor_gl, glazeMap:texset.snow_02_diff,''')
    section('      "varying vec3 worldP,localP,faceDir;varying vec3 dims;', '   vec3 R=reflect(-E,N);',fragment("Finish"))
    # 实体墙在窗洞之间连续砌筑，绕开圆角料型，保留钟楼和挡墙压边。
    rep("          x2 - x1 + 0.003,\n          y2 - y1 + 0.004,", "          x2 - x1,\n          y2 - y1,")
    rep("  rooms.push(room);","  room.userData.portals=windows3D.slice(-8*(h>=5.05?2:1)).filter(w=>Math.abs(w.center.y-(level?4.197:1.578))<.1);\n  rooms.push(room);")
    rep("          normal: normals,", "          normal: normals,\n          bounds:new T.Sphere(center,.5*Math.hypot(l,H)+.17),")
    section('function label(g, txt,', '// 将每层室内陈设', fragment("Shop")+fragment("Latch")+fragment("Joinery"))
    rep('    const wall = (x1, x2, y1, y2) => {','    const wall = (x1, x2, y1, y2) => {\n      if(face===2 && yardExit(id) && x1<.541 && x2>-.541 && y1<2.158){\n        if(x1<-.541)wall(x1,-.541,y1,y2);\n        if(x2>.541)wall(.541,x2,y1,y2);\n        if(y2>2.158)wall(-.541,.541,2.158,y2);\n        return;\n      }\n      if(face===0 && x1<.65 && x2>-.65 && y1<2.355){\n        if(x1<-.65)wall(x1,-.65,y1,y2);\n        if(x2>.65)wall(.65,x2,y1,y2);\n        if(y2>2.355)wall(-.65,.65,2.355,y2);\n        return;\n      }')
    section('        let u = x * k;\n        for (let r of [-1, 1]) {','        if (level || face !== 0) {', '        let u=x*k;\n        sashJoinery(side,u,d,y,H,l,bottom,top,face,level,id,name);\n')
    rep("  beam(g, 0x766251, 0, 0.24, 0, w + 0.09, 0.5, d + 0.1, 0, 0, 0, sandstone);","  threshold(g,w,d,name,X);")
    section("  beam(g, wood, 0, 1.22, f + 0.1,", "  // 迎雪山墙", "")
    section("    if(name){\n      beam(g,0x493426", "  }\n  beam(g,0x553422,0,h,-2.858", "")
    section("  // 门闩与黄铜底板", "  for (let k = -1; k <= 1; k += 2) {", "")
    section("  for (let i = 0; i < 28; i++) {\n    const a = (tau * i) / 28;", "  for(let k=0;k<8;k++){\n    let sign=rand()", "  if(name)shopFront(g,w,f,name,X,Z);\n")
    rep('function house(X, Z, a, w, h, paint, name) {',fragment("Roof")+'function house(X, Z, a, w, h, paint, name) {')
    # 西侧两栋之间留出一米净距，落水槽和两侧窗槛不再压在邻居的墙内。
    rep('  [-17, 15, pi],','  [-15.90, 15, pi],')
    # 另一侧退让弧形雪廊的石压顶，西北角的檐沟仍能连续排水。
    rep('  [-23, 11, pi],','  [-23, 9.35, pi],')
    section("  let peak = w * 0.46,","  chimneys.push(","  roofStructure(g,w,h,d,X,name);\n  const peak=w*.46;\n")
    section("  // 迎雪山墙、","  for (let k = -1; k <= 1; k += 2) {","")
    section("    B(\n      g,\n      wood,\n      k * w * 0.21,", "    if (h > 5) {", "")
    section("  for (let j = 0; j < 8; j++)\n    beam(g, wood, w * 0.29,", "  if(name)shopFront(g,w,f,name,X,Z);", "")
    rep("const rivet = new T.SphereGeometry(1, 13, 9);","const rivet = new T.SphereGeometry(1, 11, 7);")
    rep("    stud(g, x, y, z + r * 0.88, r * 0.235, 0xa81d23);","    stud(g, x, y, z + r * 0.88, r * 0.161, 0xa81d23);")
    rep("r * 0.215, 0xbe2438","r * 0.137, 0xbe2438")
    rep("r * 0.24, bronze","r * 0.176, bronze")
    rep("        0.915,\n        f + 0.268,\n        0.169 + 0.031 * rand(),\n        0.32 * S(n * 5) + 0.57,","        .931+.014*S(k*X+n*5),\n        f+.252+.034*C(k*4+n*5),\n        .127+.031*rand(),\n        .41*S(n*5+k*X)+.57,")
    rep("if(n===2){","if(n===2&&k<0){")
    rep("g,x,.931,f+.37,.029","g,x,.931,f+.37,.018")
    import runpy
    runpy.run_path(str(Path(__file__).with_name("materialsRoom.py")))["furnish"](rep,section,fragment)
    section('const carriageGlass=new T.MeshBasicMaterial','  g.userData.riders=',fragment("Coach"))
    rep('function carriage(g,i){',fragment('Engine')+fragment('Axle')+fragment('Backhead')+'function carriage(g,i){')
    section('    const brushed = new T.MeshStandardMaterial({','    const turned = new T.CylinderGeometry(1, 1, 1, 48);','    const brushed=enginePaint;\n')
    section('    axle(2.68, 2.3, 0, 0.666','    glow(g, 2.943,','    engineer(g);\n')
    section('      for (let x of [-0.97, -0.4,','      for (let y of [1.71, 2.36, 3.62])','')
    section('      for (let j = 0; j < 6; j++)\n        B(\n          g,\n          0x791625,','    // 驾驶室的窗口与驾驶台形成真实进深。','    }\n')
    start=s.index('for (let i = 0; i < 4; i++) {',s.index('  g.userData.riders='))
    end=s.index('\n}',s.index('B(cars[0],0x593d28,2.032,1.096',start))
    old=s[start:end]
    rep(old,old.replace('B(', 'machineBox(').replace('O(', 'machineOrb(').replace('Y(', 'machineDisc(').replace('part(', 'machinePart('))
    end=s.index('\n}',s.index('machineBox(cars[0],0x593d28,2.032,1.096'))+2
    rep(s[s.index('const rods=group(cars[0]),'):end],fragment('Rig'))
    section('  const dx=.252*C(wheelAngle),dy=.252*S(wheelAngle);','  rollingArc.value=a;','  valvePose(wheelAngle);\n')
    rep('function carriage(g,i){',fragment('Hook')+'function carriage(g,i){')
    section('    for(let end of [-1,1]){\n      machineBox(g,0x191820,end*2.93','  if (!i) {\n    // 蒸汽机车前烟箱','  }\n  drawGear(g,i);\n')
    rep('      if(!i)machinePart(w,turnedWheel,0x936844,.252,0,s*.852,.062,.342,.062,pi/2);','''      if(!i){
        const q=s>0?0:pi*.5,z0=s*.783,z1=s*1.041-w.position.z;
        machinePart(w,turnedWheel,0x936844,.252*C(q),.252*S(q),(z0+z1)*.5,.062,abs(z1-z0),.062,pi/2);
        machinePart(w,wheelWeight,0x4b342d,0,0,s*.791,1,1,1,0,0,q);
      }''')
    rep('machinePart(w,tyre,0x756a61,','axleFrame(g,x,w.position.z,s);\n      machinePart(w,tyre,0x756a61,')
    rep('machineBox(g, dark, 0, 1.31, 0, 5.8, 0.32, 2.25);','machineBox(g, dark, 0, 1.31, 0, 5.8, .32, 1.083);')
    rep('0x342d30,0,1.27,s*.93,5.49,.177,.146','0x342d30,0,1.311,s*1.049,5.763,.248,.143')
    rep('0x25252a,k,1.19,s*.961,.26,.227,.191','0x25252a,k,1.239,s*.742,.253,.157,.621')
    rep('    machineBox(g,0x572632,-1.98,2.042,0,1.82,.809,2.2);','    firingDeck(g);')
    rep('      machineBox(g,0x191c1b,-1.94,2.96,s*.88,.062,.57,.055);','')
    rep('      machineDisc(g,0x613121,-1.732,.948,1.12*s,.18,.436);','')
    rep('0x76604d,-2.594,h,s*1.124,.505,.059,.228','0x76604d,-2.627,h,s*1.124,.423,.059,.228')
    # 走路半径只到隧道内侧石墙。补足直线碰撞块与弧墙之间的三角缝，保留检修道。
    rep("function safe(x, z) {",'''function safe(x, z) {
  if(x< -23&&x*x+z*z>29.405**2){
    const a=Math.atan2(x,z);
    if(a>=-1.381&&a<=-.989)return false;
  }''')
    rep('  let a=angleAt(t)-.195;','  let a=angleAt(t)-.195, upright=1-smooth((cam.aspect-.855)/.43);')
    rep('a,32.415,2.626','a,32.363+.073*upright,2.626')
    rep('    a - .29 + railYaw,','    a - .155 + .146*upright + railYaw,')
    rep('  cam.fov = 68;', '  cam.fov = 2*Math.atan(max(.67451,.554/max(.396,cam.aspect)))*180/pi;')
    rep('function carriage(g,i){',fragment('Assembly')+fragment('StockCull')+fragment('VehicleLOD')+'function carriage(g,i){')
    rep('    owner.add(m);','    owner.add(m);\n    prepareRunningStock(m,owner,geo);')
    # 与 coreVisibility 一起构建时整个旧版 clipScene 被替换，新的钩子会覆盖这里。
    rep("function clipScene(eye, mirror = false) {","function clipScene(eye, mirror = false) {\n  clipRunningStock(eye,mirror);")
    rep('    machineBox(g,0x8c694a,-1.08,2.996,0,.08,1.332,1.384);','    machineBox(g,0x342422,-1.08,2.996,0,.08,1.332,1.541);')
    rep('    machineOrb(g,0xffc565,-1.934,3.462,0,.173,.12,.173,bright);','    machinePart(g,lampCase,0x785525,-1.934,3.655,0,1,1,1);\n    machinePart(g,lampBowl,0xffe6b3,-1.934,3.655,0,1,1,1,0,0,0,saloonLights);')
    rep('glow(g,-1.934,3.301,0,1.4);','glow(g,-1.934,3.533,0,.631);')
    rep("              d + 0.381,", "              d + (name&&face%2===1?.236:.381),")
    rep('let types = ["wood_table", "red_brick_03", "dark_wooden_planks", "snow_02"]','let types = ["wood_table", "red_brick_03", "snow_02", "snow_02"]')
    section("// 屋前积雪、石砌矮墙、柴垛","// 外环石砌路肩",fragment("Woodshed"))
    rep('    let m = new T.InstancedMesh(geo, mat, items.length);','    if(poolVehicle(owner,geo,mat,items))continue;\n    let m = new T.InstancedMesh(geo, mat, items.length);')
    rep("  buckets.clear();","  fuseRollingParts();\n  buckets.clear();")
    rep("  wheelsets.forEach((w) => (w.rotation.z = wheelAngle));","  turnAssemblies(a,wheelAngle);\n  wheelsets.forEach((w) => (w.rotation.z = wheelAngle));")
    section("const ped = lathe(", "const belt = lathe(",fragment("Lamp"))
    section("  // 检修盖和螺柱随柱脚倾斜。", "  lamps.push([x, z]);", fragment("Socket"))
    section("  for (let i = 0; i < 16; i++) {\n    let a = (i * tau) / 16;\n    part(\n      world,\n      flute,", "  for (let i = 0; i < 4; i++) {", "")
    rep("const lampBolt = new T.CylinderGeometry(1,1,1,6);",fragment("Ribbons"))
    rep("  stud(g, x, y + 0.487 * k, z, 0.051 * k);","""  forged(g,headCrown,0x8b5833,x,y,z,k);
  for(let a=0;a<tau-.01;a+=tau/8){
    part(g,headBolt,0x19171b,x+.088*k*S(a),y+.438*k,z+.088*k*C(a),.008*k,.019*k,.008*k,pi*.5,a,0,castMetal);
  }
  forged(g,latchHook,0x96623b,x-.062*k,y,z-.203*k,k,.1);
  plate(g,bronze,x-.033*k,y,z-.206*k,.069*k,.028*k,.018*k,.119);""")
    rep('  B(g,bronze,x-.034*k,y,z-.197*k,.079*k,.036*k,.026*k,.119,0,0,castMetal);','')
    rep("const lampTime = { value: 0 };","""{
 const p=roofSnow.attributes.position;
 for(let i=0;i<p.count;i++){
  const x=p.getX(i),z=p.getZ(i),y=p.getY(i);
  let a=Math.atan2(x,z),r=.897+.112*S(a*2.31)+.027*C(7*a);
  let off=p.getY(i)<.319?1.-r:0;
  p.setXYZ(i,x*(1.-off),y+.013*(S(23*x+11*z)+C(41*z))+.012*off,z*(1.-off));
 }
 roofSnow.computeVertexNormals();
}
const lampTime = { value: 0 };""")
    rep('  part(g, roofSnow, snow, x, y, z, k, k, k);','  part(g,roofSnow,snow,x,y,z,k,k,k,0,x+z,0,snowSkin);')
    rep("    let x = 4.03 * s;", "    let x = 4.364 * s;")
    section("      beam(world, wood, x, 0.376, pz,", "      let h = 0.99 + rand() * 0.93;",fragment("Planters"))
    section('  beam(world, 0x86321a, x, 2.496, z + 0.109,','// 码头。梁端和木板在岸上有支承',"""  plate(world,0x583728,x,2.496,z+.106,.052,.083,.18);
  part(world,slingRing,0x41241b,x,2.179,z+.137,.293,.31,.298,0,0,0,castMetal);
  redSash(world,x,1.846,z+.224,.791);
}
""")
    # 背街错位的灯柱、阁楼通风与小型花台
    rep("lamp(3.65 * s, z);","lamp((z===28?3.022:3.65)*s,z);")
    rep("    axle(0.62, 2.3, 0, 0.835, 3.84, 0x173935);","    axle(.694,2.3,0,.835,3.692,0x173935);")
    rep("  brassPlate = finishMaterial(4);","  brassPlate = finishMaterial(4),\n  gableBrick = finishMaterial(5);")
    rep("  const role=variant===4?2:variant;","  const role=variant===4?2:variant===5?1:variant;")
    rep("function houseShell(g, w, h, paint, name) {",fragment("Attic")+fragment("Balcony")+"function houseShell(g, w, h, paint, name) {")
    rep("  shape.closePath();","  shape.closePath();\n  atticHole(shape);")
    section("  mesh(\n    g,\n    bevel,", "  for (let k = 0; k < stories; k++) interior","""  part(g,bevel,paint,0,h,-2.787,1,1,1,0,0,0,gableBrick);
  loftFit(g,w,h,g.position.x,name);
""")
    section("function festive(g, x, y, z, r, a) {","// 按 0.92 坡度搭设椽条。",fragment("Garland"))
    section("    if (h > 5) {\n      beam(g, wood, k * w * 0.27,", "  }\n  if(name)shopFront", "    balcony(g,w,h,f,k,X,name);\n")
    rep("        .931+.014*S(k*X+n*5),","        .877+.014*S(k*X+n*5),")
    rep("        f+.252+.034*C(k*4+n*5),","        f+.219+.039*C(k*4+n*5),")
    rep("        .127+.031*rand(),","        .157+.031*rand(),")
    rep("strut(g,wood,V(x,.91,f+.28),V(x,.931,f+.37),.003);","strut(g,wood,V(x,.863,f+.226),V(x,.891,f+.337),.004);")
    rep("g,x,.931,f+.37,.018","g,x,.891,f+.337,.018")
    rep("    for (let n = 0; n < 7; n++) {\n      let x = w * 0.315", "    beam(g,0x56341e,k*w*.315,.861,f+.206,1.633,.023,.026);\n    for (let n = 0; n < 7; n++) {\n      let x = w * 0.315")
    section("for (let z of [13, 19, 25, 28])","for (let [x, z] of [",fragment("Cable"))
    section('const station = group(world, 0, 0, 29.64);','for(let [x,y,z,w,h,d,c] of [[-2,.273',fragment('Catenary')+fragment('Station'))
    rep('const station=group(world,0,0,29.64);','const station=group(world,0,0,29.64);\n'+fragment('Deck'))
    section('for(let [x,y,z,w,h,d,c] of [[-2,.273','for(let s of [-1,1])block(s*4.36,29.64,1.28,.214);',fragment('Cases'))
    rep('for(let s of [-1,1])block(s*4.36,29.64,1.28,.214);',fragment('Waiting'))
    rep('const timetable=canvas(384,512,c=>{','const timetable=canvas(768,1024,c=>{\n  c.scale(2,2);')
    rep('basic(0xffffff,timetable)','basic(0xcec7a9,timetable)')
    rep('  let x = s * 8.02;\n  catenary(world, V(x - 2.54, 3.31, 28.78), V(x + 2.54, 3.31, 28.78), 0.59, 41);','  let row=townHouses[s===1?5:2],x=row.g.position.x,edge=row.g.position.z+row.w*.5+.208;\n  holidayChain(world,V(x-2.54,3.31,edge),V(x+2.54,3.31,edge),.579,41);')
    rep('part(world,ballastChip,j?0x494048:0x5c555a,r*sa+k*ca,.128,r*ca-k*sa,.029+.04*rand(),.025,.042','let phi=a+Math.atan2(k,r),off=Math.hypot(r,k)-33;\n      part(world,ballastChip,j?0x494048:0x5c555a,r*sa+k*ca,railwayHeight(phi,off)-.005,r*ca-k*sa,.029+.023*rand(),.022,.033')
    rep("  gableBrick = finishMaterial(5);","  gableBrick = finishMaterial(5),\n  roughStone = finishMaterial(6);")
    rep("variant===5?1:variant;", "variant===5||variant===7?1:variant===6?3:variant;")
    rep("// 钟楼和金色表盘",fragment("Stone")+"// 钟楼和金色表盘")
    section("// 隧道门廊沿轨道切向排列", "// 铁路沿线的信号灯", fragment("Tunnel"))
    section('const lineSeed = seed;', 'seed = lineSeed;',fragment('Line'))
    section('      beam(world,0x817378,35.2*S(a)', '    }\n    for(let j=0;j<=n;j++){',fragment('Retain'))
    section('    const mat=new T.MeshLambertMaterial({color:0x869dc2,side:T.DoubleSide});','  }\n}\n// 球外独立照明','    part(world,geo,snow,0,0,0,1,1,1,0,0,0,snowSkin);\n')
    section('for (let x of [-3.25, 3.25]) {','  for (let i = 0; i < 6; i++) {\n    let x = side * (3.6',fragment('Gate'))
    section('const dial = basic(', 'const clockHands = [];',fragment("Dial"))
    section('    glow(church,s*1.856,13.922,', '  }\n}\npart(towerYoke,towerBell,', '')
    section('beam(church, 0xb98973, 0, 6,', 'for (let i = 0; i < 4; i++) {\n  let a = (i * pi) / 2,\n    g = group(world,8,0,-9);',fragment("Tower"))
    section('  mesh(g, new T.CircleGeometry(1.689, 64), dial,', '// 缓坡檐口转入陡坡', '  towerWall(g,i);\n}\n\n')
    section('  B(church,0xb68b5a,0,22.017', 'glow(church, 0, 21.8, 0, 4);',fragment("Vane"))
    rep('glow(church, 0, 21.8, 0, 4);','')
    rep('    h.rotation.z = mn.rotation.z / 12;', '    h.rotation.z = mn.rotation.z / 12;\n    faceTurns.value.set(h.rotation.z,mn.rotation.z);')
    rep('  let chime = t - 28.4;\n  bronzeBell.rotation.z =','  let chime = t - 28.4;\n  if(mode===\"film\")bronzeBell.rotation.z =')
    rep('  towerYoke.rotation.z=bronzeBell.rotation.z*.71;', '  vaneArm.rotation.y=.417+.227*S(t*.383)+.046*S(t*1.793);')
    section('// 钟楼拱门和悬挂的黄铜钟', '// 一张有投递日期的信，放在树下',fragment("Bells")+fragment("LooseSnow")+fragment("Strike"))
    rep('O(towerClapper,0x8a5e38,0,-1.031,0,.159,.186,.159);', """const clapperBob=new T.SphereGeometry(1,28,18);
for(let i=0;i<clapperBob.attributes.uv.count;i++)clapperBob.attributes.uv.setX(i,2.+clapperBob.attributes.uv.getX(i));
part(towerClapper,clapperBob,0x8a5e38,0,-1.031,0,.167,.167,.167,0,0,0,chimeBronze);""")
    section('  if(chimePending&&ding>.186){','  if (mode !== "film")\n    bronzeBell.rotation.z =',"""  if(chimePending&&ding>=0){
    if(ding<1.25){
      let speed=.965+rand()*.065;
      restPorch=bronzeBell.rotation.z;restBelfry=towerYoke.rotation.z;
      restBall=pendulum.rotation.z;restTower=towerClapper.rotation.z;
      manualStrike=ding+chimeAttack()/speed;
      sound("fx2",.63,0,false,speed);
    }
    chimePending=false;
  }
""")
    rep('  towerClapper.rotation.z=-.56*bronzeBell.rotation.z;\n  pendulum.rotation.z=-.69*bronzeBell.rotation.z;', '  swingClappers(ding);')
    rep('  if (!bell && t > 28.585 && mode == "film") {\n    sound("fx2", 0.56);',"""  if (!bell && mode==="film" && t>=midnightChime-chimeAttack()) {
    // 先播音轨中的自然低声底，按当前帧的迟到量补偿前导，保留整段余响。
    sound("fx2",.56,clamp(t-midnightChime+chimeAttack(),0,chimeAttack()));""")
    # 双侧鱼尾板、轨底弹片与道床的接触带。每根轨按相同枕距断开，刻意保留胀缩缝。
    rep('  sh.uniforms.grainRail = texset.dark_wooden_planks_diff;', '  sh.uniforms.rollingArc = rollingArc;\n  sh.uniforms.grainRail = texset.dark_wooden_planks_diff;')
    rep('varying vec3 lineP; uniform sampler2D grainRail,rustRail;', 'varying vec3 lineP; uniform float rollingArc;uniform sampler2D grainRail,rustRail;')
    section('  vec3 P=lineP, V=normalize(cameraPosition-P),','  #include <opaque_fragment>',fragment('Rail'))
    section('{\n  const side=[[62.5,0],','// 道床的纹理沿轨道展开',fragment('WayCull')+fragment('Way'))
    section('const plateBolt=new T.CylinderGeometry(1,1,1,6);','const ballastChip=', '')
    section('   float r=length(P.xz);\n   float z=abs(r-33.);','   vec3 R=reflect(-E,N);',fragment('Ties'))
    section('    B(world,0x4e382d,r*sa,.195','    for(let j=0;j<3;j++){',fragment('Clips'))
    rep('  sh.uniforms.snowCover=texset.snow_02_diff;', '  sh.uniforms.snowCover=texset.snow_02_diff;\n  sh.uniforms.railIce=texset.snow_02_nor_gl;')
    rep('uniform sampler2D snowCover;uniform float rollingArc;', 'uniform sampler2D snowCover,railIce;uniform float rollingArc;')
    section('    float r=length(rp.xz)-33.,d=abs(r),','    #include <opaque_fragment>',fragment('Ballast'))
    section('{\n  let p=[],uv=[],ids=[],rs=[-1.83','// 长向顺纹的枕木',fragment('Shoulder'))
    rep('const ballastChip=new T.DodecahedronGeometry();','const ballastChip=new T.IcosahedronGeometry(.851,0);')
    rep('  beam(world, [0x694632,0x593d31,0x77503c]', '  looseChips(i,a,sa,ca);\n  beam(world, [0x694632,0x593d31,0x77503c]')
    rep("  roughStone = finishMaterial(6);","  roughStone = finishMaterial(6),\n  castLamp = finishMaterial(8);")
    rep("variant===6?3:variant;", "variant===6?3:variant===8?2:(variant===9||variant===10)?0:variant;")
    for form,tint in [("ped","steel"),("cuffs","bronze"),("belt","bronze")]:
        rep(f"  forged(world, {form}, {tint}, x, 0, z);",f"  part(world,{form},{tint},x,0,z,1,1,1,0,0,0,castLamp);")
    section("const bankCache = [];", "function capSnow(",fragment("Drifts"))
    section("  for(let k=0;k<8;k++){\n    let sign=rand()<.5?-1:1,pos=", "  shade(X + S(a) * 3,", """  for(let k=0;k<24;k++)rand();
  snowByWall(g,w,f,X,name);
""")
    rep('const steamMat = new T.ShaderMaterial({',fragment('Steam')+'const steamMat = new T.ShaderMaterial({')
    section('  for (let p of chimneys)\n    for (let k = 0; k < 6;', '  // 只在可见的近景人物口鼻前生成呼气', '  boilerMist.advance(t);\n')
    rep('const dialGlass=clockChannels(dialCanvas(1536,1536,(c)=>{',fragment('Foundry')+fragment('ClockPalette')+'const dialGlass=clockChannels(dialCanvas(1536,1536,(c)=>{')
    rep('part(towerYoke,towerBell,0xc68839,0,0,0,1,1,1,0,0,0,castMetal);','part(towerYoke,towerBell,0xb57e38,0,0,0,1,1,1,0,0,0,chimeBronze);')
    rep('[.741,-1.223],[.692,-1.102],[.576,-.884],[.481,-.361]', '[.741,-1.223],[.752,-1.217],[.748,-1.194],[.72,-1.187],[.693,-1.118],[.719,-1.116],[.708,-1.087],[.68,-1.079],[.576,-.884],[.501,-.472],[.516,-.46],[.514,-.444],[.492,-.436],[.481,-.361]')
    section('    sh.uniforms.oxide=texset.dark_wooden_planks_diff;', '  };\n  const p=[],ix=[],cl=[];', fragment("Copper"))
    rep('  beam(church,0x3c291e,0,14.793,0,5.952,.283,5.952);',fragment("SteepSnow")+'  beam(church,0x3c291e,0,14.793,0,5.952,.283,5.952);')
    rep('    prepareRunningStock(m,owner,geo);','    if(geo.userData.streetDrift)m.userData.streetDrift=true;\n    prepareRunningStock(m,owner,geo);')
    import base64
    # 静态图集只插一次，避免后续补丁反复扫描大块二进制数据。
    rep("/* @SHOP_CHARTS@ */",Path(__file__).with_name("materialsCharts.json").read_text(encoding="utf-8"))
    parlor=base64.b64encode(Path(__file__).with_name("materialsRelief.png").read_bytes()).decode("ascii")
    rep("/* @SHOP_MAP@ */",globals().get("pack_asset",str)(parlor))
    return s
