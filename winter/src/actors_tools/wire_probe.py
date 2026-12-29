"""独立检查细绳在亚像素移动时的变化。Linux，Mesa EGL 与 GLES3，NumPy 与 Pillow。
python wire_probe.py /tmp/线条
python wire_probe.py /tmp/线条 --hard
运行在无窗口的离屏缓冲区，不启动游戏或浏览器。"""
from pathlib import Path
import argparse,subprocess,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from actors_verify import fixture
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('folder',type=Path)
parser.add_argument('--hard',action='store_true',help='相同姿态与管线，关闭亚像素覆盖')
args=parser.parse_args()
args.folder.mkdir(parents=True,exist_ok=True)
import ctypes as C,os,re
os.environ.update({"EGL_PLATFORM":"surfaceless","LIBGL_ALWAYS_SOFTWARE":"1","LP_NUM_THREADS":"1"})
I,V,L,F,P,B=C.c_int,C.c_void_p,C.c_char_p,C.c_float,C.POINTER,C.c_uint
egl=C.CDLL('libEGL.so.1');gl=C.CDLL('libGL.so.1')
def f(lib,name,out,*args):
 fn=getattr(lib,name);fn.restype=out;fn.argtypes=args;return fn
d=f(egl,'eglGetDisplay',V,V)(None)
a,b=I(),I()
assert f(egl,'eglInitialize',I,V,P(I),P(I))(d,C.byref(a),C.byref(b))
assert f(egl,'eglBindAPI',I,B)(0x30A0)
options=(I*5)(0x3033,1,0x3040,0x40,0x3038);cfg,n=V(),I()
assert f(egl,'eglChooseConfig',I,V,P(I),P(V),I,P(I))(d,options,C.byref(cfg),1,C.byref(n)) and n.value>=1
ctx=f(egl,'eglCreateContext',V,V,V,V,P(I))(d,cfg,None,(I*3)(0x3098,3,0x3038))
assert ctx
assert f(egl,'eglMakeCurrent',I,V,V,V,V)(d,None,None,ctx)
print(f(gl,'glGetString',L,B)(0x1f02))
src=(D.parent/'actors_lines.js').read_text()
if args.hard:
 src=src.replace("radius+.693","radius").replace("min(span,2.*halfWidth)","1.")
prog=f(gl,'glCreateProgram',B)()
header='#version 300 es\nprecision highp float;\nprecision highp int;\n'
for stage,name in [(0x8b31,'vertex'),(0x8b30,'fragment')]:
 shader=f(gl,'glCreateShader',B,B)(stage)
 text=src.split(name+'Shader:`')[1].split('`')[0]
 text=re.sub(r'#include <[^>]*>','',text)
 if name=='vertex':
  text=header+'#define varying out\n#define attribute in\nin vec3 position,normal;in vec2 uv;uniform mat4 modelViewMatrix,projectionMatrix;uniform mat3 normalMatrix;\n'+text
 else:text=header+'#define varying in\nout vec4 finalColour;\n#define gl_FragColor finalColour\n'+text
 code=L(text.encode())
 f(gl,'glShaderSource',None,B,I,P(L),P(I))(shader,1,C.byref(code),None)
 f(gl,'glCompileShader',None,B)(shader)
 buf=C.create_string_buffer(4096)
 f(gl,'glGetShaderInfoLog',None,B,I,P(I),L)(shader,4096,None,buf)
 print(name,buf.value.decode())
 f(gl,'glAttachShader',None,B,B)(prog,shader)
