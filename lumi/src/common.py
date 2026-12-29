parts=[];collection=None
# Camera-free construction in X (screen right), +Y (behind), Z (up).
def group(name):
 global collection
 collection=D.collections.get(name)
 if not collection:
  collection=D.collections.new(name);sc.collection.children.link(collection)
def pair():return [(1,'.L'),(-1,'.R')]
def mir(ps,s):return [(p[0]*s,*p[1:]) for p in ps]
def clamp(t):return min(1.,max(0.,t))
def S(t):
 t=clamp(t);return t*t*(3-2*t)
def sm(t):
 t=np.clip(t,0.,1.);return t*t*(3-2*t)
def bevel(t,p):return math.copysign(abs(t)**p,t)
def rgb(c):
 if type(c)==str:return np.array([int(c[i:i+2],16) for i in (0,2,4)],float)
 return np.array(c,float)
def linear(c):
 c=np.clip(np.asarray(c,dtype=float)/255.,0,1)
 return np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92)
def srgb(c):
 return 255*np.where(c>.0031308,np.maximum(c,0)**(1/2.4)*1.055-.055,c*12.92)
def stops(t,pairs):
 a,b=zip(*pairs);b=np.array([rgb(v) for v in b])
 return np.stack([np.interp(t,a,k) for k in b.T],axis=-1)
def spline(points,steps=5,loop=False):
 P=np.array(points,dtype=float)
 Q=np.vstack((P[-1] if loop else 2*P[0]-P[1],P,P[:2] if loop else (2*P[-1]-P[-2])[None,:]))
 a,b,c,d=Q[:-3],Q[1:-2],Q[2:-1],Q[3:]
 u=(np.arange(steps)/steps)[None,:,None]
 pts=b[:,None,:]+(c-b)[:,None,:]*(u*u*(3-2*u))+.5*u*(1-u)*((c-a)[:,None,:]*(1-u)-(d-b)[:,None,:]*u)
 pts=pts.reshape(-1,len(P[0]))
 return pts if loop else np.vstack((pts,P[-1]))
def lerp(t,keys):
 v=np.array(keys,float)
 return np.array([np.interp(t,v[:,0],y) for y in v.T[1:]])
def between(t,a,b,A,B):
 f=S((t-a)/(b-a))
 if f<=.00001:return {A:1}
 if f>=.99999:return {B:1}
 return {A:1-f,B:f}
def chain(t,ls):
 for (a,A),(b,B) in zip(ls,ls[1:]):
  if t<=b:return between(t,a,b,A,B)
 return {ls[-1][1]:1}
def vertical(keys):return lambda v:chain(v.z,keys)
def vecs(m):
 a=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',a);return a.reshape(-1,3)
def normals(m):
 a=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('normal',a);return a.reshape(-1,3)
def attr(m,n,vals,typ='FLOAT'):
 a=m.attributes.get(n) or m.attributes.new(n,typ,'POINT')
 a.data.foreach_set({'FLOAT':'value','FLOAT_VECTOR':'vector','FLOAT_COLOR':'color'}[typ],np.ascontiguousarray(vals,'f').ravel())
 return a
def tint(o,c):
 m=o.data;n=len(m.vertices);v=np.ones((n,4),'f');v[:,:3]=linear(c)
 attr(m,'Tint',v,'FLOAT_COLOR')
 m.color_attributes.active_color=m.color_attributes['Tint']
 return o
def addnode(nt,kind,loc):
 a=nt.nodes.new('ShaderNode'+kind);a.location=loc;return a
