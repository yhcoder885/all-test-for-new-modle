"""仅测试显存压缩流水线。用真实 WebGL 着色器各读回一块像素，和未压缩采样数值比较。"""
import sys,os,math,base64,json
from pathlib import Path
from transcode import ROOT,maps
sys.path.append(str(ROOT))
sys.path.append(str(ROOT/'src'))
import codec,loopload
from playwright.sync_api import sync_playwright
from shoot import launch
import numpy as np
from PIL import Image
import io
def probe(code,mode,browser):
 page=browser.new_page(viewport={'width':256,'height':256},offline=True)
 errors=[]
 def js_error(exc):
    errors.append(exc)
    print(str(exc)[:260],(exc.stack or '')[:240])
 page.on('console',lambda e:print(e.type,e.text[:390]) if e.type=='error' else None)
 page.on('pageerror',js_error)
 replaces=[]
 if 'noworker' in mode:replaces.append('window.Worker=undefined;')
 if 'rgba' in mode:replaces.append('const old=contextGL.getExtension.bind(contextGL);contextGL.getExtension=(n)=>/bptc|astc/.test(n)?null:old(n);')
 if 'low' in mode:replaces.append('Object.defineProperty(navigator,"deviceMemory",{get(){return 2}});')
 if 'broken' in mode:replaces.append('window.Worker=function(){ throw Error("无 Worker") };')
 html=code.replace('/*mode*/',''.join(replaces))
 loopload.load(page,html)
 if errors:raise errors[0]
 page.wait_for_function('!!window.ready||!!window.error',timeout=80000)
 info=page.evaluate('()=>window.error||[window.ready,fmt(),contextGL.getSupportedExtensions().filter(n=>n.includes("compressed_texture"))]')
 print(mode,info,flush=True)
 if not isinstance(info,list):raise RuntimeError(info)
 for key,src in maps():
  if key not in info[0]['keys']:continue
  meta,buf=page.evaluate('key=>take(key)',key)
  raw=np.frombuffer(base64.b64decode(buf),np.uint8).reshape((192,192,4))
  orig=np.asarray(Image.open(io.BytesIO(src)).convert('RGB'))[::-1]
  if meta['width']*2==orig.shape[1]:
    # 低内存分支从首个缩略级读取。按原图的 2×2 覆盖范围做参考，离线编码器用 Mitchell 滤波。
    h,w,c=orig.shape
    orig=orig.reshape(h//2,2,w//2,2,c).mean((1,3))
  ref=orig[207:399,93:285]
  mse=((raw[:,:,:3].astype(np.float32)-ref)**2).mean()
  print(key,meta,'PSNR %.2f dB'%(-10*math.log10(max(.01,mse)/(255**2))),'alpha',raw[:,:,3].min(),flush=True)
  assert raw[:,:,3].min()>0 and meta['error']==0 and mse<134
 check=page.evaluate('()=>verifyChannels()')
 print('R8 RG8 采样',check,flush=True)
 for err,tone in check:assert err==0 and tone[0]==87 and tone[2]==0
 assert check[1][1][1]==181
 if errors:raise errors[0]
 page.close()
def build():
 code=(ROOT/'assets/three.min.js').read_text()
 s0="""<!DOCTYPE html><meta charset="utf-8"><script>!"""+code+"""
const T=THREE, renderer=new T.WebGLRenderer({preserveDrawingBuffer:true,antialias:false});
renderer.setSize(192,192);
const contextGL=renderer.getContext(),onCPU=false,readyImages=[];
/*mode*/
function imageMap(name) { throw Error('unexpected') }
const textures={},keys=Object.keys(encodedScans),start=performance.now();
for(const key of keys)textures[key]=imageMap(key);
const fmt=()=>[winterTextures.format,winterTextures.skipLarge];
Promise.all(readyImages).then(a=>window.ready={keys,msec:performance.now()-start}).catch(e=>window.error=String(e));
const scene=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,.01,4);
camera.position.z=1;
let un={tex:{value:null},span:{value:new T.Vector2()}};
scene.add(new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:un,
 vertexShader:'void main(){gl_Position=vec4(position,1.);}',
 fragmentShader:'uniform sampler2D tex; uniform vec2 span; void main(){gl_FragColor=texture2D(tex,(vec2(93.,207.)+gl_FragCoord.xy)/span);}'
})));
function take(key){
 let gl=contextGL,texture=textures[key],width=texture.image.width,height=texture.image.height;
 un.tex.value=texture;un.span.value.set(width,height);
 let t=performance.now();renderer.render(scene,camera);
 let pix=new Uint8Array(192*192*4);gl.readPixels(0,0,192,192,gl.RGBA,gl.UNSIGNED_BYTE,pix);
 let str='';for(let j=0;j<pix.length;j+=4096)str+=String.fromCharCode(...pix.subarray(j,j+4096));
 return [{msec:performance.now()-t,width,height,bytes:texture.mipmaps.reduce((q,v)=>q+v.data.byteLength,0),levels:texture.mipmaps.length,error:gl.getError()},btoa(str)]
}
async function verifyChannels(){
 const cv=document.createElement('canvas');cv.width=cv.height=512;
 const c=cv.getContext('2d');c.fillStyle='rgb(87,181,36)';c.fillRect(0,0,512,512);
 const img=await new T.TextureLoader().loadAsync(cv.toDataURL());
 let result=[];
 for(const f of [T.RedFormat,T.RGFormat]){
   let q=img.clone();q.format=f;un.tex.value=q;un.span.value.set(512,512);
   let gl=contextGL;renderer.render(scene,camera);
   let px=new Uint8Array(4);
   gl.readPixels(1,1,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);
   result.push([gl.getError(),Array.from(px)]);
 }
 return result;
}
</script>"""
 return codec.apply(s0)
if __name__=='__main__':
 content=build()
 with sync_playwright() as p:
  b=launch(p)
  for mode in (sys.argv[1:] or ('default','rgba','noworker','rgba-low-broken')):probe(content,mode,b)
  b.close()
