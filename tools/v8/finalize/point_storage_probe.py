"""Measure physically evaluated signed GLB point trajectories and reversible time/seam payload sizes: not an authoring output."""
import argparse,json,collections,zstandard,os,time,hashlib
from pathlib import Path
import numpy as np
from optimize_exact import GLB,channels,checksum,SRC

def xyz(d):
 x=d.astype('i4').view('f4');return x

def clip_buffers(g):
 z=g.j;N=[]
 for i,q in enumerate(z['nodes']):
  ex=q.get('extras',{});k=ex.get('V8CanonicalLayerIndex')
  if k is None:continue
  m=z['meshes'][q['mesh']];p,=m['primitives'];v=ex['V8OriginalVertexIds'];x=np.concatenate([g.arr(p['attributes'][x]).reshape(-1,3)for x in ('POSITION','NORMAL')],axis=1); assert len(v)==len(x)
  dd=np.stack([np.concatenate([g.arr(t[s]).reshape(-1,3)if s in t else np.zeros((len(v),3),'f4')for s in ('POSITION','NORMAL')],axis=1).reshape(-1)for t in p['targets']]);N.append((k,i,np.array(v),x,dd))
 return N

def true_local(g,N,A):
 c=channels(g.j,A);a0=next(iter(c.values()));F=len(g.arr(a0['input']));frames={}
 for k,i,inds,base,dd in N:
  s=c[(i,'weights')];F0=len(g.arr(s['input']));w=g.arr(s['output']).reshape(F0,-1);assert F==F0
  z=(base.reshape(1,-1)+(w.astype('f8')/65535.)@dd.astype('f8')).reshape(F,len(inds),6).astype('<f4');frames[i]=z
 return F,frames

def codec(U,z,axis=0):
 # Arithmetic modulo 2^32 on IEEE-754 words; every predictor path reversible; MSB byte-plane independent sample.
 V=np.ascontiguousarray(np.moveaxis(U,axis,-1)); V1=np.diff(V,axis=-1,prepend=np.zeros_like(V[...,:1]));V2=np.diff(V1,axis=-1,prepend=np.zeros_like(V[...,:1]));sizes=[]
 for X in [V,V1,V2]:
  # Zigzag integer difference before byte-plane shuffle preserves high bits only where physically active.
  if X is not V:X=(X<<1)^((X.view('i4')>>31).view('u4'))
  M=np.ascontiguousarray(X.view('u1').reshape(-1,4).T);sizes.append(len(z.compress(M)))
 return sizes

def run(a):
 g=GLB(a.input);assert checksum(a.input)==SRC;N=clip_buffers(g);z=zstandard.ZstdCompressor(level=5);rr={};rows=[]
 for A in g.j['animations']:
  name=A['name'].split(' | ')[-1];F,u=true_local(g,N,A);r={};data={};sx={};sx2={};own={};tracked=collections.defaultdict(set)
  for k,i,v,_,_ in N:
   U=u[i].view('u4');ids0=tracked[k];new=[];seams=[]
   for n,id in enumerate(v):
    if id in ids0:seams.append(n)
    else:ids0.add(id);new.append(n);own[k,id]=U[:,n,:]
   if new:data.setdefault(k,[]).append(U[:,new,:]);
   if seams:
    su=U[:,seams,:]-np.stack([own[k,v[n]] for n in seams],axis=1);sx.setdefault(k,[]).append(su);sx2.setdefault(k,[]).append(su^0)
  tt={};params=[]
  for k,l in data.items():
   v=np.concatenate(l,axis=1);w=np.concatenate(sx[k],axis=1) if k in sx else np.zeros((F,0,6),'u4');c=[]
   for label,sl in [('P',slice(0,3)),('N',slice(3,6))]:
    x=v[:,:,sl];y=w[:,:,sl];c.append(dict(kind=label,raw=x.nbytes+y.nbytes,unique_core=codec(x,z),seam_residual=codec(y,z),seam_exact=int((y==0).sum()),seam_total=y.size))
   tt[k]=c
  def add(x):return sum(sum(min(e[k]) for e in groups)for groups in tt.values()for k in x)
  d=dict(F=F,raw=sum(x.nbytes for x in u.values()),zones=tt,exact_f32_best_size=add(['unique_core','seam_residual']));r.update(d);rr[name]=r;print('EXACT F32 ACTUAL POSITION+NORMAL',name,F,d['raw'],d['exact_f32_best_size'],flush=True)
  a.report.write_text(json.dumps({'sha256':checksum(a.input),'clip_results':rr,'sum':sum(q['exact_f32_best_size']for q in rr.values())},indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('--report',type=Path,required=True);run(p.parse_args())