def painted(n,typ=0):
 m=D.materials.new(n);m.use_nodes=True;m['kind']=typ
 nt=m.node_tree;nt.nodes.clear()
 out=addnode(nt,'OutputMaterial',(800,0));em=addnode(nt,'Emission',(559,0))
 nt.links.new(em.outputs[0],out.inputs['Surface'])
 def att(name,x,y):
  a=addnode(nt,'Attribute',(x,y));a.attribute_name=name;return a
 color=att('Tint',-360,120).outputs['Color']
 if typ in (1,2,3):
  tex=addnode(nt,'TexImage',(65,-87));tex.image=art;tex.interpolation='Linear';tex.extension='EXTEND'
  uv=att('ArtUV',-950,-240).outputs['Vector']
  if typ in (2,3):
   ofs=att('Eye travel',-921,-456)
   mul=addnode(nt,'VectorMath',(-620,-417));mul.operation='SCALE'
   nt.links.new(ofs.outputs['Vector'],mul.inputs[0]);mul.inputs['Scale'].default_value=0.
   mul.name='Look'
   plus=addnode(nt,'VectorMath',(-333,-310));plus.operation='ADD'
   nt.links.new(uv,plus.inputs[0]);nt.links.new(mul.outputs[0],plus.inputs[1]);uv=plus.outputs[0]
  nt.links.new(uv,tex.inputs['Vector'])
  mix=addnode(nt,'MixRGB',(338,0))
  nt.links.new(color,mix.inputs[1]);nt.links.new(tex.outputs[0],mix.inputs[2]);nt.links.new(att('Use print',-320,362).outputs['Fac'],mix.inputs[0])
  color=mix.outputs[0]
 if typ==4:
  warm=att('Warmth',-344,-168);mul=addnode(nt,'Math',(-57,-175));mul.operation='MULTIPLY';mul.name='Blush'
  nt.links.new(warm.outputs['Fac'],mul.inputs[0]);mul.inputs[1].default_value=0.
  mix=addnode(nt,'MixRGB',(210,0));nt.links.new(color,mix.inputs[1]);mix.inputs[2].default_value=(*linear(rgb('ff998c')),1)
  nt.links.new(mul.outputs[0],mix.inputs[0]);color=mix.outputs[0]
 nt.links.new(color,em.inputs[0]);return m
pig=painted('Pearl • hand shading')
printmat=painted('Pearl • local image inlay',1)
eyesmat={'.L':painted('Iris.L',2),'.R':painted('Iris.R',3)}
skinmat=painted('Apricot • Face',4)
def printing(o,uv,a=1,mat=printmat):
 m=o.data;n=len(m.vertices)
 co=np.zeros((n,3),'f');co[:,0]=np.asarray(uv)[:,0]/1774;co[:,1]=1-np.asarray(uv)[:,1]/887
 attr(m,'ArtUV',co,'FLOAT_VECTOR');attr(m,'Use print',np.broadcast_to(a,(n,)))
 m.materials[0]=mat
 return o
def black(n,c):
 m=D.materials.new(n);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
 m['ink']=c
 out=addnode(nt,'OutputMaterial',(624,0))
 em=addnode(nt,'Emission',(147,87));em.inputs[0].default_value=(*linear(rgb(c)),1)
 geo=addnode(nt,'NewGeometry',(-244,380))
 trans=addnode(nt,'BsdfTransparent',(148,-77));mix=addnode(nt,'MixShader',(393,0))
 nt.links.new(geo.outputs['Backfacing'],mix.inputs[0]);nt.links.new(em.outputs[0],mix.inputs[1]);nt.links.new(trans.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs[0])
 return m
inks=[black('Line • night','1b142e'),black('Line • skin','502a3a'),black('Line • mauve','695586'),black('Line • silk','9781b4')]
def outline(o,width):
 m=o.data;idx=len(m.materials);m.materials.append(inks[o.get('ink',0)])
 mod=o.modifiers.new('Line • inverted hull','SOLIDIFY');mod.thickness=-width;mod.offset=-1;mod.use_flip_normals=True
 mod.material_offset=idx;mod.use_rim=False;mod.show_viewport=False
def weights(o,bind):
 m=o.data
 if isinstance(bind,str):o.vertex_groups.new(name=bind).add(list(range(len(m.vertices))),1,'REPLACE');return
 if callable(bind):bind=[bind(v.co) for v in m.vertices]
 if isinstance(bind,dict):bind=[bind]*len(m.vertices)
 assert len(bind)==len(m.vertices),o.name
 groups={}
 for i,d in enumerate(bind):
  if isinstance(d,str):d={d:1.}
  total=sum(d.values())
  for key,val in d.items():
   if val<1e-7:continue
   if key not in groups:groups[key]=o.vertex_groups.new(name=key)
   groups[key].add([i],val/total,'REPLACE')
