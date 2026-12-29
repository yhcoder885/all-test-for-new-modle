"""将伯尔尼阿尔卑斯山的高程剖面转成一片原创的碗状山谷。输入经度 7 至 9、纬度 46 至 47 的 COP-DEM-GLO-30-F 两幅瓦片。
原版下载与授权见本目录说明，坐标是地理经纬度的 PixelIsPoint。输出只用于艺术创作，不用于测绘。
"""
from pathlib import Path
import hashlib,sys,math
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter1d, minimum_filter
from scipy.interpolate import PchipInterpolator
ROOT=Path(__file__).resolve().parents[1]
HASHES=['426e3d1492d94e4f23d444843f852ff5be675da5c4c14e661b5642006864047d','47769664394ee1ff3b51f5c1b43a3441d7f7bce8d086d0ed2f3a892b895fae3e']
def load(src):
 maps=[]
 for j,digest in enumerate(HASHES):
  f=Path(src)/('E%03d.tif'%(j+7))
  if digest!=hashlib.sha256(f.read_bytes()).hexdigest():raise ValueError('源数据与已知版本不一致 '+f.name)
  image=Image.open(f)
  assert image.size==(3600,3600) and image.mode=='F'
  assert tuple(image.tag_v2[33922])==(0.,0.,0.,float(j+7),47.,0.)
  maps.append(np.asarray(image))
 return np.concatenate(maps,axis=1)
def local(heights,x,z,center=(7.90961,46.59338)):
 lon,lat=center
 longitude=lon+x/(111319.5*math.cos(math.radians(lat)))
 latitude=lat+z/111158.32
 u=(longitude-7)*3600
 v=(47-latitude)*3600
 if np.min(u)<0 or np.max(u)>7199 or np.min(v)<0 or np.max(v)>3599:raise ValueError('超出高程数据边界')
 return map_coordinates(heights,(v,u),order=1)
def plot(src):
 heights=load(src)
 a=np.deg2rad(np.arange(0,360,1))[:,None]
 d=np.arange(0,15510,45)[None,:]
 h=local(heights,np.sin(a)*d,np.cos(a)*d)
 print('北向起，每15度。海拔/m，中心',h[0,0])
 for i in range(0,360,15):
  v=h[i];arg=np.argmax(v);el=np.arctan((v-850)/(d[0]+2400))
  print('%3d'%i,' '.join('%4d'%v[int(k*1000/45)] for k in (1,2,4,6,8,10,12)),'高点',round(d[0,arg]*.001,1),round(v.max()),'最佳',round(d[0,el.argmax()]*.001,1),round(np.degrees(el.max()),1))
if __name__=='__main__':plot(sys.argv[1])
