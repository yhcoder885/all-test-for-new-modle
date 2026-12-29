"""XPBD guide solve for a full loop, at 144 Hz. All units are mm.
The shaped outfit is already hanging at rest. The tether represents its
pre-tension, so only residual weight and movement act on the guide mesh.
Guide orientations are transferred to pose bones, never to the camera.
See NOTES.md for derivation, scope and references.
"""
import json
def compute():
 substeps=6
 dt=1./(24*substeps)
 nodes=[];bundles=[];edges=[]
 def chain0(kind,names,reach,damp,frequency,rad):
  ix=len(nodes)
  nodes.append((kind,0,names[0],0.,0.,0.,0.))
  for j,n in enumerate(names):
   nodes.append((kind,1,n,damp,frequency,rad,reach))
   edges.append((ix+j,ix+j+1,2.e-7 if kind in ('hair','wrist') else 7.4e-7))
   if j>0:edges.append((ix+j-1,ix+j+1,9.8e-5 if kind!='cloth' else 3.6e-5))
  bundles.append((kind,names,ix))
  return ix
 waist=[]
 for i in range(12):
  waist.append(chain0('cloth',['Hem %02d.%d'%(i,j+1) for j in range(3)],6.8,8.27,10.32,6.7))
 # Warp, weft, both bias diagonals. Back gap remains open above the tail.
 for j in range(12):
  a=waist[j];b=waist[(j+1)%12]
  for k in range(1,4):
   if k==1 and j in (5,6):continue
   edges.append((a+k,b+k,1.8e-5))
   edges.append((a+k-1,b+k,6.9e-5))
   edges.append((a+k,b+k-1,6.9e-5))
 for side in ('.L','.R'):
  chain0('hair',['Lock.0%d'%i+side for i in (1,2,3,4)],5.1,6.8,11.9,19.1)
  chain0('tendril',['Tendril.01'+side,'Tendril.02'+side],3.14,11.2,19.6,14.8)
  chain0('wrist',['Sleeve 1'+side,'Sleeve 2'+side],11.4,11.7,15.8,13.2)
  chain0('jewel',['Watch'+side],5.98,9.1,17.5,2.4)
 for i in range(2):chain0('jewel',['Chatelaine %d'%i],7.9,7.7,15.32,2.1)
 chain0('crest',['Silk crest'],3.1,7.2,15.6,4.4)
 # Chain pivots and a neighbouring articulated collision skeleton.
 names=[('Thigh.L',26.8),('Thigh.R',26.8),('Shin.L',23.8),('Shin.R',23.8),('Forearm.L',17.),('Forearm.R',17.),
 ('Hand.L',16.6),('Hand.R',16.6),('Wing wrist.L',7.6),('Wing wrist.R',7.6),('Wing fan.L',7.),('Wing fan.R',7.),
 ('Spine',37.),('Chest',39.),('Pelvis',39.)]+[('Tail.%02d'%(j+1),r0) for j,r0 in enumerate((21.,31.,48.,61.,62.,47.,22.,8.))]
 def snapshot(pose):
  goal=np.array([pose.tail(n) if end else pose.head(n) for kind,end,n,*_ in nodes],float)
  # Tail vent: the middle cascade has a shorter front-to-back lever.
  goal[waist[6]+1:waist[6]+4,1]-=[24.,53.,39.]
  obstacles=np.array([[pose.head(k),pose.tail(k)] for k,r0 in names],float)
  return goal,obstacles
 goals=[];obstacles=[]
 for pose in frames:
  g,a=snapshot(pose);goals.append(g);obstacles.append(a)
 goals=np.stack(goals);obstacles=np.stack(obstacles)
 shape=goals[0]
 length=lambda x:np.sqrt(np.sum(x*x,axis=-1))
 kg=np.array([p[1] for p in nodes],float)
 anchors=kg==0
 drag=np.exp(-dt*np.array([p[3] for p in nodes],float))[:,None]
 shape_stiff=(dt*np.array([p[4] for p in nodes],float))**2
 h=shape_stiff[:,None]/(1.+shape_stiff[:,None])
 radii=np.array([p[5] for p in nodes])
 alpha=np.asarray([q[2] for q in edges])/dt**2
 end1=np.asarray([q[0] for q in edges]);end2=np.asarray([q[1] for q in edges])
 length0=length(shape[end1]-shape[end2])
 # Proximity capsules are only active on plausible material pairs. Never
 # collide a sleeve with its own armature attachment or a braid with its root.
 pairs=[]
 for i,(kind,mass,name,*params) in enumerate(nodes):
  if not mass:continue
  for j,(bone,radius) in enumerate(names):
   if kind=='jewel' and not bone.startswith(('Thigh','Hand')):continue
   if kind=='wrist' and bone.startswith(('Forearm','Hand')) and bone[-2:]==name[-2:]:continue
   if kind=='cloth' and bone in ('Pelvis','Spine','Chest'):continue
   if kind=='crest':continue
   if kind=='cloth' and name.endswith('.1') and bone.startswith('Tail'):continue
   if kind in ('tendril','wrist') and bone.startswith('Tail'):continue
   pairs.append((i,j))
 ii=np.array([i for i,j in pairs]);jj=np.array([j for i,j in pairs])
 def deltas(X,o):
  a=o[jj,0];v=o[jj,1]-a;u=X[ii]-a
  f=np.clip(np.sum(v*u,axis=1)/np.maximum(1.e-8,np.sum(v*v,axis=1)),0,1)
  return u-f[:,None]*v
 sep=length(deltas(shape,obstacles[0]))
 # Reserve existing design clearances for attached pieces.
 gaps=np.minimum(sep-1.4,radii[ii]+np.array([names[j][1] for j in jj]))
 broad=sep-gaps<175.
 ii=ii[broad];jj=jj[broad];gaps=gaps[broad]
 div=1/(kg[end1]+kg[end2]+alpha)
 pos=shape.copy();vel=np.zeros_like(pos);history=[pos.copy()]
 strength=np.array([{'cloth':1.82,'hair':1.42,'tendril':.98,'wrist':1.18,'jewel':.49,'crest':1.05}[q[0]] for q in nodes])[:,None]
 phase=(shape[:,0]+shape[:,1]*.21)*.0077+(shape[:,2]-333)*.0143
 gravity=np.array([{'cloth':-102.,'hair':-66.,'tendril':-47.,'wrist':-471.,'jewel':-411.,'crest':34.}[q[0]] for q in nodes])
 def addsum(delta,indices,changes):
  # Updates at shared vertices use a damped Jacobi projection.
  for k in range(3):delta[:,k]+=np.bincount(indices,weights=changes[:,k],minlength=len(delta))
 records={'substeps':substeps,'nodes':len(nodes),'links':len(edges),'colliders':len(names),'contacts':{},'maximum_response_mm':{},'angular_correction_degrees':{}}
 max_stretch=0.
 for f in range(1,len(frames)):
  for sub in range(1,substeps+1):
   t=sub/substeps
   goal=goals[f-1]*(1.-t)+goals[f]*t
   obstacles_now=obstacles[f-1]*(1.-t)+obstacles[f]*t
   event=(f-1+t)%168;w=event*2*math.pi/168
   envelope=S(event/19)*S((168-event)/20)
   wind=np.column_stack((238*np.sin(w*2+phase)+101*np.cos(w*3-.71*phase),
                        117*np.sin(w*3+.71*phase),gravity+55*np.cos(w*3+phase)))
   vel*=drag
   vel+=wind*strength*(dt*envelope)
   X=pos+vel*dt;X[anchors]=goal[anchors]
   X+=(goal-X)*h
   lam=np.zeros(len(edges))
   for iteration in range(4):
    v=X[end1]-X[end2];L=length(v)
    dl=-(L-length0+lam*alpha)*div
    corr=v*(dl/np.maximum(1.e-8,L))[:,None]
    off=np.zeros_like(X)
    addsum(off,end1,corr);addsum(off,end2,-corr)
    X+=.215*off*kg[:,None];lam+=dl*.215
   distv=deltas(X,obstacles_now);dist=length(distv);hit=dist<gaps
   if np.any(hit):
    dep=(gaps[hit]-dist[hit])/np.maximum(1.e-7,dist[hit])
    shift=distv[hit]*dep[:,None]
    addsum(X,ii[hit],shift)
    for idx in np.unique(ii[hit]):
     k=nodes[idx][0];records['contacts'][k]=records['contacts'].get(k,0)+1
   X[:,2]=np.maximum(X[:,2],radii)
   X[anchors]=goal[anchors]
   vel=(X-pos)/dt
   pos=X
   max_stretch=max(max_stretch,float(np.max(np.abs(length(pos[end1]-pos[end2])/length0-1.))))
  history.append(pos.copy())
 history=np.stack(history)
 np.savez(root/"cache"/"guides.npz",positions=history,targets=goals,kind=np.array([q[0] for q in nodes]))
 records['max_link_fractional_strain']=round(max_stretch,6)
 for f,pose in enumerate(frames):
  goal=goals[f];X=history[f]
  # Motor strength is reduced near the roots. Preserve the artist's keyed
  # lean and the target drape; the simulator supplies relative deflection.
  event=f%168;fade=S(event/9)*S((168-event)/12)
  for kind,bones0,start in bundles:
   base=[pose.body(name).copy() for name in bones0]
   for k,name in enumerate(bones0):
    i=start+k
    wanted=V(goal[i+1]-goal[i]);actual=V(X[i+1]-X[i])
    dq=wanted.rotation_difference(actual)
    strength0=nodes[i+1][-1]
    mix={'cloth':.84,'hair':.69,'tendril':.74,'wrist':.81,'jewel':.92,'crest':.9}[kind]
    if kind=='hair' and k==0:mix=.31
    amount=fade*min(mix,math.radians(strength0)/max(dq.angle,.0001))
    adj=arc(q0,dq,amount)
    pose.put(name,adj@base[k],True)
    records['maximum_response_mm'][kind]=round(max(records['maximum_response_mm'].get(kind,0),float(length(X[i+1]-goal[i+1]))),4)
    records['angular_correction_degrees'][kind]=round(max(records['angular_correction_degrees'].get(kind,0),math.degrees(adj.angle)),4)
 (root/'qa'/'secondary.json').write_text(json.dumps(records,indent=1))
 print('SECONDARY',records,flush=True)
compute()