def mesh(name,vs,fs,c='fffaff',bind='Head',uv=None,w=0,ink=0,flip='auto',smooth=True):
 m=D.meshes.new(name)
 vs=np.array(vs,float).reshape(-1,3)
 assert np.isfinite(vs).all(),name
 m.from_pydata(vs.tolist(),[],fs);m.update()
 if flip=='auto':
  ns=normals(m)
  if np.einsum('ij,ij->',vs-vs.mean(axis=0),ns)<0:
   m.flip_normals();m.update()
 elif flip:m.flip_normals();m.update()
 ob=D.objects.new(name,m);collection.objects.link(ob);parts.append(ob);ob['line']=float(w);ob['ink']=ink
 m.materials.append(pig)
 if smooth:m.polygons.foreach_set('use_smooth',np.ones(len(fs),bool))
 if uv is None:
  uv=vs[:,(0,2)];uv=(uv-uv.min(axis=0))/np.maximum(1e-4,np.ptp(uv,axis=0))
 uv=np.array(uv,float).reshape(-1,2)
 tex=m.uv_layers.new(name='Pattern');ids=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',ids)
 tex.data.foreach_set('uv',np.ascontiguousarray(uv[ids],'f').ravel())
 weights(ob,bind)
 if callable(c):tint(ob,c(vs,normals(m),uv))
 elif isinstance(c,str):tint(ob,rgb(c))
 else:tint(ob,np.asarray(c).reshape(-1,3))
 return ob
def strip(i,j,n,cycle=True):
 return [(i+k,i+(k+1)%n,j+(k+1)%n,j+k) for k in range(n if cycle else n-1)]
