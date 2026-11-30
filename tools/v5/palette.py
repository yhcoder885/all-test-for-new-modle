"""Deterministic 2K texture authoring on AliceChan's original UVs and alpha masks."""
import json,struct,io,hashlib,math
from pathlib import Path
import numpy as np
from PIL import Image
D=Path.cwd();tex=D/'palette';tex.mkdir(exist_ok=True)
src=D/'inputs/Alice.Chan.Uniform.ver.1.0.2.vrm'
x=src.read_bytes();assert hashlib.sha256(x).hexdigest()=='f04f0585aa73d47843ffe1a3042e776d679e345a3d7301c349f4d81e641b19bd'
L=struct.unpack_from('<I',x,12)[0];j=json.loads(x[20:20+L]);b=x[28+L:]
def get(k):
 m=j['materials'][k];t=j['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
 z=j['bufferViews'][j['images'][t]['bufferView']];f=z.get('byteOffset',0)
 return Image.open(io.BytesIO(b[f:f+z['byteLength']])).convert('RGBA')
def color(h):return np.array([int(h[i:i+2],16) for i in (0,2,4)],np.float32)
def rgb(x):return np.uint8(np.clip(x+.5,0,255))
def ramp(value,stops):
 return np.stack([np.interp(value,[x for x,c in stops],[color(c)[d] for x,c in stops]) for d in range(3)],axis=-1)
def put(k,mode):
 im=get(k)
 if mode in ('iris','skin') and max(im.size)!=2048:
  q=2048/max(im.size); im=im.resize(tuple(round(a*q) for a in im.size),Image.Resampling.LANCZOS)
 a=np.array(im,dtype=np.float32);q=a[:,:,:3];h,w=a.shape[:2]
 yy,xx=np.ogrid[:h,:w]; y=yy/h;x=xx/w
 gray=(q@np.array([.213,.715,.072],np.float32))/255
 if mode=='iris':
  ramped=ramp(gray,[(0,'120C28'),(.18,'271641'),(.37,'472983'),(.57,'76539A'),(.73,'B078A0'),(.90,'FFCD76'),(1,'FFF1AD')])
  warm=np.clip((y-.45)/.29,0,1);warm=warm*warm*(3-2*warm)
  light=np.clip((gray-.30)/.48,0,1)
  ramped=ramped*(1-(warm*light)[...,None]*.67)+color('FFD65C')*(warm*light)[...,None]*.67
  q[:]=ramped
  for cx in (.25,.75):
   fx=(x-(cx-.042))/.016;fy=(y-.365)/.029
   star=np.clip((1-(np.abs(fx)**.72+np.abs(fy)**.72))*5,0,1)
   dots=np.clip(1-(((x-(cx+.034))/.009)**2+((y-.432)/.014)**2),0,1)**.55
   sp=np.maximum(star,dots)[...,None];q[:]=q*(1-sp)+color('FFFDFE')*sp
 elif mode=='skin':
  q[:]=.82*q+.18*color('FFF4EC')
  blush=(np.exp(-((x-.30)/.080)**2-((y-.665)/.046)**2)+np.exp(-((x-.69)/.080)**2-((y-.665)/.046)**2))*.13
  q[:]=q*(1-blush[...,None])+color('F4AA9D')*blush[...,None]
  # Follow the authored skin-atlas line: narrow, softly tapered colour, no shape change.
  smile=np.exp(-((x-.50)/.052)**4-((y-.758)/.0035)**2)*.19
  nose=np.exp(-((x-.501)/.0045)**2-((y-.661)/.008)**2)*.12
  q[:]=q*(1-smile[...,None])+color('9C585E')*smile[...,None]
  q[:]=q*(1-nose[...,None])+color('B98372')*nose[...,None]
 elif mode=='brow':q[:]=q*.11+color('6E6888')*.89
 elif mode=='lash':q[:]=q*.10+color('331B30')*.90
 else:
  tones=ramp(gray,[(.08,'847F9E'),(.28,'A29AB8'),(.52,'BEB6D5'),(.73,'DED8EF'),(.91,'EEE9F8'),(1,'FBF8FF')])
  strand=(q[:,:,0]-q[:,:,1])[...,None]
  q[:]=tones+strand*.045
  if k==15:
   ice=np.clip((y-.57)/.41,0,1)*.46
   q[:]=q*(1-ice[...,None])+color('BBD0F5')*ice[...,None]
 Image.fromarray(rgb(a),'RGBA').save(tex/f'{k:02}.png',optimize=True)
for k,tag in [(1,'iris'),(3,'skin'),(5,'brow'),(6,'lash'),(7,'lash'),(9,'hair'),(15,'hair')]:put(k,tag)