f(gl,'glLinkProgram',None,B)(prog)
f(gl,'glGetProgramInfoLog',None,B,I,P(I),L)(prog,4096,None,buf)
print(buf.value.decode())
f(gl,'glGetProgramiv',None,B,B,P(I))(prog,0x8b82,C.byref(n));assert n.value
import numpy as np,json,base64,sys
from PIL import Image
code='\n'.join(fixture())+(D/'wire_probe.js').read_text()
src=json.loads(subprocess.check_output(['node','-'],input=code,text=True,timeout=120))
width,height=640,416
fb=B();tex=B()
f(gl,'glGenFramebuffers',None,I,P(B))(1,C.byref(fb))
f(gl,'glBindFramebuffer',None,B,B)(0x8d40,fb)
f(gl,'glGenTextures',None,I,P(B))(1,C.byref(tex))
f(gl,'glBindTexture',None,B,B)(0xde1,tex)
f(gl,'glTexImage2D',None,B,I,I,I,I,I,B,B,V)(0xde1,0,0x8058,width,height,0,0x1908,0x1401,None)
f(gl,'glFramebufferTexture2D',None,B,B,B,B,I)(0x8d40,0x8ce0,0xde1,tex,0)
assert f(gl,'glCheckFramebufferStatus',B,B)(0x8d40)==0x8cd5
f(gl,'glViewport',None,I,I,I,I)(0,0,width,height)
f(gl,'glUseProgram',None,B)(prog)
uniform=lambda key:f(gl,'glGetUniformLocation',I,B,L)(prog,key.encode())
f(gl,'glUniform1f',None,I,F)(uniform('halfViewport'),height/2)
def buffer(target,encoded):
 array=base64.b64decode(encoded)
 obj=B()
 f(gl,'glGenBuffers',None,I,P(B))(1,C.byref(obj))
 f(gl,'glBindBuffer',None,B,B)(target,obj)
 f(gl,'glBufferData',None,B,C.c_ssize_t,V,B)(target,len(array),C.cast(L(array),V),0x88e4)
 return len(array)
for key,(size,data) in src["maps"].items():
 loc=f(gl,'glGetAttribLocation',I,B,L)(prog,key.encode())
 if loc<0: continue
 buffer(0x8892,data)
 f(gl,'glVertexAttribPointer',None,B,I,B,I,I,V)(loc,size,0x1406,0,0,None)
 f(gl,'glEnableVertexAttribArray',None,B)(loc)
count=buffer(0x8893,src["index"])//2
f(gl,'glEnable',None,B)(0x0b44)
f(gl,'glEnable',None,B)(0x0be2)
f(gl,'glBlendFunc',None,B,B)(0x302,0x303)
def frame(angle,cam,normal,off=0.):
 f(gl,'glClearColor',None,F,F,F,F)(.55,.633,.744,1.)
 f(gl,'glClear',None,B)(0x4000)
 for name,array in zip(['modelViewMatrix','projectionMatrix','normalMatrix'],[angle,cam,normal]):
  n=3 if len(array)==9 else 4
  if name=='projectionMatrix':
   array=list(array);array[9]+=off*2/height
  f(gl,'glUniformMatrix%d' % n+'fv',None,I,I,I,P(F))(uniform(name),1,0,(F*(n*n))(*array))
 f(gl,'glDrawElements',None,B,I,B,V)(4,count,0x1403,None)
 pixels=np.zeros((height,width,4),dtype=np.uint8)
 f(gl,'glReadPixels',None,I,I,I,I,B,B,V)(0,0,width,height,0x1908,0x1401,pixels.ctypes.data)
 assert not f(gl,'glGetError',B)()
 return pixels[::-1,:,:3].copy()
lines=[]
for j,s in enumerate(src['snapshots']):
 im=frame(*s)
 frames=np.stack([frame(*s,v) for v in np.linspace(0.,1.,13)])
 mass=(frames[0,0,0].astype(float)-frames).mean(axis=3).sum(axis=(1,2))
 assert mass.min()>1.,'线条没有提交'
 print([10,18,31,55][j],'米，亮度差总量的极差/均值',round(100*np.ptp(mass)/mass.mean(),3),'%')
 lines.append(im[160:262])
Image.fromarray(np.vstack(lines)).save(args.folder/('hard.png' if args.hard else 'cover.png'))
