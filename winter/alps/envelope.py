"""沿外圈取多方向通行上界。只供绕球相机避免进山，步行和足迹不读这张表。"""
from pathlib import Path
import numpy as np,json
from scipy.ndimage import gaussian_filter
def camera(src):
 cfg=json.loads((src/'terrain.json').read_text())
 n,m=cfg['cols'],cfg['rows'];r0,r1=cfg['inner'],cfg['outer']
 y=np.fromfile(src/'spine.bin',dtype='<u2').reshape(m+1,n)/2048.-.5
 h=y.copy()
 # 下坡最大约 2.4:1。山口保留原来高度，左右两侧使用周期边界。
 for j in range(1,m+1):
  np.maximum(h[j],h[j-1]-2.4*(r1-r0)/m,out=h[j])
 for j in range(m-1,-1,-1):
  np.maximum(h[j],h[j+1]-2.4*(r1-r0)/m,out=h[j])
 for _ in range(48):
  h=np.maximum(h,np.maximum(np.roll(h,-1,1),np.roll(h,1,1))-.443)
 h=gaussian_filter(h,(1.83,1.43),mode=('nearest','wrap'))
 h=np.maximum(h+.584,y+.278)
 h=np.maximum(h,0.)
 h=gaussian_filter(h,(.91,.66),mode=('nearest','wrap'))
 # 每四个水平方向取一个上界。网格的每条棱由左右邻域的较高者保护。
 h=np.maximum.reduce([np.roll(h,i,1)[:,::4] for i in range(-3,4)])
 print('镜头上界首尾',h[0].max(),h[-1].max())
 (src/'eye.bin').write_bytes(np.minimum(255,np.ceil(h*10)).astype('u1').tobytes())
if __name__=='__main__':camera(Path(__file__).resolve().parents[1]/'assets/alps')
