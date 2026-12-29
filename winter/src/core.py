"""相机、可见性、环境与光照。补丁仅对已知对应片段生效，锚点失效时在构建时报告。"""
from pathlib import Path
import re,base64
here=Path(__file__).parent
def source(n):return (here/('core'+n+'.js')).read_text()
def attr(n):return (here/('core'+n+'.glsl')).read_text()
def asset(n):
 text=base64.b64encode((here.parent/'assets'/n).read_bytes()).decode()
 return globals().get('pack_asset',str)(text)
def apply(s):
 def sub(a,b,expected=1):
    nonlocal s
    assert s.count(a)==expected,(a[:74],s.count(a),expected)
    s=s.replace(a,b)
 def replace(a,b,c):
    nonlocal s
    i=s.index(a); j=s.index(b,i+len(a));s=s[:i]+c+s[j:]
 def inject(key,data):sub(key,data+"\n"+key)
 # 限制镜像相机实际提交的视锥，几何、雾和采样矩阵采用相同投影。
 inject('function selectWindows() {',source('Mirror'))
 sub('  for (let m of windowSurfaces) m.visible = false;', '''  if(!cropReflection(rc,reflectionRT,reflectionVP,panesForMirror(w),.022)){reflectLevel.value=0;return;}
  for (let m of windowSurfaces) m.visible = false;''')
 sub('  lake.visible = false;', '''  if(!cropReflection(reflected,lakeRT,mirrorMat,pondOutline,.042)){iceStrength.value=0;return;}
  lake.visible = false;''')
 # 重建分区，旧版 foliage 针叶可继续使用原访问接口
 replace('function prepareSlices(', '  for (let m of rooms) m.visible=',source('Solids')+'\n'+source('Visibility'))
 replace('  for (let m of rooms) m.visible=', '\n','  submitRooms(eye,mirror,all);')
 sub('transformed=(sign(position)*(.5*ds-b)+normal*b)/ds;', 'if(dot(position,position)>.7502)b=0.;transformed=(sign(position)*(.5*ds-b)+normal*b)/ds;')
 inject('renderer.shadowMap.enabled = true;', 'prepareVisibility();')
 # 室内曲面按同一网格减少纬圈，继续用全部原位置、材质和风动画。
 sub('function interior(g, w, h, shop, level, index) {','function interior(g, w, h, shop, level, index) {\n  const farIdx=[],furniture=[];')
 sub('      idx.push(base + (ii ? ii[j] : j));','''      idx.push(base + (ii ? ii[j] : j));
    const low=indexForDistance(geo)||ii;
    for(let j=0;j<(low?low.length:p.count);j++)farIdx.push(base+(low?low[j]:j));''')
 segment='if(farBase>=0)roomRings(farIdx,farBase,base,geo,type,a,b,d);'
 if segment in s:
    sub(segment,segment+'\n    catalogueItem(furniture,farBase,farIdx.length,base,pos);')
 inject('  rooms.push(room);','  prepareRoomLevels(room,geo,farIdx,furniture);')
 # 物理道路。离线辐照度场与材质扫描直接封装入 HTML，保持可脱机启动。
 textures=[]
 for name,filename in [('stoneAl','diff'),('stoneN','nor_gl'),('stoneHeight','disp'),('stoneArm','arm')]:
    textures.append(f"loadSurface('{name}','data:image/jpeg;base64,"+asset('stone/'+filename+'.jpg')+"',true);")
 for name,filename in [('field','relief'),('roadFlux','ground'),('cafePlate','cafe'),('irradiance','volume'),('weatherCover','shelter'),('moonAtlas','moon'),('stressMap','ice')]:
    textures.append(f"loadSurface('{name}','data:image/png;base64,"+asset('light/'+filename+'.png')+"');")
 replace('// 为积雪画接触阴影、踩实的小径和暖光','// 64 × 64 米地表',source('Terrain').replace('/* @SURFACES@ */','\n'.join(textures)))
 ground=source('Ground').replace('/* @GROUNDVERTEX@ */',attr('GroundVertex')).replace('/* @GROUNDFRAGMENT@ */',attr('GroundFragment').replace('/* @PRESS@ */',attr('Press')))
 replace('const trackUniforms=', 'Y(world, snow, 0, -0.626',ground+'\n')
 replace('    if (mat.map === surface) {','    shader.uniforms.lampPower','')
 replace('#ifdef USE_MAP\nvec2 q=loc;', 'outgoingLight*=.987+.026*hash;','')
 replace('for (let m of world.children)\n  if (m.material?.map === surface)', 'const contactTex', 'createSnow();\n')
 sub('  submitRooms(eye,mirror,all);','  chooseGround(eye,mirror);\n  submitRooms(eye,mirror,all);')
 sub('  cam.position.y+=mix(onIce?.035:.0,.212,pierStep);','  cam.position.y+=mix(onIce?.035:terrainHeight(user.x,user.z),.212,pierStep);')
 sub('const stone=!board&&(Math.abs(user.x)<1.48&&user.z>4||Math.abs(Math.hypot(user.x,user.z)-5.8)<1);','const stone=!board&&surfaceAt(user.x,user.z,2)>.387;')
 # 行人阴影和潮湿反射
 inject('function finishMaterial(',source('Bounce'))
 replace('const shadowM = new T.MeshBasicMaterial({','// 逐层点亮绕树的灯带',source('Shadows'))
 sub('  reflectPond();','  projectShadows();\n  reflectPond();')
 sub('varying vec4 vRef;varying vec3 w;uniform sampler2D mirror,marks,frost;', 'varying vec4 vRef;varying vec3 w;uniform sampler2D slingShadow;uniform vec3 squareShade;uniform sampler2D mirror,marks,frost;')
 sub(' col+=scratches*vec3(.13,.18,.21)', ''' vec2 shadow=(p-squareShade.xy)*squareShade.z+.5;
 float penumbra=texture2D(slingShadow,clamp(shadow,.001,.999)).r*(1.-smoothstep(.436,.49,max(abs(shadow.x-.5),abs(shadow.y-.5))));
 col*=1.-penumbra*.74;
 col+=scratches*vec3(.13,.18,.21)''')
 sub('lens.firePoints = nearestLight;', 'lens.firePoints = nearestLight;\nlens.wetNormal=pavements.stoneN;\nlens.wetEnabled={value:1};')
 inject('uniform float cavity;float contact(vec2 pos,float z){',attr('Rain'))
 sub('color/=12.;aura/=11.;color*=contact(tc,z);','color/=12.;aura/=11.;color=roadMirror(p,normalize(ray),z,(1.-texture2D(src,uv).a)*1.302,color);color*=contact(tc,z);')
 sub('  lens.inside.value = 1 - outside;', '  lens.inside.value = 1 - outside;\n  lens.wetEnabled.value=chosenQuality==="low"||(chosenQuality==="auto"&&ratio<.859)?0:1;')
 # 材质照明。共享经过建筑与植物遮挡的暖光、天空可见度与月光方向。
 sub('sun.position.set(-32, 60, 28);','sun.position.set(-22.53,30.97,-70.4);sun.color.set(0xcbdfff);sun.intensity=1.18;')
 sub('new T.HemisphereLight(0xd1ddff, 0x665989, 1.56)','new T.HemisphereLight(0xc3d8ff, 0x685c80, 1.34)')
 sub('    let types = ["wood_table",','    prepareBounce(sh);\n    let types = ["wood_table",')
 replace('   vec3 cool=vec3(.21,.29,.52)', '   float occlusion=.55+.45*smoothstep(.0,.24,P.y);',attr('Finish'))
 replace('function shadeSurface(mat) {','shadeSurface(lit);',source('Lit'))
 sub('snowSkin.onBeforeCompile = (sh) => {', 'snowSkin.onBeforeCompile = (sh) => {\n  prepareBounce(sh);sh.uniforms.powerNeedles=gradeUniform;')
 sub('varying vec3 patchP;uniform vec4 lightsNear','varying vec3 patchP;uniform float powerNeedles;uniform vec4 lightsNear')
 replace(' vec3 col=vec3(.128,.231,.419)',' #include <opaque_fragment>',attr('Frost'))
 # 保留高亮能量和雪中间调。分离大范围散射，非多采样设备进行反走样。
 inject('const lensRT = new T.WebGLRenderTarget(2, 2, {',source('Optics'))
 sub('  samples: renderer.capabilities.isWebGL2 && !touch && !onCPU ? 4 : 0,','  type:colorBuffer,samples:availableMS,')
 replace('const haloRT = new T.WebGLRenderTarget(', 'lens.firePoints = nearestLight;',source('Bloom'))
 inject('uniform float cavity;float contact(vec2 pos,float z){',attr('Optics'))
 replace('vec3 color=texture2D(src,uv).rgb*2.,aura=', '// 玻璃外的真空段', '''vec3 color=focusedScene(uv,blur),aura=lightVeil(uv);
color=roadMirror(p,normalize(ray),z,(1.-texture2D(src,uv).a)*1.302,color);
color*=contact(uv,z);
''')
 replace('color+=aura*vec3(1.,.78,.58)', 'gl_FragColor=vec4(max(color,vec3(0.)),1.);','''color+=aura*vec3(1.,.977,.943)*(.98-.36*veil);
color=processNegative(color);
float rayFalloff=dot(uv-.5,uv-.5);
color*=1.-.32*rayFalloff;
float g=hash2(floor(gl_FragCoord.xy))-.5;
color*=1.+g*.011;
''')
 sub('    haloRT.setSize(Math.ceil(w / 5), Math.ceil(h / 5));','''    haloRT.setSize(Math.ceil(w/3),Math.ceil(h/3));
    veilRT.setSize(Math.ceil(w/12),Math.ceil(h/12));
    blurTap.set(1.54/haloRT.width,1.54/haloRT.height);
    lens.aa.value=lensRT.samples>0?0:1;''')
 sub('  renderer.render(haloScene, quadCam);', '''  renderer.render(haloScene, quadCam);
  renderer.setRenderTarget(veilRT);
  renderer.render(veilScene,quadCam);''')
 # 视锥分组已保证独立可见性，移除旧街区的重复批次。只上传真正要提交的实例前缀。
 replace('      let cell =\n        owner === world','      let key = [owner.id, geo.id, mat.id, cell]', '      const cell = 0;\n')
 replace('let flakes = [];','// 用轨迹参数绑定列车',source('Weather'))
 sub('  flakes.forEach((m) => (m.uniforms.time.value = t + townClock));','''  updatePrecipitation();
  flakes.forEach((m) => {m.uniforms.time.value=t+townClock;m.uniforms.userWind.value=lowMotion?.35:1;});''')
 sub('const gradeUniform = { value: 1 };','')
 inject('const paneGeometry = new T.PlaneGeometry(1, 1);','const gradeUniform={value:1};\n'+source('Craft').replace('/* @METAL@ */',attr('Metal')))
 sub('  chooseGround(eye,mirror);','  chooseGround(eye,mirror);\n  chooseCraft(eye,mirror);')
 replace('// 邮局前的铸铁信箱和金色投递口','// 钟楼拱门和悬挂的黄铜钟',source('Post'))
 replace('  let unfold=smooth(mailTime/', '  rasterTracks(dt);','''  const sending=mailTime>=0&&mailTime<2.1;
  let unfold=smooth(mailTime/.44)*(1-smooth((mailTime-1.47)/.36));
  let liftLetter=smooth((mailTime-.23)/.728)*(1-smooth((mailTime-1.186)/.414));
  flap.rotation.x=-1.254*unfold-.032*S(17.33*mailTime)*unfold;
  slip.visible=sending&&unfold>.01;
  slip.position.z=.194+.138*liftLetter;
  slip.position.y=1.125+.009*liftLetter;
  slip.rotation.x=-.097*liftLetter;
  if(mailTime>=.94&&mode==="walk"&&mailCycle>0&&mailShownAt!==mailCycle&&sheet.hidden&&!photo){
    mailShownAt=mailCycle;readLetter();
  }
''')
 sub('17.33+.18*u),44+11*tall,3.7);','17.33+.18*u),44+11*tall,mix(2.65,1.81,u));')
 sub('mailCycle=t;sound("paper",.58);','mailShownAt=-60;mailCycle=t;sound("paper",.58);')
 sub('renderer.shadowMap.needsUpdate = true;', 'renderer.shadowMap.needsUpdate = false;',2)
 contact_assets=here.parent/'assets'/'light'
 sampler=source('ShadowMap').replace('/* @LABELS@ */',(contact_assets/'contact.json').read_text()).replace('/* @CONTACTS@ */',asset('light/contact.bin'))
 inject('// 远近两层雪与暖白蒸汽',sampler+source('Depth'))
 sub('  captured = false;\n  if (audio && !paused','  captured = false;\n  sun.shadow.map.texture.needsUpdate=true;\n  if (audio && !paused')
 sub('const colorBuffer=hdrEnabled?T.HalfFloatType:T.UnsignedByteType;', '''const colorBuffer=hdrEnabled?T.HalfFloatType:T.UnsignedByteType;
reflectionRT.texture.type=lakeRT.texture.type=colorBuffer;''')
 replace('const soleData = Array.from({ length: 4 }','function magic(t,dt)',source('Press'))
 sub('Promise.all(readyImages).then(() => {','Promise.all(readyImages).then(() => {\n  earlierSteps();')
 sub('  const onIce = Math.hypot((user.x + 17) / 8, user.z / 6) < 1;', '  const onIce = !onBoards(user.x,user.z)&&Math.hypot((user.x+17)/8,user.z/6)<1;')
 replace('const iceSeed = seed;', 'const waterView = new T.Frustum()',source('Ice').replace('/* @ICE@ */',attr('Ice')))
 sub('  projectShadows();','  projectShadows();\n  traceEdges();')
 sub('  lake.visible = false;','  writeEdges();\n  iceResolution.value.set(1/lakeRT.width,1/lakeRT.height);\n  lake.visible = false;')
 sub('  if (iceStrength.value <= 0.002 || c.y < 0.08) return;', '''  if(c.y<.042){iceStrength.value=0;return}
  if(iceStrength.value<=.002)return;''')
 replace('  if (typeof lakeRT !== "undefined" && lakeRT)', '\n}\nwindow.onresize', '''  if(typeof lakeRT!=="undefined"&&lakeRT){
    const maxSide=chosenQuality==="low"?320:chosenQuality==="high"?1116:touch?546:713;
    const size=Math.min(maxSide/Math.max(innerWidth,innerHeight),ratio);
    lakeRT.setSize(Math.max(8,Math.round(innerWidth*size)),Math.max(8,Math.round(innerHeight*size)));
  }''')
 sub('    Math.hypot(x, z) < 30.8 &&','    Math.hypot(x,z)<30.8&&Math.hypot((x+20.132)/1.22,(z-4.711)/.814)>1&&')
 replace('{\n const g=new T.BufferGeometry(), p=[], idx=[], c=[], N=392, W=15;', 'for (let i = 0; i < 510; i++) rand();',source('Shore'))
 sub('  earlierSteps();','  bindShore();\n  if(typeof bindBankMaterial==="function")bindBankMaterial(snowRoad.material);\n  earlierSteps();')
 sub('  cam.position.y+=mix(onIce?.035:terrainHeight(user.x,user.z),.212,pierStep);','  cam.position.y+=mix(terrainHeight(user.x,user.z),.212,pierStep);')
 replace('// 码头。梁端和木板在岸上有支承','seed = streetSeed;',source('Joinery')+source('Pier'))
 sub('    x: -11.3,\n    z: 2.78,\n    y: 1.28,','    x: launchShelf.x,\n    z: launchShelf.z,\n    y: launchShelf.y+.297,')
 replace('let floating = [],', '// 小镇的隐藏夜空', 'const hotMug=group(scene);\n'+source('Lantern')+'\nseed=magicSeed;for(let j=0;j<48;j++)rand();\n')
 sub('  updateWicks();','  flyLanterns(t);\n  updateWicks();')
 replace('  for (let { g, a, rate, s, j } of floating)', '  fireworks.visible = festival;', '')
 sub('    if(t-events.lantern<3)return; events.lantern = t;', '    if(t-lastLaunch<4.42)return; events.lantern=t;')
 sub('    yaw = 1.34;\n    pitch = 0.175;','    pitch=-.127;')
 sub('  const lift = t - events.lantern,\n    special = t - events.aurora,','  const special = t - events.aurora,')
 sub('  let festival = special >= 0 && special < 25,\n    active = lift >= 0 && lift < 26;', '  let festival = special >= 0 && special < 25;')
 replace('for (let [x, z] of [\n  [-16.82, 7.24]', '// 冰湖使用镜像投影',source('Bench')+source('Friend'))
 replace('  let frost = t - events.friend;', '  let ding=t-events.bell;', '  waveToVisitor(t-events.friend);\n')
 replace('Promise.all(readyImages).then(() => {','\n</script>',source('Warm')+'''
bindShore();
if(typeof bindBankMaterial==="function")bindBankMaterial(snowRoad.material);
const linkedWorld=lightPrograms();
Promise.all(readyImages).then(async()=>{
 readyImages.length=0;
 earlierSteps();
 await warmWinter();
 draw(0);winterReady=true;
 $("load").hidden=true;start.hidden=false;
 last=performance.now();requestAnimationFrame(tick);
}).catch(err=>{
 console.error(err);$("load").hidden=false;
 $("load").textContent="启动遇到问题，请重新在支持 WebGL 2 的浏览器中打开。";
 window.testFailure=String(err?.message||err);
});\n''')
 sub('  resize();\n  draw(0);','  resize();\n  if(typeof winterReady!=="undefined"&&winterReady)draw(0);')
 # 慢帧仍按世界时间推进步行。每一小段最多移动 70 mm，分别做横纵碰撞。
 sub('    step(dt);','''    const pieces=Math.max(1,Math.ceil(dt*42));
    for(let i=0;i<pieces;i++)step(dt/pieces);''')
 sub('    draw(min(0.1,dt));','    draw(mode==="walk"?dt:min(0.1,dt));')
 # 近景片先留一段无人天空，驯鹿从画外进入才跟上雪橇。相机只取航路样本，不改飞行时钟。
 sub('let k=q(10.85,18), {p,d}=flightPose(t);','''let k=q(10.85,18);
    const lead=3.51*Math.pow(1.-clamp(k/.775),1.49);
    const {p,d}=curvePose(flightTime(t)+lead);''')
 return s
