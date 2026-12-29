"""离线高山云杉、节饰和树下礼物。使用独立随机序列，不改写其他街区的布局。"""
from pathlib import Path

def _js(key):
    return (Path(__file__).parent/('foliage'+key+'.js')).read_text(encoding='utf8')+'\n'

def apply(s):
    def span(a,b,val):
        nonlocal s
        i=s.index(a)
        j=s.index(b,i)
        s=s[:i]+val+s[j:]
    def edit(a,val):
        nonlocal s
        assert s.count(a)==1,a[:60]
        s=s.replace(a,val,1)
    span('// 松针轮廓由下垂的分枝构成','const pineFoot=(',_js('Bark')+_js('Scales')+_js('Seal')+_js('Sites')+_js('').replace('/*powder*/',_js('Powder')).replace('/*roots*/',_js('Roots')).replace('/*floor*/',_js('Floor')).replace('/*garden*/',_js('Plants')).replace('/*clearance*/',_js('Clearance')).replace('/*fronds*/',_js('Frond')))
    span('const pineFoot=(', 'function rooted(g, x, y, z, h)',_js('Stand')+'const pineFoot=rootSnow();\n')
    span('function rooted(g, x, y, z, h)', 'function pine(x, z, h)', '''function rooted(g,x,y,z,h) {
  if(h<=2)return;
  if(y===0&&typeof bindShore==="function")snowAprons.register(x,z,h);
  else part(g,pineFoot,snow,x,y,z,h,h*(x===0&&z===0?.49:1.),h,0,x,0,snowSkin);
}

''')
    edit('  const stateFir = seed;', '  [x,z]=forestPainter.plan.locate(x,z,h);\n  const stateFir = seed;')
    span('  else Y(world, 0x402e21, x,','  shade(x, z, h * 0.4);','  rand();\n')
    edit('    part(world, spruce, 0xffffff, x, 0, z, h, h, h, 0, i, 0, pineMat[1]);','    naturalFir(x,0,z,h);')
    edit('boughs(16);','for(let i=0;i<3088;i++)rand();')
    span('function buildRime(variant,','flush();','forestPainter.bake();\n')
    span('// 细分同一块枝雪。','// 固定光源只烘焙一次阴影','const frostLOD=()=>{};\n\n')
    edit('for (let m of sprays) m.visible = !mirror && m.count > 0;', 'forestPainter.submit(eye,mirror,all);')
    span('const ornamentGeo=new T.SphereGeometry(','// 街灯、跨街灯串、长椅与雪人',_js('Layout')+_js('Star')+_js('Decor').replace('/*glaze*/',_js('Panorama')+_js('Glaze')))
    span('const postPaper = canvas(', 'block(0, 3.33,', _js('Letter'))
    edit('    if (distTo(p) > p.r + 1.8) continue;', '''    if (distTo(p) > p.r + 1.8) continue;
    // 俯看火漆时，树冠热点通常在屏幕外。直接按纸面选取同一个广场交互。
    if(p.id==="tree"&&distTo(p)<4.1&&cam.position.z>3.466){
      const ray=new T.Raycaster();
      ray.setFromCamera({x:e.clientX*2/innerWidth-1,y:1-e.clientY*2/innerHeight},cam);
      if(ray.intersectObject(letter,false).length){pick=p;best=0;break;}
    }''')
    edit('    m.material.uniforms.spark = fireClock;','    treeJewels.windLights(m);\n    m.material.uniforms.spark = fireClock;')
    if '树下的信封上有一枚金星。' in s:
        edit('树下的信封上有一枚金星。','树下的信封上有一枚六角雪花金印。')
    # 旧版树底的方框仍供镇民选路。步行者按露根半径留脚部余量，上方净空另算。
    edit('    block(x, z, radius, radius);','    block(x, z, radius, radius);obstacles[obstacles.length-1][4]=1;')
    edit('Math.hypot(x - tr.x, z - tr.z) < tr.h * 0.066 + 0.23,',
         'Math.hypot(x - tr.x, z - tr.z) < tr.h * .048 + .153,')
    edit('!obstacles.some(([a, b, w, d]) => abs(x - a) < w && abs(z - b) < d)',
         '!obstacles.some(([a,b,w,d,trunk])=>!trunk&&abs(x-a)<w&&abs(z-b)<d)')
    edit('    !closeForest.some(','''    (!forestPainter.pots||forestPainter.pots.room(x,z)) &&
    forestPainter.headroom(x,z)+.003 >= (arguments[2]??1.65) &&
    !closeForest.some(''')
    edit('function step(dt) {','let risingPastBough=false;\nfunction step(dt) {')
    edit('if (safe(user.x + dx, user.z))', 'if (safe(user.x + dx, user.z,user.y))')
    edit('if (safe(user.x, user.z + dz))', 'if (safe(user.x, user.z + dz,user.y))')
    edit('user.y=mix(user.y,kneel||keys.KeyC?.52:1.65,1-Math.exp(-dt*11));',
         '''const clear=min(1.65,max(.52,forestPainter.headroom(user.x,user.z)));
  // 蹲在枝下松开按键后，头顶空间会随移动逐步腾出。跨过相邻格时限制自动抬头的速度。
  const nextEye=mix(user.y,kneel||keys.KeyC?.52:clear,1-Math.exp(-dt*11));
  if(clear<1.649)risingPastBough=true;
  else if(user.y>1.59||kneel||keys.KeyC)risingPastBough=false;
  user.y=risingPastBough?min(nextEye,user.y+2.51*dt):nextEye;''')
    return s
