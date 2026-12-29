"""雪夜山谷的离线建模，二分之一度以下的山脊从实际的地形剖面取样。
纬度、距离对应地形原稿，城市一侧和玻璃一侧按不同的函数把它压入球壳。"""
from valley import *
from runoff import terrain
import zlib,struct,json
from scipy.ndimage import maximum_filter,uniform_filter
W,H=3072,224
sectors=32
r0=35.81
r1=51.13
mode=('nearest','wrap')
def smooth(t):
 t=np.clip(t,0,1)
 return t*t*(3-2*t)
def blur(t,sy,sx=None):
 return gaussian_filter(t,(sy,sx or sy),mode=mode)
def png(path,rgba):
 h,w,c=rgba.shape
 def chunk(name,body):
  return struct.pack('>I',len(body))+name+body+struct.pack('>I',zlib.crc32(name+body))
 b=bytearray()
 for row in rgba:
  # left 差分，用于无损传输多通道数据，完全不含颜色空间转换。
  b.append(1)
  b.extend(np.diff(row,axis=0,prepend=np.zeros((1,c),dtype='u1')).tobytes())
 head=struct.pack('>IIBBBBB',w,h,8,6 if c==4 else 2,0,0,0)
 path.write_bytes(b'\x89PNG\x0d\x0a\x1a\x0a'+chunk(b'IHDR',head)+chunk(b'IDAT',zlib.compress(bytes(b),7))+chunk(b'IEND',b''))
def domain():
 a=np.linspace(0,np.pi*2,W,endpoint=False,dtype=np.float32)[None,:]
 u=np.linspace(0,1,H+1,dtype=np.float32)[:,None]
 dist=PchipInterpolator([0.,.09,.24,.421,.71,.905,1.],[0.,450.,1530.,3480.,7480.,12110.,14370.])(u).astype(np.float32)
 return a,u,dist
def sample(src,path):
 terrain=load(src)
 a,u,d=domain()
 # 将谷口转至车站入口，再向西轻弯，使主峰与钟楼各自留有可读的轮廓。
 az=a-.2641+.034*np.sin(u*6.13+.36)
 data=local(terrain,np.sin(az)*d,np.cos(az)*d)
 # 点采样传递到 1/8 米。原始高度采样间隔约 21 至 31 米。
 data=np.rint(8.*data).astype('<u2')
 path.write_bytes(zlib.compress(data.tobytes(),9))
 print('terrain',data.shape,data.min()/8,data.max()/8,path.stat().st_size,flush=True)
def shadows(x,z,y,sun=(-.28114,.38658,-.87859)):
 # 从每块岩面向月亮取样，分辨近处雪棱和沿斜坡往下投射的山影。
 sx,sy,sz=sun
 out=np.full_like(y,-1.0)
 for t in np.geomspace(.152,34.,51):
  px,pz=x+t*sx,z+t*sz
  ra=np.hypot(px,pz)
  i=np.arctan2(px,pz)*(W/(math.pi*2))
  j=(ra-r0)*(H/(r1-r0))
  j=np.clip(j,0,H)
  level=map_coordinates(y,(j,i),order=1,mode='grid-wrap')
  slope=(level-y-.057)/t-sy
  np.maximum(out,slope,out=out)
 return 1.-smooth((out+.065)/.153)
