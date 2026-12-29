import numpy as np, json,sys
from pathlib import Path
from PIL import Image
root=Path(sys.argv[1]);f0=Path(sys.argv[2]);f1=Path(sys.argv[3])
def table(path):
 a=json.loads((path/'frames.json').read_text())
 return {x['code']:x for x in a}
a,b=table(root/f0),table(root/f1)
print('画面            原耗时→实测ms    面(k)原→实测      调用次    平均色差  P99  差异>16/255')
for i,(k,x) in enumerate(a.items()):
 if k not in b:continue
 y=b[k]
 p=np.asarray(Image.open(root/f0/('%03d.jpg'%i))).astype('f')
 q=np.asarray(Image.open(root/f1/('%03d.jpg'%list(b).index(k)))).astype('f')
 d=np.abs(p-q).mean(2)
 print('%-13s %4d→%4d    %5d→%5d   %3d→%3d   %.3f    %2d   %.2f%%'%(k[:13],x['ms'],y['ms'],x['stats']['triangles']/1000,y['stats']['triangles']/1000,x['stats']['calls'],y['stats']['calls'],d.mean(),np.percentile(d,99),100*(d>16).mean()))
