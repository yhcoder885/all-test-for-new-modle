"""在周期相接的大地形上按误差给山脊和转折保留细节，内外两圈边保留实际间距。
运行中维持同一网格，正片、自由视角及倒影没有山体换模。"""
import numpy as np
from scipy.spatial import Delaunay
from scipy.ndimage import maximum_filter
import json,sys,struct
from pathlib import Path
def sectors(src,err=.080):
 info=json.loads((src/'terrain.json').read_text())
 nx=info['cols'];ny=info['rows'];pieces=info['segments']
 h=np.fromfile(src/'spine.bin',dtype='<u2').astype('float32').reshape(ny+1,nx)/2048.-.5
 e=nx//pieces
 v,u=np.meshgrid(np.arange(ny+1),np.arange(e+1),indexing='ij')
 uv=np.stack([u.ravel()*1.34,v.ravel()],axis=1)
 base=((v%5==0)&(u%4==0))|(u==0)|(u==e)|(((v==0)|(v==ny))&(u%2==0))
 base[[0,ny],:]=True
 worst=0;points=0;triangles=0
 blob=bytearray()
 for i in range(pieces):
  col=i*e
  sel=base.ravel().copy()
  y=h[v,(u+col)%nx].ravel()
  for step in range(21):
   ids=np.flatnonzero(sel)
   tri=Delaunay(uv[ids])
   where=np.flatnonzero(~sel)
   cell=tri.find_simplex(uv[where])
   assert not np.any(cell<0)
   transform=tri.transform[cell]
   w=np.einsum('bai,bi->ba',transform[:,:2,:],uv[where]-transform[:,2,:])
   corners=y[ids[tri.simplices[cell]]]
   delta=np.sum(corners[:,:2]*w,axis=1)+corners[:,2]*(1.-w.sum(axis=1))
   dist=np.abs(delta-y[where])
   # 保峰尖。按高度误差及可见棱所在的位置作选择，第一轮只加局部极大点。
   if dist.max()<err or step==20:break
   var=np.zeros_like(y)
   var[where]=dist
   if step<4:
    b=var.reshape(u.shape)
    peaks=maximum_filter(b,3).ravel()
    sel|=(var>err)&(var>=peaks*(1.-.117*step))
   else:sel|=var>err
  # Delaunay 逆时针三角形定义在 (极角,半径) 平面中，三维 y 朝上时要倒置。
  ind=tri.simplices[:,::-1].copy()
  pos=np.stack([u.ravel()[ids],v.ravel()[ids]],axis=1)
  assert pos.max()<256 and len(ids)<65535
  blob+=struct.pack('<HH',len(ids),len(ind))
  blob+=pos.astype('u1').tobytes()+ind.astype('<u2').tobytes()
  worst=max(worst,dist.max());points+=len(ids);triangles+=len(ind)
 (src/'range.bin').write_bytes(blob)
 print('保留顶点',points,'三角形',triangles,'三角形保留率',triangles/(ny*nx*2),'最大高度误差(m)',round(float(worst),4),flush=True)
if __name__=='__main__':
 sectors(Path(__file__).resolve().parents[1]/'assets/alps',float(sys.argv[1]) if len(sys.argv)>1 else .080)
