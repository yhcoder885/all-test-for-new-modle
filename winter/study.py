"""只装配球外房间，保留材质、照明和反射探头。用来检查道具背面和遮挡误差。
可传 ... 'x,y,z,tx,ty,tz,纵角,时间;...'，近裁剪 0.045，关闭景深和眩光。"""
import sys,time,json,os,base64,tempfile
from pathlib import Path
from labkit import offline
W=Path(__file__).resolve().parent
S=W/'src'
sys.path.insert(0,str(S))
import hearth
def assembly(script=''):
 base=(S/'base.in').read_text()
 def js(name):return (S/(name+'.js')).read_text()
 def part(a,b,source=base):return source[source.index(a):source.index(b,source.index(a)+len(a))]+'\n'
 full=hearth.apply(base+"\ncolor=processNegative(color);")
 need={'snow_02','dark_wooden_planks'}
 src=(W/'assets/surfaces.js').read_text()
 jpgs={k:v for k,v in json.loads(src[src.index('{'):src.rindex('}')+1]).items() if k.split('-')[0] in need}
 p="""<meta charset=utf-8><span id='load'></span><script>!"""+(W/'assets/three.min.js').read_text()+""";</script><script>
'use strict';
"""+part('// 世界坐标','function createRenderer')+"""
const renderer=new T.WebGLRenderer({preserveDrawingBuffer:true}),view=renderer.domElement,onCPU=true;
const scene=new T.Scene(),cam=new T.PerspectiveCamera(49,innerWidth/innerHeight,.045,1620);
const contextGL=renderer.getContext();
document.body.append(view);renderer.setSize(innerWidth,innerHeight);
const texfiles="""+json.dumps(jpgs)+';\n'
 p+=part('const group =','const world =')+part('function mesh(', '// 根据材质')+part('function canvas(','// 室内散景')
 p+=part('const imgLoader =','texset.brickDepth =').replace('"wood_table", "snow_02", "dark_wooden_planks", "red_brick_03"','"snow_02", "dark_wooden_planks"')
 p+=js('materialsBevel')+'const roundStock=chamferGeometry();\n'
 p+=js('coreTerrain').split('/* @SURFACES@ */')[0]
 p+=js('coreVisibility').split('function geoVariant(')[0]
 p+=js('coreCraft').split('function chooseCraft(')[0]
 p+=js('foliageSeal')
 p+=part('const den = new T.Scene(),','const noiseGL =',full)+part('const noiseGL =','let table = mesh(')+part('const roomSeed=seed;','seed = roomSeed;',full)
 opt=(S/'coreOptics.glsl').read_text()
 matrix='const float tone=1.;\n'+opt.splitlines()[2]+'\n'+opt[opt.index('vec3 processNegative'):]
 p+="""\nconst lensRT=new T.WebGLRenderTarget(innerWidth,innerHeight,{type:T.HalfFloatType});
 const post=new T.Scene(),eye2=new T.OrthographicCamera(-1,1,1,-1,.1,2);eye2.position.z=1;
 const transfer=new T.ShaderMaterial({
   uniforms:{lit:{value:lensRT.texture}},
   vertexShader:`varying vec2 pos;void main(){pos=uv;gl_Position=vec4(position.xy,0.,1.);}`,
   fragmentShader:`uniform highp sampler2D lit;varying vec2 pos;
"""+matrix+"""
void main(){
 gl_FragColor=vec4(processNegative(texture2D(lit,pos).rgb),1.);
 #include <colorspace_fragment>
}`
 });
 mesh(post,new T.PlaneGeometry(2,2),transfer);
 renderer.info.autoReset=false;
 const choices={};
 den.traverse(o=>{if(o.isMesh&&o.name)choices[o.name]=[o.geometry.attributes.position.count,o.geometry.index?.count/3]});
 Promise.all(readyImages).then(()=>{
   captureRoom();
   document.querySelector('#load').hidden=true;
 });
 function snap(a){
   cam.position.set(...a.slice(0,3));cam.fov=a[6];cam.lookAt(...a.slice(3,6));cam.updateProjectionMatrix();
   cam.updateMatrixWorld();
   cam.userData.focal=cam.projectionMatrix.elements[5]*innerHeight*.5;
   roomAnimation(a[7]??44);
   if(typeof chooseInterior==='function')chooseInterior(cam);
   renderer.info.reset();
   """+script+"""
   renderer.setRenderTarget(lensRT);
   renderer.render(den,cam);
   renderer.setRenderTarget(null);
   renderer.render(post,eye2);
   return [view.toDataURL('image/jpeg',.969).split(',')[1],renderer.info.render];
 }
</script>"""
 return p
def main():
 out,w,h,seq=sys.argv[1:5]
 out=Path(out);out.mkdir(exist_ok=True,parents=True)
 st=time.monotonic()
 with tempfile.TemporaryDirectory() as d:
  p=Path(d)/'den.html';p.write_text(assembly(sys.argv[5] if len(sys.argv)>5 else ''))
  with offline(p,int(w),int(h),debug=False) as pg:
   (out/'geo.json').write_text(json.dumps(pg.evaluate('()=>choices'),ensure_ascii=False))
   for i,v in enumerate(seq.split(';')):
    if v.startswith(('f','intro')):continue
    before=time.monotonic()
    b,s=pg.evaluate('a=>snap(a)',list(map(float,v.split(','))))
    (out/('%03d.jpg'%i)).write_bytes(base64.b64decode(b))
    print(i,round(time.monotonic()-st,2),s['triangles'],s['calls'],round((time.monotonic()-before)*1000),flush=True)
if __name__=='__main__':main()
