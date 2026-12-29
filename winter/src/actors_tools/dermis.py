"""按顶点估算局部扩散方向与薄层，制作微表面和面颊边缘短绒。"""
from geometry import *
from scipy import ndimage as nd

def ramp(t):
 t=np.clip(t,0,1)
 return t*t*(3-2*t)
def diffusion_field(item):
 p=item['pos'];n=item['normal']
 if item['type'] not in ('face','neck'):return np.zeros((len(p),4))
 # Near-surface normals drive a broad light lobe separately from the pore relief.
 graph=scipy.spatial.cKDTree(p)
 links=graph.sparse_distance_matrix(graph,.022,output_type='coo_matrix')
 i,j,d=links.row,links.col,links.data
 pair=n[i];relative=p[j]-p[i]
 cosine=np.sum(pair*n[j],1)
 alignment=np.exp(-.5*(d/.0079)**2)*ramp((cosine-.017)/.555)
 smooth=np.zeros_like(n)
 np.add.at(smooth,i,n[j]*alignment[:,None])
 smooth=norm(smooth)
 # Approximate thickness by opposing patches within a narrow cone about -N.
 depth=-np.sum(pair*relative,1)
 radius=np.sqrt(np.maximum(0.,d*d-depth*depth))
 contact=(depth>.0021)&(cosine<-.032)&(radius<.0087)
 thickness=np.full(len(p),.024)
 np.minimum.at(thickness,i[contact],(depth+radius*.76+.003*(1.+cosine))[contact])
 x,y,z=p.T
 ear=ramp((abs(x)-.063)/.016)*ramp((y+.071)/.016)*ramp((.016-y)/.032)*ramp((.012-z)/.026)
 nose=ramp((z-.079)/.021)*ramp((.019-np.abs(x))/.011)*ramp((-.009-y)/.013)*ramp((y+.055)/.01)
 field=.024+.671*np.exp(-thickness/.012)+.436*ear+.285*nose
 width=np.bincount(i,weights=alignment)
 field=.42*field+.58*np.bincount(i,weights=alignment*field[j])/np.maximum(.0001,width)
 return np.column_stack([smooth,np.clip(field,0.,1.)])
def vellus(face,i):
 rng=np.random.default_rng(11357+i)
 p,n=face['pos'],face['normal'];tri=face['index']
 area=np.linalg.norm(np.cross(p[tri[:,1]]-p[tri[:,0]],p[tri[:,2]]-p[tri[:,0]]),axis=1)
 x,y,z=p[tri].mean(1).T
 cheek=(np.abs(x)>.035)&(y<.004)&(y>-.078)&(z>.011)
 jaw=(y<-.066)&(y>-.097)&(z>.019)
 ear=(abs(x)>.071)&(y<.002)&(y>-.043)&(z<.015)
 a=area*(cheek|jaw|ear)
 where=tri[rng.choice(len(a),183,p=a/a.sum())]
 n0=len(where)
 bary=rng.dirichlet([1.,1.,1.],n0)
 interp=lambda key:np.einsum('ij,ijk->ik',bary,face[key][where])
 base=interp('pos');N=norm(interp('normal'))
 fall=np.column_stack([rng.normal(0,.24,n0),-np.ones(n0),rng.normal(-.62,.21,n0)])
 flow=norm(fall-N*np.sum(N*fall,1)[:,None])
 lateral=norm(np.cross(flow,N))
 tangent=rng.uniform(.00057,.00209,(n0,1))
 height=rng.uniform(.00036,.0009,(n0,1))
 width=rng.uniform(.000074,.000154,(n0,1))
 root=base-N*.00024
 tip=base+flow*tangent+N*height
 dl=lateral*width
 v=np.vstack([root-dl,root+dl,tip])
 meta=np.column_stack([np.full(len(v),.941),np.full(len(v),11),np.ones(len(v))])
 return dict(type='vellus',pos=v,normal=np.tile(N,(3,1)),uv=np.tile(interp('uv'),(3,1)),index=np.arange(3*n0).reshape(3,n0).T,
   tar=[0,0,0],info=meta,blink=np.tile(interp('blink'),(3,1)),joy=np.tile(interp('joy'),(3,1)))
def pores():
 # One tile spans 52 mm. Density and pore radius are deliberately irregular.
 W=256
 rng=np.random.default_rng(9071)
 def grain(sy,sx):
   a=nd.gaussian_filter(rng.normal(size=(W,W)),(sy,sx),mode='wrap')
   return a/a.std()
 def dots(n):
   a=np.zeros((W,W))
   x,y=rng.integers(W,size=(2,n))
   np.add.at(a,(x,y),rng.uniform(.39,1.24,n))
   return a
 furrows=grain(.8,2.31)
 p=dots(2776);q=dots(612)
 small=nd.gaussian_filter(p,.61,mode='wrap')
 large=nd.gaussian_filter(q,1.066,mode='wrap')
 ridge=nd.gaussian_filter(p,1.8,mode='wrap')
 basin=grain(4.,4.)
 h=.213*furrows+.083*grain(.42,.61)-3.87*small-5.29*large+1.52*ridge+.226*basin
 gradient=lambda a:(np.roll(h,1,a)-np.roll(h,-1,a))*.5
 field=np.stack([gradient(1)*116+128,gradient(0)*116+128,h*51+138,basin*39+123],axis=2).clip(0,255).astype('uint8')
 img=Image.fromarray(field)
 fmt=io.BytesIO()
 img.save(fmt,format='WEBP',quality=84,method=5,alpha_quality=85)
 return 'data:image/webp;base64,'+base64.b64encode(fmt.getvalue()).decode()
if __name__=="__main__":
 from pathlib import Path
 Path('actors_dermis.js').write_text("const skinRelief="+json.dumps(pores())+";\n")
