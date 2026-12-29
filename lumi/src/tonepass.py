"""Bake the small shadows where locks meet, where cuffs turn back, and
where the waist ornaments sit on the fabric. Accumulated values are saved
as attributes so they remain editable separately from the paint layer."""
def add_ambient():
 import ctypes,hashlib,subprocess
 objects=[o for o in parts if not o.name.startswith(('Eye ','Mouth','Brow','Lash','Lid '))]
 pos=[];normal=[];tri=[];neighbors=[];offset=0
 for o in objects:
  m=o.data;pos.append(vecs(m));normal.append(normals(m))
  f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
  tri.append(f+offset)
  e=np.empty((len(m.edges),2),'i');m.edges.foreach_get('vertices',e.ravel())
  neighbors.append(e+offset);offset+=len(m.vertices)
 samples=int(os.getenv('RAYS','18'))
 xyz=np.vstack(pos);N=np.vstack(normal);F=np.vstack(tri)
 key=hashlib.sha256(xyz.tobytes()+F.tobytes()+(base/'src/bake.cpp').read_bytes()+str(samples).encode()).hexdigest()[:12]
 cache=base/'cache'/('ambient-'+key+'.npy')
 if cache.exists():O=np.load(cache)
 else:
  path=base/'cache/bake.so'
  subprocess.run(['g++','-std=c++17','-shared','-fPIC','-O3','-ffast-math','-march=native',str(base/'src/bake.cpp'),'-o',str(path)],check=True)
  run=ctypes.CDLL(str(path)).occlusion;I=ctypes.c_int;P=ctypes.c_void_p
  run.argtypes=[I,P,P,I,P,I,P];run.restype=None
  O=np.empty(len(xyz),'f')
  run(len(xyz),xyz.ctypes.data,N.ctypes.data,len(F),F.ctypes.data,samples,O.ctypes.data)
  np.save(cache,O)
 assert np.isfinite(O).all()
 links=np.vstack(neighbors)
 i,j=np.concatenate([links,links[:,::-1]]).T
 w=np.clip((N[i]*N[j]).sum(axis=1),0,1)**3
 total=np.bincount(i,weights=w,minlength=len(O))
 for _ in range(3):
  O=(.94*O+np.bincount(i,weights=w*O[j],minlength=len(O)))/(.94+total)
 offset=0
 for o in objects:
  m=o.data;n=len(m.vertices)
  val=O[offset:offset+n];offset+=n
  code=int(o.users_collection[0].name[:2])
  C=np.empty((n,4),'f');m.attributes['Tint'].data.foreach_get('color',C.ravel())
  c=srgb(C[:,:3])
  factor={2:15,3:49,4:28,5:24,6:38,7:38,8:40,9:29,10:22,11:17}.get(code,25)
  if code==3 and o.name.startswith(('Fringe','Temple')):factor=30
  if code==2 and o.name.startswith('Face'):
   factor=11*sm((vecs(m)[:,2]-437)/65)
  depth=(val*.88+.16*sm((val-.18)/.21))*factor
  if code not in (2,5):
   depth+=.73*sm((230.-c[:,1])/60.)*val
   col=c-np.outer(depth,[.81,1.,.35])
  else:col=c-np.outer(depth,[.15,.86,1.])
  attr(m,'Penumbra',val)
  tint(o,col)
 log('ambient baked',samples,key)
add_ambient()
