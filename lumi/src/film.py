"""Reproducible motion and inspection prints. All frames are rasterized from
the actual evaluated Blender meshes, never substituted from the drawings."""
import os,bpy,time,subprocess,json,numpy as np,math
from pathlib import Path
root=Path(__file__).resolve().parents[1];os.environ.pop('SHOTS',None)
exec((root/'src/draw.py').read_text())
kind=os.getenv('KIND','orbit')
ss=int(os.getenv('SS','3'));n=int(os.getenv('SIZE','912'))
dest=base/'cache'
dest.mkdir(exist_ok=True)
def aim(yaw,tilt):
 # Fixed horizontal orbit centre. Compensate the projected height of
 # the tail with one continuous function of pitch. Never re-pose parts.
 return 374.-155.*math.sin(math.radians(tilt))**2,76.*math.sin(math.radians(yaw))
def make_film():
 log=time.perf_counter()
 stamps=[]
 if kind=='light':
  count=288
  # One group on the original level circle plus four full tilt rings.
  for j,(number,pitch,phase) in enumerate([(144,2,0),(36,26,0),(36,-20,5),(36,55,15),(36,-53,15)]):
   for i in range(number):
    a=(i*360./number+phase)%360.
    z,x=aim(a,pitch)
    # draw.py rotates about world Y=0. Convert the Y=76 turntable pivot
    # to an equivalent vertical lens shift at the tilted cameras.
    z+=76.*math.cos(math.radians(a))*math.tan(math.radians(pitch))
    stamps.append((a,pitch,z,926,n,ss,x,1))
  # The four camera shortcuts match the recording exactly, including 277.5 deg.
  (dest/'angles.json').write_text(json.dumps([[row[0],row[1]] for row in stamps]))
  proc=subprocess.Popen(['python3',str(base/'src'/'storeviews.py'),str(n),str(count)],stdin=subprocess.PIPE)
 else:
  if kind in ('demo','expression','gesture','motion'):
   start=int(os.getenv('FIRST','1'));stop=int(os.getenv('LAST','336'))
   for f in range(start,stop+1):
    if kind in ('motion','demo'):stamps.append((0.,0,375,823,n,ss,0,f))
    if kind=='expression':stamps.append((0.,.0,487.,431.,n,ss,0,f))
    if kind=='gesture':stamps.append((-48.,3.,408.,786,n,ss,-11.,f))
  elif kind=='orbit':
   # 18 s: stationary A face for three complete sweeps, followed by a
   # deliberate return from the recorded low-angle view to the front.
   for i in range(432):
    f=i/432;a=f*1080
    if f<.33334:p=2.
    elif f<.66667:p=2.+37.*math.sin((f-1/3)*3*math.pi)**2
    else:p=2.-55.*math.sin((f-2/3)*3*math.pi)**2
    z,x=aim(a,p)
    stamps.append((a,p,z,922,n,ss,x,1))
  elif kind=='study':
   # Camera and actor move together in this separate supplementary take.
   # A full sweep of the idle loop, followed by a continuous dolly towards
   # the raised hand. End at the opening camera to allow repeated viewing.
   def ease(t):
    t=min(1.,max(0.,t))
    return t*t*(3.-2.*t)
   for i in range(336):
    if i<168:
     t=i/168.;a=-24+360*(t-.58*math.sin(t*2*math.pi)/(2*math.pi))
     p=4.+9*math.sin(t*2*math.pi)
     z,x=aim(a,p)
     scale=913.
    else:
     t=(i-168)/168.
     u=ease(t/.37)*(1.-ease((t-.68)/.32))
     a=-24.+36.*math.sin(t*math.pi)**2
     p=4.-7.*math.sin(t*math.pi)**2
     z,x=aim(a,p)
     scale=913.-413.*u
     z+=(464.-z)*u
     x+=(-19.-x)*u
    stamps.append((a,p,z,scale,n,ss,x,i+1))
  elif kind=='orbit-full':
   for i in range(576):
    f=i/576;a=f*720
    stamps.append((a,6+13*math.sin(f*math.pi*4),374,914,n,ss,32*math.sin(math.radians(a)),i%336+1))
  else:raise ValueError(kind)
  proc=subprocess.Popen(['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-s',f'{n}x{n}','-pix_fmt','rgb24','-framerate','24','-i','pipe:0','-filter_threads','1','-vf','scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1','-c:v','libx264','-crf','15','-preset','fast','-tune','animation','-movflags','+faststart',str(dest/(kind+'.mp4'))],stdin=subprocess.PIPE)
 last=None
 for i,p in enumerate(stamps):
  a0,p0,z,scale,size,sup,x,f=p
  out=frame(a0,p0,z,scale,size,sup,x,f if f!=last else None)
  last=f
  proc.stdin.write(memoryview(out))
  if i%24==0:print(kind,i,len(stamps),'elapsed',round(time.perf_counter()-log,2),flush=True)
 proc.stdin.close();assert proc.wait()==0
 print('done',kind,len(stamps),round(time.perf_counter()-log,2),flush=True)
make_film()
