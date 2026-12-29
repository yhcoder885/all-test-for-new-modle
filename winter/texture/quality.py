"""检查原始扫描和离线编码版本的方向、数值误差及切线法线夹角。不写入图像。"""
from transcode import *
import io,numpy as np
from PIL import Image
def assess(tool,folder):
 for name,src in maps():
  f=folder/(name+'.ktx2')
  if not f.is_file():continue
  with tempfile.TemporaryDirectory() as scratch:
   decoded=Path(scratch)/'decoded.png'
   subprocess.run([tool,'extract','--transcode','rgb8',f,decoded],check=True)
   a=np.asarray(Image.open(io.BytesIO(src)).convert('RGB'),dtype=np.float32)
   b=np.asarray(Image.open(decoded).convert('RGB'),dtype=np.float32)
  same=(a-b)
  flipped=a-b[::-1]
  assert np.mean(flipped**2)<np.mean(same**2),(name,'贴图原点')
  diff=np.abs(flipped)
  msg='%s / %4.1f%% / PSNR %.2f dB / P99 %.1f'%(name,100.*f.stat().st_size/len(src),10*np.log10(255.**2/np.mean(diff*diff)),np.percentile(diff,99))
  if 'nor' in name:
   def vec3(x):
    x=(x-127.5)/127.5
    return x/np.maximum(np.linalg.norm(x,axis=2,keepdims=True),.0001)
   angle=np.degrees(np.arccos(np.clip((vec3(a)*vec3(b[::-1])).sum(2),-1.,1.)))
   msg+=' / 角度均值 %.3f° P99 %.3f°'%(np.mean(angle),np.percentile(angle,99))
  print(msg,flush=True)
if __name__=='__main__':assess(sys.argv[1],Path(sys.argv[2]))
