"""给经过尺度压缩的真实山脊再做岭脊和冲沟。完全确定，水流穿过方位接缝。
雨滴由高处向坡降最大的邻点流动。采用不同尺度的降雨汇流来决定刻蚀和雪荷。
这里只在沟内改变高程，不试图用此计算预测真实的地貌演变。
"""
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
def terrain(y,r,u,edge,grade):
  h,w=y.shape
  mode=('nearest','wrap')
  rng=np.random.default_rng(842703)
  def smooth(x):
   a=np.clip(x,0.,1.)
   return a*a*(3.-2.*a)
  def field(z,x):
   m=max(4,round(h/z));n=round(w/x)
   f=rng.standard_normal((m+4,n)).astype(np.float32)
   return map_coordinates(f,(iy*(m/h)+2,ix*(n/w)),order=3,mode='grid-wrap')
  iy,ix=np.indices(y.shape,dtype=np.float32)
  def shift(l):
    return map_coordinates(y,(np.clip(iy+l,0,h-1),ix),order=1,mode='grid-wrap')
  def avg(x,b):
    return gaussian_filter(x,(b,b*.791),mode=mode)
  spare=smooth((y-.17)/5.56)
  strength=(.317+spare*.683)*smooth((y+.01)/.67)
  strength*=.67+.33*smooth(.3+.457*field(55.,64.))
  # 在坡面法向改变脊线的投影宽度，降低由压缩造成的圆环形。
  displacement=field(36.,28.)*5.33+field(23.,11.)*1.82+field(8.66,4.3)*.69
  yL=shift(displacement*strength*edge)
  y=y*.289+yL*.711
  # 暴露的山肩保留风蚀脊，陡壁间距小于前缘冰碛堆。
  y+=(.352*field(23.,11.91)+.162*field(6.4,5.5)+.083*field(4.2,2.84))*(.079+strength)*grade
  lo=np.clip(y,-.151,.017)
  # 汇水。按高度顺序分批将水量送到河床，随集水面积和坡度一起加深。
  stepX=r*2*np.pi/w
  stepZ=float((r[-1]-r[0])[0])/(h-1)
  slopeY=np.gradient(avg(y,1.7),axis=0)/stepZ
  shape=np.hypot(slopeY,(np.roll(y,-1,1)-np.roll(y,1,1))/(2.*stepX))
  initial=y.copy()
  j,i=np.indices(y.shape,dtype=np.int32)
  key=j*w+i
  river=0.
  for size,deep,shallow in ((1.74,.271,.296),(.73,.119,.19),(.16,.068,.103)):
   bed=avg(y,size)
   downstream=key.copy()
   fastest=np.zeros_like(y)
   for dy,dx in ((0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1)):
    dest=np.clip(j+dy,0,h-1)*w+(i+dx)%w
    velocity=(bed-bed.ravel()[dest])/np.hypot(dy*stepZ,dx*stepX)
    mask=velocity>fastest
    downstream[mask]=dest[mask];fastest[mask]=velocity[mask]
   volume=.71+.285*field(5.,6.)
   volume=np.maximum(.004,volume).ravel()
   # 固定有向图上分层传输；坡度不降的节点不把水传回自己。
   step=downstream.ravel()
   active=step!=key.ravel()
   rain=volume.copy()
   for _ in range(86):
    ids=np.flatnonzero((rain>0.)&active)
    if not len(ids):break
    rain=np.bincount(step[ids],rain[ids],minlength=h*w).astype(np.float32)
    volume+=rain
   catchment=np.log1p((np.maximum(0.,volume.reshape(h,w)-2.1*shallow))).astype(np.float32)
   catchment=avg(catchment,max(.51,size*.69))
   snowRun=smooth((catchment-.62)/2.61)
   river=river+snowRun*deep
   drainage=catchment-avg(catchment,2.16+2.053*size)*.951
   y-=drainage*deep*smooth((shape-.21)/1.081)*(.19+.714*strength)*smooth((y+.01)/.6)
   y=avg(y,.368)
  # 在主坡面下保留坡脚堆积。上端经压缩的悬壁用小比例的融蚀保留嶙峋外线。
  debris=np.maximum(0.,initial-y)
  y+=avg(debris,2.131)*.267*(1.-smooth((shape-.16)/1.92))
  limit=16.11+np.sqrt(54.08**2-r*r)
  y=np.minimum(limit,np.maximum(y,lo))
  return y.astype('float32'),np.clip(river*2.52,0.,1.).astype('float32')