def generate(src,out):
 out.mkdir(exist_ok=True,parents=True)
 path=out/'relief.dat'
 if src:sample(src,path)
 data=np.frombuffer(zlib.decompress(path.read_bytes()),dtype='<u2').reshape(H+1,W).astype(np.float32)/8.
 a,u,dist=domain();r=r0+(r1-r0)*u
 ca,sa=np.cos(a),np.sin(a)
 x=r*sa;z=r*ca
 physical=blur(data,.34,.55)
 mass=np.maximum(.0,physical-778.+.041*np.minimum(dist,2900.))
 edge=smooth((1.-u)/(.179+.033*np.sin(a*7.+.63)+.061*np.cos(a*4.-.387)))
 # 车站前方保留低谷。剖面沿极角连续，不从外侧叠上一个圆筒。
 grade=.00578-.00114*smooth((dist-7680.)/5660.)
 y=mass*grade*(.62+.38*smooth(u/.39))*(.93+.092*np.sin(a*5.-.74+u*.33))
 y+=smooth(u/.27)*(1.-smooth(u/.66))*(.39+.265*np.sin(a*7.+u*4.1)+.17*np.cos(a*11.-u*7.))
 fringe=.67+.33*smooth((.65-ca)/.5)
 y*=fringe
 # 低矮的冰碛一侧仅有缓坡。河谷之外的层叠山肩不均匀地露出。
 span=smooth(.47+.26*np.sin(3.*a-1.216)+.245*np.cos(5.*a+1.467)+.152*np.sin(8.*a-.37))
 y*=1.-.512*(1.-span)*(1.-smooth((u-.269)/.35))
 openValley=smooth((np.abs(x)-4.56)/10.48)
 # 支柱外至少有一米未受山坡影响。最高点与安全包络共同受球壳约束。
 y*=1.-(1.-openValley)*smooth((ca-.14)/.63)
 seal=smooth(u/.124)*edge
 y=np.minimum(16.+np.sqrt(54.05**2-r*r),y)*seal-.127
 y,runoff=terrain(y,r,u,edge,smooth(u/.251)*edge)
 # 主要形体好辨的第三层次。降到半采样网格前把峰尖写入邻域，保留角向极值。
 bed=blur(y,.632,.671)
 bed+=.161*(maximum_filter(y,(3,3),mode=mode)-bed)
 grid=bed[::2,::2]
 raw=np.rint((grid+.5)*2048).astype('<u2')
 assert (np.abs(grid-raw/2048+.5)<.0003).all(),(grid.min(),grid.max())
 (out/'spine.bin').write_bytes(raw.tobytes())
 print('峰高',round(float(y.max()),2),'峰方位',np.unravel_index(y.argmax(),y.shape)[1]*360/W,'开口最大高度',round(float(y[(z>35)&(np.abs(x)<=4.21)].max()),3),flush=True)
 # 求对比真实坡度与经微缩变形后的斜率，分清背风积雪、粗糙露岩和细沟。
 def slope(f,s,t):
  return (np.roll(f,-1,axis=1)-np.roll(f,1,axis=1))*(.5/s),np.gradient(f,axis=0)/t
 dx,dz=slope(physical,np.maximum(20.,dist*(math.tau/W)),np.gradient(dist,axis=0))
 real=np.hypot(dx,dz)
 da,dr=slope(y,r*(math.tau/W),(r1-r0)/H)
 norm=np.sqrt(1.+da*da+dr*dr)
 nx=(-da*ca-dr*sa)/norm;nz=(da*sa-dr*ca)/norm
 light=np.clip(-.28114*nx+.38658/norm-.87859*nz,.0,1.)
 direct=shadows(x,z,bed)
 concave=blur(y,1.88)-y
 deep=blur(y,9.36)-y
 peaks=y-blur(y,2.53,2.91)
 wind=nx*.63+nz*.735
 cover=.523+.251*smooth((data-1431.)/2018.)+.044*wind
 ridge=smooth((peaks-.037)*4.36)
 steep=real+.098*np.maximum(.0,norm-1.39)
 snow=1.-smooth((steep-cover-.39*concave+.144*wind-.203*ridge+.23)/.537)
 sparse=smooth((data-1893.)/824.)
 snow=np.maximum(snow,.079*(1.-smooth((real-1.)/.61)))
 snow+=.39*ridge*(1.-snow)
 snow=np.clip(.048+.782*snow+.387*runoff-.32*smooth((peaks-.07)*3.2),.0,1.)
 shadow=np.clip(np.exp(-np.maximum(.0,1.033*deep+.74*concave)),.24,1.)
 ambient=np.clip(shadow*(.714+.303/norm)+.112*peaks,.168,1.)
 # 贴图不直接带最终颜色。R 日照可见率，G 积雪覆盖，B 天空开敞度，A 积雪上方的气层。
 height=smooth((data-1657.)/2058.)*.651+u*.296+.046
 packed=np.stack([(.28+.711*light)*direct,snow,ambient,height],axis=2)
 png(out/'aspect.png',np.rint(np.clip(packed,0,1)*253+1).astype('u1'))
 info=dict(rows=H//2,cols=W//2,segments=sectors,inner=r0,outer=r1,texHeight=H+1,texWidth=W)
 (out/'terrain.json').write_text(json.dumps(info,separators=(',',':')))
 for name,t in [('direct',direct),('snow',snow),('ambient',ambient),('y',y)]:
  print(name,np.round(np.percentile(t,[1,10,50,85,99]),3),flush=True)
if __name__=='__main__':
 generate(sys.argv[1] if len(sys.argv)>1 else '',Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'assets/alps')
