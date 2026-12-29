"""python scan.py reel > frames.json。只测量原图，不对取证画面作任何修饰。依赖 Pillow。"""
from PIL import Image,ImageStat,ImageChops
from pathlib import Path
import sys,json
stats={}
for folder in ('main','free'):
 prev=None;seq=[]
 for index,path in enumerate(sorted((Path(sys.argv[1])/folder).glob('[0-9][0-9][0-9][0-9].jpg'))):
  assert path.stem==f'{index:04d}'
  with Image.open(path) as im:
   a=im.convert('L').resize((176,99),Image.Resampling.BOX)
  s=ImageStat.Stat(a)
  change=ImageStat.Stat(ImageChops.difference(a,prev)).mean[0] if prev else 0.
  seq.append([index,*map(lambda v:round(v,3),[s.mean[0],s.stddev[0],change])])
  prev=a
 stats[folder]=seq
print(json.dumps(stats))
