import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.ndimage import map_coordinates
def adjacency(n,f):
 i=f.flatten();j=f[:,[1,2,0]].flatten()
 A=coo_matrix((np.ones(len(i)),(i,j)),shape=(n,n)).tocsr()
 A=A+A.T
 return A.multiply(1/np.maximum(1e-10,np.asarray(A.sum(1)))).tocsr()
def remesh(field,base,res):
 # Associate each crossed grid edge with its four incident cells, then place
 # dual vertices at the mean signed crossing within each cell.
 nn=np.array(field.shape)
 stride=np.array([nn[1]*nn[2],nn[2],1])
 links=[];crossings=[]
 for axis in [0,1,2]:
  fromOne=field.take(range(nn[axis]-1),axis=axis)
  toOther=field.take(range(1,nn[axis]),axis=axis)
  ix=np.stack(np.where((fromOne<0)!=(toOther<0)),1)
  ends=ix.copy();ends[:,axis]+=1
  f0=field[tuple(ix.T)];f1=field[tuple(ends.T)]
  u=ix.astype(np.float64);u[:,axis]+=f0/(f0-f1)
  b,c=stride[(axis+1)%3],stride[(axis+2)%3]
  ring=(ix@stride)[:,None]-np.array([b+c,c,0,b])
  ring[f0>0]=ring[f0>0,::-1]
  links.append(ring);crossings.append(u)
 quads=np.vstack(links);u=np.vstack(crossings)
 _,flags,count=np.unique(quads.ravel(),return_inverse=True,return_counts=True)
 flags=flags.reshape(quads.shape)
 xyz=np.column_stack([np.bincount(flags.ravel(),a.repeat(4))/count for a in u.T])
 # Pick the shorter diagonal to avoid stretching across thin bits.
 p=xyz[flags]
 c1=np.linalg.norm(p[:,0]-p[:,2],axis=1)>np.linalg.norm(p[:,1]-p[:,3],axis=1)
 flags[c1]=flags[c1][:,[1,2,3,0]]
 f=flags[:,[0,1,2,0,2,3]].reshape(-1,3)
 return xyz*res+base,f
class ImplicitShape:
 def __init__(self,minimum,maximum,res):
  self.res=res;self.minimum=np.array(minimum);self.maximum=np.array(maximum)
  self.samples=[np.arange(a,b,res,dtype=np.float32) for a,b in zip(minimum,maximum)]
  self.size=tuple(map(len,self.samples))
  self.scalar=np.full(self.size,2.,dtype=np.float32)
  self.operators=[]
 def field(self,a,b,blend,part,fn):
  region=tuple(slice(max(0,int((lo-self.minimum[j]-blend)/self.res)-2),int((hi-self.minimum[j]+blend)/self.res)+3) for j,(lo,hi) in enumerate(zip(a,b)))
  grid=np.ix_(*(sam[r] for r,sam in zip(region,self.samples)))
  d=fn(*grid)
  old=self.scalar[region]
  old[:]=np.minimum(old,d)-.25*np.maximum(blend-np.abs(old-d),0)**2/blend
  self.operators.append((np.array(a),np.array(b),blend,part,fn))
 def ball(self,p,r,b,k,angle=0):
  L=max(r)
  c=np.cos(angle);s=np.sin(angle)
  a,q,t=r
  def fn(X,Y,Z):
    x=X-p[0];y=Y-p[1];z=Z-p[2]
    return (np.sqrt(((c*x+s*y)/a)**2+((-s*x+c*y)/q)**2+(z/t)**2)-1)*min(r)
  self.field(np.array(p)-L,np.array(p)+L,b,k,fn)
 def limb(self,p,v,r,r2,b,k):
  p,v=np.array(p),np.array(v);d=v-p;L=np.dot(d,d)
  def fn(X,Y,Z):
    x=X-p[0];y=Y-p[1];z=Z-p[2]
    t=np.clip((x*d[0]+y*d[1]+z*d[2])/L,0,1)
    return np.sqrt((x-d[0]*t)**2+(y-d[1]*t)**2+(z-d[2]*t)**2)-r-(r2-r)*t
  self.field(np.minimum(p,v)-max(r,r2),np.maximum(p,v)+max(r,r2),b,k,fn)
 def weigh(self,verts,n):
  d=np.full((len(verts),n),1.)
  for a,b,r,k,fn in self.operators:
    ix=np.nonzero(np.all((verts>a-.127)&(verts<b+.127),1))[0]
    d[ix,k]=np.minimum(d[ix,k],fn(*verts[ix].T))
  score=np.maximum(0,1.-(d-d.min(1)[:,None])/.131)**4
  return score/score.sum(1)[:,None]
 def mesh(self):
  return remesh(self.scalar,self.minimum,self.res)
