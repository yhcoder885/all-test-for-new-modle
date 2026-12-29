import numpy as np
from scipy import ndimage as nd
def sector(pos,tri,uv=None,atlas=None):
 y=pos[:,1]*1000
 z=pos[:,2]*1000+17
 x=pos[:,0]*1000
 radius=np.hypot(x,z)
 angles=np.arctan2(x,z)*100
 scale=2
 width,height=560*scale,210*scale
 offset=.5*width
 s=angles*scale+offset
 t=(y+97)*scale
 surface=np.full((height,width),-1e3)
 crd=np.stack([s,t],axis=1)
 valid=np.where((np.ptp(s[tri],axis=1)<88)&(np.max(t[tri],axis=1)>1.)&(np.min(t[tri],axis=1)<height-1))[0]
 pts=crd[tri[valid]]
 M=np.stack([pts[:,:,0],pts[:,:,1],np.ones(pts[:,:,0].shape)],axis=1)
 valid=valid[abs(np.linalg.det(M))>.0001];M=M[abs(np.linalg.det(M))>.0001]
 A=np.linalg.inv(M)
 for j,F in enumerate(tri[valid]):
  lo=np.maximum(0,np.floor(crd[F].min(0)).astype(int));hi=np.minimum([width,height],np.ceil(crd[F].max(0)).astype(int))
  if (hi<=lo).any():continue
  iy,ix=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
  iy,ix=iy.ravel(),ix.ravel()
  bary=A[j]@np.stack([ix+.5,iy+.5,np.ones(len(ix))])
  depth=radius[F]@bary
  ok=(bary.min(0)>=-1.e-6)&(depth>surface[iy,ix])
  if uv is not None:
   m=atlas.shape[0]
   px,py=np.clip(((uv[F].T@bary)*m).astype(int),0,m-1)
   ok&=atlas[-1-py,px,3]>72
  surface[iy[ok],ix[ok]]=depth[ok]
 return surface
def grow(s):
 return s[tuple(nd.distance_transform_edt(s<0,return_indices=True)[1])]
def following(av,bv):
 return np.where(bv>av,bv,-1)
