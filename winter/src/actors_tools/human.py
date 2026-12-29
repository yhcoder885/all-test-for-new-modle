import numpy as np, json,io, zipfile
from pathlib import Path as P
def parse(fp):
 v=[];vt=[];faces={};name='no-name'
 for line in fp:
  words=line.strip().split()
  if not words:continue
  k=words[0]
  if k=='v':v.append(tuple(map(float,words[1:4])))
  elif k=='vt':vt.append(tuple(map(float,words[1:3])))
  elif k=='g':name=words[1]
  elif k=='f':
   f=[(int(s[0])-1,(int(s[1])-1 if len(s)>1 and s[1] else -1)) for s in (p.split('/') for p in words[1:])]
   if len(f)==4: faces.setdefault(name,[]).extend([(f[0],f[1],f[2]), (f[2],f[3],f[0])])
   else:faces.setdefault(name,[]).append(f)
 return np.array(v),np.array(vt),{name:np.array(f) for name,f in faces.items()}
B,T,G=parse(open('base.obj'))
def joint(name,b=B):return b[np.unique(G['joint-'+name][:,:,0])].mean(0)
def target(name):
 raw=np.loadtxt('targets/'+name+'.target')
 res=np.zeros_like(B)
 res[raw[:,0].astype(int)]=raw[:,1:]
 return res
W=json.load(open('targets/default_weights.mhw'))['weights']
def weights(name):
 a=np.zeros(len(B));w=np.array(W[name]);a[w[:,0].astype(int)]=w[:,1];return a
from PIL import Image
z=zipfile.ZipFile('system.zip')
def assetpath(kind,pattern='.png'):
 return sorted([p for p in z.namelist() if p.startswith(kind+'/') and p.endswith(pattern)])
def readasset(kind):
 f=assetpath(kind,'.obj')[0]
 v,t,g=parse(io.StringIO(z.read(f).decode()))
 f=assetpath(kind,'.mhclo')[0]
 head,text=z.read(f).decode().split('\nverts 0')
 scale=[]
 for axis in 'xyz':scale.append(list(map(float,head.split(axis+'_scale ')[1].splitlines()[0].split()[:3])))
 rows=[row.split() for row in text.strip().splitlines() if row and row[0].strip() in '0123456789' and row.split() and row.split()[0].isdigit()]
 mapping=np.array([[float(j) for j in row] if len(row)>1 else [float(row[0]),0,0,1,0,0,0,0,0] for row in rows[:len(v)]])
 return v,t,np.concatenate(list(g.values())),mapping,np.array(scale)
def fit(asset,b=B):
 _,_,_,map0,scale=asset
 scales=np.abs((b[scale[:,0].astype(int)]-b[scale[:,1].astype(int)]).diagonal())/scale[:,2]
 if map0.shape[1]==1:return b[map0[:,0].astype(int)]
 tri=b[map0[:,:3].astype(int)]
 return np.einsum('ijk,ij->ik',tri,map0[:,3:6])+map0[:,6:]*scales
