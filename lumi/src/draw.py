import numpy as np,os,ctypes as ct,bpy,json,math,subprocess,time
from pathlib import Path
base=Path('/workspace/lumi-save/lumi') if not '__file__' in globals() else Path(__file__).resolve().parents[1]
sc=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
lib=ct.CDLL(str(base/'cache/render.so'));I=ct.c_int;F=ct.c_float;P=ct.c_void_p
lib.start.argtypes=[I,P,P];lib.paint.argtypes=[I,I,P,P,P,P,F,P,I];lib.finish.argtypes=[P,I,P]
for fn in (lib.start,lib.paint,lib.finish):fn.restype=None
def ptr(x):return x.ctypes.data
def field(buf,tag,size,dt='f'):
 out=np.empty((len(buf),size),dt);buf.foreach_get(tag,out.ravel());return out
tex=next(i for i in bpy.data.images if i.name.startswith('A •'))
sheet=np.empty(len(tex.pixels),'f');tex.pixels.foreach_get(sheet)
sheet=(((sheet.reshape(-1,4)[:,:3]+.055)/1.055)**2.4).copy('C')
arm=next((o for o in sc.objects if o.type=='ARMATURE'),None)
class Part:
 def __init__(self,o):
  self.obj=o;m=o.evaluated_get(dg).data
  self.ft=field(m.loop_triangles,'vertices',3,'i')
  self.v=np.empty((len(m.vertices),3),'f');self.vn=self.v.copy()
  self.prop=np.zeros((len(m.vertices),11),'f')
  for attname,start,count,key,n in [('Tint',0,3,'color',4),('ArtUV',3,3,'vector',3),('Use print',6,1,'value',1),('Warmth',7,1,'value',1),('Eye travel',8,3,'vector',3)]:
   if attname in m.attributes:
    self.prop[:,start:start+count]=field(m.attributes[attname].data,key,n)[:,:count]
  self.line=o.get('line',0)
  h=m.materials[-1].get('ink','1b142e')
  self.ink=np.array([((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4]],'f')
  self.update()
 def update(self):
  m=self.obj.evaluated_get(dg).data
  m.vertices.foreach_get('co',self.v.ravel());m.vertices.foreach_get('normal',self.vn.ravel())
  if self.obj.name.startswith('Eye window'):
   self.prop[:,3:6]=field(m.attributes['ArtUV'].data,'vector',3)
 def draw(self,idx):
  lib.paint(len(self.v),len(self.ft),ptr(self.v),ptr(self.vn),ptr(self.ft),ptr(self.prop),self.line,ptr(self.ink),idx)
model=[Part(o) for o in sc.objects if o.type=='MESH' and 'line' in o and not o.hide_render]
(base/'cache/objects.json').write_text(json.dumps([p.obj.name for p in model],ensure_ascii=False))
def frame(a=0,p=0,z=373,scale=853,n=720,ss=2,x=0,fr=None,sub=0,mask=None,ignore=()):
 if fr!=None:
  sc.frame_set(fr,subframe=sub)
  for part in model:part.update()
 exp=arm.evaluated_get(dg).pose.bones.get('Face') if arm else {}
 config=np.array([scale,z,x,math.radians(a),math.radians(p),exp.get('Blush',0),exp.get('Gaze',0),int(-1<=p<=12 and z<390)],'f')
 lib.start(n*ss,ptr(config),ptr(sheet))
 for j,part in enumerate(model):
  if ignore and part.obj.name.startswith(tuple(ignore)):continue
  part.draw(j)
 out=np.empty((n,n,3),'uint8')
 lib.finish(ptr(out),ss,ptr(mask) if mask is not None else None)
 return out
def still(name,*args,**kwargs):
 if os.getenv('MASK'):
  n=args[4] if len(args)>4 else kwargs.get('n',720)
  kwargs['mask']=np.empty((n,n),'i')
 out=frame(*args,**kwargs)
 if 'mask' in kwargs:np.save(base/'cache'/(name+'.npy'),kwargs['mask'])
 (base/'cache'/(name+'.ppm')).write_bytes(('P6\n%d %d\n255\n'%(len(out),len(out))).encode()+out.tobytes())
 print(name,len(out),flush=True)
if os.getenv('SHOTS'):
 for params in json.loads(os.environ['SHOTS']):
  if isinstance(params,list):still(*params)
  else:still(**params)
