"""Paint exported UV textures: directional bright ribbon, subtle broken halo, cool tail tint."""
from PIL import Image
import numpy as np
from pathlib import Path
out=Path(__file__).resolve().parent
N=2048
u=np.linspace(0,1,N,dtype='float32')[None,:]
v=np.linspace(1,0,N,dtype='float32')[:,None]
p=np.exp(-((u-.49)/.40)**2)
s=.55+.39*p
flow=.010*np.sin(2*np.pi*(u*6.1+.025*np.sin(13*v)))+.006*np.sin(2*np.pi*(u*15.7-.057*np.sin(7*v)))
halo_center=.42+.076*np.abs(np.sin(9.5*u+.35))+.013*np.sin(29*u)
halo=np.exp(-((v-halo_center)/.037)**2)*(.62+.38*np.cos(10*u)**2)
tail=v**1.65
for name,colors in {
 'silver':((.38,.43,.59),(0.825,.809,.917),(.68,.736,.875)),
 'pearl':((.47,.53,.68),(.896,.867,.947),(.75,.81,.935)),
 'inner':((.29,.34,.50),(.69,.682,.815),(.549,.63,.794)),
}.items():
 a,b,c=map(lambda x:np.array(x,dtype='float32'),colors)
 m=np.clip(s+flow,0,1)[...,None]
 grid=a[None,None,:]*(1-m)+b[None,None,:]*m
 grid=grid*(1-.46*tail[...,None])+c[None,None,:]*(.46*tail[...,None])
 grid=(1-.16*halo[...,None])*grid+.16*halo[...,None]*np.array([.98,.962,1.])
 Image.fromarray(np.uint8(np.clip(grid,0,1)*255),'RGB').save(out/(name+'.png'),optimize=True)
