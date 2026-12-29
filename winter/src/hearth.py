"""球外。房间与球内共用同一世界坐标和摄影机，透射在主颜色缓冲内以真实深度求交。"""
from pathlib import Path
import base64
here=Path(__file__).parent
def code(name):return (here/("hearth"+name)).read_text()
def asset(name):
    data=base64.b64encode((here.parent/'assets'/name).read_bytes()).decode('ascii')
    return globals().get('pack_asset',str)(data)
def apply(s):
 def sub(a,b,n=1):
    nonlocal s
    assert s.count(a)==n,(a[:79],n,s.count(a))
    s=s.replace(a,b)
 def between(a,b,body):
    nonlocal s
    start=s.index(a); stop=s.index(b,start+len(a));s=s[:start]+body+'\n'+s[stop:]
 # 外壳改为两界面的解析球壳。保留旧程序雪夜的随机序列。
 between('const glass = mesh(', 'const sky = mesh(', '''
const glass=group(outer,0,17,0);
const brass=new T.MeshStandardMaterial({color:0x9e6736,metalness:.57,roughness:.363});
for(let j=0;j<131072;j++)rand();''')
 between('const den = new T.Scene(),','const noiseGL =','const den = new T.Scene(),fireClock={value:0};')
 between('let table = mesh(', '// 月台、钟楼入口、邮筒和街头陈设','for(let j=0;j<3244;j++)rand();')
 images=[]
 for name,file in [('walnutGrain','diff'),('walnutRelief','nor_gl'),('walnutPores','arm')]:
    images.append(f"loadSurface('{name}','data:image/jpeg;base64,"+asset('walnut/'+file+'.jpg')+"',true);")
 shell=code('Scenes.js').replace('/* @IMAGES@ */','\n'.join(images))
 shell=shell.replace('/* @FRAGMENT@ */',code('Surface.glsl')).replace('/* @PERF@ */',code('DetailLevel.js'))
 sub('    roomAnimation(t + townClock);','    roomAnimation(t + townClock);\n    chooseInterior(cam);')
 for name in ['Turnery','Wax','Desk','Presents','Room','Embers','Details','Bake']:
    if name=='Bake':
        if (here.parent/'assets/room/home.json').is_file():
            h=code('Bake.js').replace('/* @LABELS@ */',(here.parent/'assets/room/home.json').read_text())
            shell+='\n'+h.replace('/* @HOMES@ */',asset('room/home.bin')).replace('/* @TABLE@ */',asset('room/desk.png'))
    else:shell+='\n'+code(name+'.js')
 shell=shell.replace('/* @FRESNEL@ */',code('Lamps.glsl')).replace('/* @FAR@ */',code('Room.glsl'))
 between('// 近景用木桌上的物件建立尺度','seed = roomSeed;',shell)
 sub('  glass.material.uniforms.fade.value = o;', '  windowGlass.value=o;')
 sub('new T.PerspectiveCamera(50, 1, 0.045, 790)','new T.PerspectiveCamera(50, 1, 0.045, 1620)')
 sub('nearClip*790./(790.-texture2D(zbuf,at).r*(790.-nearClip))','nearClip*1620./(1620.-texture2D(zbuf,at).r*(1620.-nearClip))')
 sub('nearClip*790./(790.-raw*(790.-nearClip))','nearClip*1620./(1620.-raw*(1620.-nearClip))')
 sub('lens.firePoints = nearestLight;', '''lens.firePoints = nearestLight;
lens.diningRoom=denUniform.cubeGlass;
lens.flameHome=denUniform.flameHome;
lens.speckle=denUniform.relief;
lens.shellPower=windowGlass;
lens.fuelTime=fireClock;''')
 sub('uniform float cavity;float contact(vec2 pos,float z){',code('Lamps.glsl')+code('Shell.glsl')+'\nuniform float cavity;float contact(vec2 pos,float z){')
 between('// 求光线与外壁交点', 'float raw=texture2D(zbuf,uv).r;', '''vec3 glaze=vec3(0.),passLight=vec3(1.);
if(shellPower>.0004)crystalView(tc,uv,glaze,passLight);''')
 sub('color=processNegative(color);','color=processNegative(color*passLight+glaze);')
 sub('smoothstep(196.,349.,z)*4.38','smoothstep(248.,601.,z)*2.56')
 # 天穹给出介质后表面。先绘球内，不必在球内每个像素背后再求壁炉火焰和窗外景物。
 # 更近的烛台、桌上植物、底座照旧参与深度测试和折射遮挡。
 sub('side: T.BackSide,\n    depthWrite: false,\n    vertexShader: `varying vec3 p;', 'side: T.BackSide,\n    depthWrite: true,\n    vertexShader: `varying vec3 p;')
 sub('  if (d > 53) {\n    den.rotation.y=0;', '  renderer.render(scene, cam);\n  if (d > 53) {\n    den.rotation.y=0;')
 sub('  renderer.render(scene, cam);\n  renderer.setRenderTarget(haloRT);', '  renderer.setRenderTarget(haloRT);')
 sub('float skyRay=smoothstep(680.,780.,z);', 'float skyRay=1.-smoothstep(.23,.71,(-b0+root)-z*length(ray));')
 sub('Math.max(.542,.452/cam.aspect)','Math.max(.489,.518/cam.aspect)')
 sub('15 + S(.216)*dist(), C(.216)*dist()', '15 + S(.181)*dist(), C(.181)*dist()')
 sub('Object.assign(orbit, { a: 0, b: 0.216, r: dist() });', 'Object.assign(orbit, { a: 0, b: 0.181, r: dist() });')
 return s
