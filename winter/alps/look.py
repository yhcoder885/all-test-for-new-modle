"""山体、天空和山脚林的小型真机位渲染器。直接编译产品 JS / GLSL 源码。
为缩短周转不加载镇内，也不包含球外玻璃、光晕与抗锯齿。最后要用 labkit 重查集成版。"""
import sys,os,json,base64,time,tempfile
from pathlib import Path
W=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(W));sys.path.insert(0,str(W/'src'))
import alps
from labkit import offline
def assembly():
 base=(W/'src/base.in').read_text()
 sky=base[base.index('const sky = mesh('):base.index('let dots = new Map();')+21]
 path=(W/'src/coreTerrain.js').read_text().split('/* @SURFACES@ */')[0]
 opt=(W/'src/coreOptics.glsl').read_text()
 matrix='const float tone=1.;\n'+opt.splitlines()[2]+'\n'+opt[opt.index('vec3 processNegative'):]
 init=base[base.index('const imgLoader = new'):base.index('texset.brickDepth =')].replace('"wood_table", "snow_02", "dark_wooden_planks", "red_brick_03"','"snow_02"')
 src=(W/'assets/surfaces.js').read_text()
 jpgs={k:v for k,v in json.loads(src[src.index('{'):src.rindex('}')+1]).items() if k.startswith('snow_02')}
 driver="""<meta charset=utf-8><span id='load'></span><script>!"""+(W/'assets/three.min.js').read_text()+""";</script><script>
const T=THREE,pi=Math.PI,tau=pi*2,S=Math.sin,C=Math.cos,V=(...p)=>new T.Vector3(...p),{min,max,abs,floor,sqrt,pow}=Math;
const mix=(a,b,t)=>a+(b-a)*t,clamp=(a,b=0,c=1)=>min(c,max(b,a)),smooth=v=>(v=clamp(v),v*v*(3-2*v));
let seed=127;
const rand=()=>(seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296;
const renderer=new T.WebGLRenderer({preserveDrawingBuffer:true}),view=renderer.domElement,scene=new T.Scene(),world=new T.Group(),onCPU=true,cam=new T.PerspectiveCamera(49,innerWidth/innerHeight,.02,722);
document.body.append(view);renderer.setSize(innerWidth,innerHeight);
scene.add(world);
const mesh=(g,geo,mat)=>{let m=new T.Mesh(geo,mat);g.add(m);return m};
const group=g=>{let t=new T.Group();g.add(t);return t};
const texfiles="""+json.dumps(jpgs)+';\n'+init+path
 # Use production patch routine without embedding all village assets.
 s=alps.apply(sky+'\n// 连续地形网格，积雪按坡度和山脊曲率分布\nfor (let j = 0; j < 36; j++) rand();\n    globeFov(orbit.r),\n  );')
 driver+=s[:s.index('for (let j = 0; j < 36; j++) rand();')]
 driver+="""
 sky.position.y=17;sky.renderOrder=67;
 const transfer=`"""+matrix+"""`;
 const processed=new Set();
 scene.traverse(m=>{
  if(m.material&&!processed.has(m.material)){
    let mat=m.material;processed.add(mat);
    mat.fragmentShader=mat.fragmentShader.replace(/void main\\s*\\(\\s*\\)/,'void paint()')+'\\n'+transfer+`
void main(){
  paint();
  gl_FragColor.rgb=processNegative(gl_FragColor.rgb);
  #include <colorspace_fragment>
}`;
  }
 });
 Promise.all(readyImages).then(()=>document.querySelector('#load').hidden=true);
 function snap(a){
   cam.position.set(...a.slice(0,3));cam.fov=a[6];cam.lookAt(...a.slice(3,6));cam.updateProjectionMatrix();
   sky.material.uniforms.skyTime.value=a[7]??44.;
   sky.material.uniforms.enchantment.value=a[8]??0.;
   renderer.render(scene,cam);
   return [view.toDataURL('image/jpeg',.975).split(',')[1],renderer.info.render];
 }
 </script>"""
 return driver
def main():
 out,w,h,seq=sys.argv[1:]
 out=Path(out);out.mkdir(exist_ok=True,parents=True)
 st=time.monotonic()
 with tempfile.TemporaryDirectory() as d:
  p=Path(d)/'alps.html';p.write_text(assembly())
  with offline(p,int(w),int(h),debug=False) as pg:
   for i,v in enumerate(seq.split(';')):
    if v.startswith(('f','intro')):continue
    b,s=pg.evaluate('a=>snap(a)',list(map(float,v.split(','))))
    (out/('%03d.jpg'%i)).write_bytes(base64.b64decode(b))
    print(i,round(time.monotonic()-st,2),s['triangles'],s['calls'],flush=True)
if __name__=='__main__':main()
