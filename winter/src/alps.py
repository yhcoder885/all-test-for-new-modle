"""在球内建立连续冰川山谷与调度光照相关的天空。"""
from pathlib import Path
import base64
here=Path(__file__).parent
assets=here.parent/'assets'/'alps'
def data(n):return globals().get('pack_asset',str)(base64.b64encode((assets/n).read_bytes()).decode('ascii'))
def code(n):return (here/("alps"+n)).read_text()
def apply(s):
 def sub(a,b):
    nonlocal s
    assert s.count(a)==1,(a[:77],s.count(a))
    s=s.replace(a,b)
 def span(a,b,c):
    nonlocal s
    start=s.index(a);end=s.index(b,start)
    s=s[:start]+c+'\n'+s[end:]
 block=code('Scene.js')
 for h,f in [('INFO','terrain.json'),('SPINE','spine.bin'),('RANGE','range.bin'),('EYE','eye.bin')]:
    block=block.replace('/* @'+h+'@ */',data(f) if f.endswith('.bin') else (assets/f).read_text())
 maps=''
 for binding,path,repeat in [('sedimentary','diff.jpg',True),('minerals','nor_gl.jpg',True),('mountainAspect','aspect.png',False),('selene','lunar.jpg',False),('alpineDistance','horizon.png',False)]:
    typ='jpeg' if path.endswith('.jpg') else 'png'
    maps+="loadSurface('"+binding+"','data:image/"+typ+";base64,"+data(path)+"',"+str(repeat).lower()+");\n"
 maps+="""
pavements.mountainAspect.value.wrapS=T.RepeatWrapping;
pavements.selene.value.flipY=true;
sky.material.uniforms.selene=pavements.selene;
pavements.alpineDistance.value.wrapS=T.RepeatWrapping;
sky.material.uniforms.alpineDistance=pavements.alpineDistance;
"""
 block=block.replace('/* @BED@ */',code('Bed.glsl'))
 if 'for (let i = 0; i < 216; i++) {' in s and 'const naturalFir=forestPainter.plant;' in s:
    span('// 连续地形网格，积雪按坡度和山脊曲率分布', 'for (let j = 0; j < 36; j++) rand();','')
    span('for (let i = 0; i < 216; i++) {','for (let i = 0; i < 80; i++) {',maps+block+'\ntimberLine.populate();')
 else:
    span('// 连续地形网格，积雪按坡度和山脊曲率分布', 'for (let j = 0; j < 36; j++) rand();',maps+block)
 sub('    globeFov(orbit.r),\n  );','''    globeFov(orbit.r),
  );
  highEarth.safe(cam.position);
  if(typeof avoidTable==="function")avoidTable(cam.position,target);
  cam.lookAt(target);''')
 if (here/'alpsSky.glsl').is_file():
    span('uniform float interior,skyTime,enchantment;varying vec3 p;', '\n`,\n  }),\n);\nlet dots = new Map();',code('Sky.glsl'))
 if (here/'alpsFlank.js').is_file():sub('seed=highlandStart;',code('Flank.js')+'\nseed=highlandStart;')
 return s+'\n<!--\n'+(assets/'NOTICE.txt').read_text()+'\n-->\n'
