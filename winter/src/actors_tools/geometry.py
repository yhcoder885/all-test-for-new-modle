import numpy as np,json,base64,subprocess,io
from PIL import Image
import scipy.spatial
def norm(a):
 return a/np.maximum(1e-12,np.linalg.norm(a,axis=1)[:,None])
def normals(p,t):
 tri=p[t]
 f=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
 nv=np.zeros_like(p)
 for col in t.T:np.add.at(nv,col,f)
 return norm(nv)
def ao(p,faces,r=.044,n=None):
 if n is None:n=normals(p,faces)
 tri=p[faces]
 c=tri.mean(1); a=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])*.5
 dist=scipy.spatial.cKDTree(p).sparse_distance_matrix(scipy.spatial.cKDTree(c),r,output_type='coo_matrix')
 i,j,d=dist.row,dist.col,dist.data
 ao=np.zeros(len(p))
 for l in range(0,len(i),300000):
  I=i[l:l+300000];J=j[l:l+300000]
  D=d[l:l+300000]
  u=norm(c[J]-p[I])
  v1=(n[I]*u).sum(1)
  v2=-(a[J]*u).sum(1)
  np.add.at(ao,I,np.maximum(0,v1)*np.maximum(0,v2)*(1-D/r)**2/(np.pi*D*D+np.linalg.norm(a[J],axis=1)))
 return np.exp(-1.67*np.minimum(1.15,ao))
def simplify(parts):
 out=[]
 for item in parts:
  p=item['pos']; n=item['normal']; f=item['index'];uv=item['uv']; tar=item['tar'];ty=item['type']
  a=np.column_stack([n,uv])
  out.append([np.round(p,6).ravel().tolist(),f.ravel().tolist(),np.round(a,5).ravel().tolist(),tar,ty])
 cmd=subprocess.run(['node','reduce.mjs'],input=json.dumps(out).encode(),stdout=subprocess.PIPE,check=True)
 return [[np.array(k,dtype=np.int32).reshape(-1,3) for k in levels] for levels in json.loads(cmd.stdout)]
def b64(arr,dt='uint16',scale=1):
 return base64.b64encode(np.round(arr*scale).astype(dt).tobytes()).decode()
def webimage(im,quality=89):
 bio=io.BytesIO()
 im.save(bio,format='WEBP',quality=quality,method=5,exact=True,alpha_quality=90)
 return 'data:image/webp;base64,'+base64.b64encode(bio.getvalue()).decode()