def grid(name,rows,c='fffaff',bind='Head',loop=False,flip='auto',uv=None,cap_strip=False,**kw):
 arr=np.array(rows,dtype=float);L,n=arr.shape[:2]
 fs=[]
 for j in range(L if loop else L-1):fs.extend(strip(j*n,(j+1)%L*n,n))
 if cap_strip:
  assert n%2==0 and not loop
  # Narrow, folded ribbons end in two matched rows. Stitch each segment
  # explicitly, avoiding collinear tessellation inside the end caps.
  last=(L-1)*n
  for i in range(n//2-1):
   fs.extend([(i+1,i,n-1-i,n-2-i),(last+i,last+i+1,last+n-2-i,last+n-1-i)])
 elif not loop:fs.extend([tuple(reversed(range(n))),tuple(range((L-1)*n,L*n))])
 if uv is None:uv=np.stack(np.meshgrid(np.arange(n)/n,np.arange(L)/(L-int(not loop))),axis=-1)
 o=mesh(name,arr,fs,c,bind,uv,flip=flip,**kw)
 m=o.data
 if n>3:
  # Duplicate the wrap value at the UV seam rather than interpolating backwards.
  uv=m.uv_layers.active;vals=np.empty((len(m.loops),2),'f');uv.data.foreach_get('uv',vals.ravel())
  ids=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',ids)
  which=np.arange(len(ids))//4
  vals[(ids%n==0)&(which%n==n-1)&(which<(L-int(not loop))*n),0]=1
  if loop:vals[(ids//n==0)&(which//n==L-1),1]=1
  uv.data.foreach_set('uv',vals.ravel())
 return o
def sweep(name,pts,c='fffaff',bind='Head',axis=(0,1,0),n=16,step=4,ratio=1.,loop=False,twist=0.,**kw):
 p=spline([v if len(v)==5 else (*v,v[3]*ratio) for v in pts],step,loop)
 rows=[];last=None
 for j,v in enumerate(p):
  T=V(p[(j+1)%len(p) if loop else min(j+1,len(p)-1),:3]-p[j-1 if j or loop else 0,:3]).normalized()
  f=j/(len(p)-int(not loop))
  d=V(axis(f) if callable(axis) else axis)
  u=T.cross(d)
  if u.length<.05:u=last or T.orthogonal()
  u.normalize()
  if last and last.dot(u)<0:u=-u
  last=u
  if twist:u=Quaternion(T,f*twist)@u
  b=T.cross(u)
  t=np.arange(n)*2*pi/n
  rows.append(v[:3]+np.outer(max(.025,v[3])*np.cos(t),list(u))+np.outer(max(.025,v[4])*np.sin(t),list(b)))
 return grid(name,rows,c,bind,loop,**kw)
def cord(name,pts,r,c,bind='Head',**kw):
 return sweep(name,[(*p,r) for p in pts],c,bind,**kw)
def oval(name,cen,r,c,bind='Head',n=20,res=12,axes=None,**kw):
 if isinstance(r,(float,int)):r=(r,r,r)
 X=np.arange(n)*2*pi/n;Y=np.linspace(-pi*.497,pi*.497,res)[:,None]
 rows=np.stack((np.sin(X)*np.cos(Y),-np.cos(X)*np.cos(Y),np.sin(Y)+np.zeros(n)),axis=-1)*np.asarray(r)
 if axes is not None:rows=rows@np.array(axes)
 return grid(name,rows+np.asarray(cen),c,bind,**kw)
def tone(light,mid,deep,key=(-.32,-.57,.78),edge=0.):
 def col(p,n,uv):
  d=n@np.asarray(key);e=sm((d+.09)/.15)*.54+.46*sm((d-.12)/.81);h=sm((d+.71)/.48)
  return rgb(deep)+(rgb(mid)-rgb(deep))*h[:,None]+(rgb(light)-rgb(mid))*e[:,None]-edge*np.abs(n[:,2,None])
 return col
ivory=tone('fffdff','eee7fa','d0bde6')
lilac=tone('eee2fb','c8b3e4','9984c8')
silver=tone('ffffff','e2d6f5','b6a1d4')
skin=tone('fff6ef','ffdfd2','efb3b1')
velvet=tone('b8a2dd','9580c6','594887')
control_specs={}
shape_specs=[]
def control(name,min=0,max=1,default=0.0):
 control_specs[name]=(float(min),float(max),float(default))
 return name
def addkey(o,label,co,expression=None,variables=None):
 if not o.data.shape_keys:o.shape_key_add(name='Basis')
 k=o.shape_key_add(name=label,from_mix=False)
 k.data.foreach_set('co',np.ascontiguousarray(co,'f').ravel())
 if variables is not None:shape_specs.append((k,expression,variables))
 return k
def manual(vals):
 for k,expr,var in shape_specs:
  k.value=eval(expr,{'__builtins__':{},'min':min,'max':max,'abs':abs},{s:vals.get(key,0.) for s,key in var.items()})
 for m in eyesmat.values():m.node_tree.nodes['Look'].inputs['Scale'].default_value=vals.get('Gaze',0)
 skinmat.node_tree.nodes['Blush'].inputs[1].default_value=vals.get('Blush',0)
 bpy.context.view_layer.update()
def stitch(name,pts,r,c,bind,step=1,n=6,loop=False,**kw):
 # Parallel-transported micro-cord with a bend-dependent radius. Narrow
 # embroidery stitches pull in at the points of small diamond motifs.
 a=spline(pts,step,loop)
 b=np.roll(a,1,axis=0);d=np.roll(a,-1,axis=0)
 if not loop:b[0]=2*a[0]-a[1];d[-1]=2*a[-1]-a[-2]
 l=np.linalg.norm(a-b,axis=1);q=np.linalg.norm(d-a,axis=1)
 u=(a-b)/l[:,None];v=(d-a)/q[:,None];T=u+v;T/=np.maximum(.00001,np.linalg.norm(T,axis=1,keepdims=True))
 cusp=np.sqrt(np.maximum(.0001,.5-.5*(u*v).sum(1)))
 widths=np.minimum(r,.33*np.minimum(l,q)/cusp)
 g=V(T[0]).orthogonal().normalized();U=[g];L=len(a)
 for x,y in zip(T,T[1:]):
  g=V(x).rotation_difference(V(y))@g
  U.append(g)
 if loop:
  Ue=V(T[-1]).rotation_difference(V(T[0]))@g
  roll=atan2(Ue.cross(U[0]).dot(V(T[0])),Ue.dot(U[0]))
  U=[Quaternion(V(t),roll*i/L)@u for i,(t,u) in enumerate(zip(T,U))]
 U=np.array(U);B=np.cross(T,U)
 angle=np.arange(n)*2*pi/n
 rows=a[:,None,:]+(U[:,None,:]*np.cos(angle)[None,:,None]+B[:,None,:]*np.sin(angle)[None,:,None])*widths[:,None,None]
 return grid(name,rows,c,bind,loop,**kw)
