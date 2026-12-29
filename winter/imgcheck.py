"""比较重复拍摄的相同相机。不对渲染图进行重采样。"""
from pathlib import Path
import sys,json,numpy as np
from PIL import Image
def entries(p):
 if (p/'frames.json').exists():return {i:v['stats']['triangles'] for i,v in enumerate(json.loads((p/'frames.json').read_text()))}
 if p.with_suffix('.log').exists():
  return {int(v[0]):int(v[2]) for v in [row.split() for row in p.with_suffix('.log').read_text().splitlines()] if len(v)>=4 and v[0].isnumeric()}
 return {}
def differences(a,b):
 assert a.shape==b.shape
 d=np.abs(a.astype('float32')-b)
 u,v=np.percentile(d,[99,99.9])
 y0,x0,_=np.unravel_index(d.argmax(),d.shape)
 return np.round([d.mean(),u,v,d.max(),np.mean(d>6)*100,np.mean(d>24)*100],3),int(x0),int(y0)
def compare(p,q):
 left,right=entries(p),entries(q)
 print('画面   面数(千)      平均Δ  p99  p99.9  峰值   >6% >24%  最大差位置')
 for index,a in enumerate(sorted(p.glob('[0-9]*.jpg'))):
  b=q/a.name
  if not b.exists():continue
  d,x,y=differences(np.asarray(Image.open(a)),np.asarray(Image.open(b)))
  k=int(a.stem)
  print(f"{k:03} {left.get(k,0)/1000:5.0f} →{right.get(k,0)/1000:5.0f}",*d,f"({x},{y})")
if __name__=='__main__':compare(*map(Path,sys.argv[1:3]))
