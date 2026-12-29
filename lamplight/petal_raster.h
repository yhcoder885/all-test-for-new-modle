#pragma once
#include "path.h"
namespace fieldwork {
namespace petal_raster {
// Each corolla gets its own four depth samples. Smaller petal tips thus
// cover a fractional pixel without switching their geometry or colour as
// the lens moves past. Memory follows the on-screen blossom footprint.
struct Patch {
 int x0,y0,w,h;
 bool active;
 vector<Pixel> samples;
 void begin(V p,F radius){
  int x1=min(W,int(ceilf(p.x+radius+1))),y1=min(H,int(ceilf(p.y+radius+1)));
  x0=max(0,int(floorf(p.x-radius)));y0=max(0,int(floorf(p.y-radius)));
  w=2*(x1-x0);h=2*(y1-y0);
  active=w>0&&h>0;
  if(!active)return;
  size_t count=size_t(w)*h;
  if(samples.size()<count)samples.resize(count);
  fill_n(samples.data(),count,Pixel{{},1.e7f});
 }
 inline Node offset(Node a)const{
  a.p.x=2*(a.p.x-x0)+.5f;
  a.p.y=2*(a.p.y-y0)+.5f;
  return a;
 }
 inline void triangle(Node a,Node b,Node c){
  if(min({a.p.z,b.p.z,c.p.z})<.016f)return;
  if(a.p.y>b.p.y)swap(a,b);
  if(b.p.y>c.p.y)swap(b,c);
  if(a.p.y>b.p.y)swap(a,b);
  int i0=max(0,int(ceilf(a.p.y))),i1=min(h,int(ceilf(c.p.y)));
  if(i0>=i1)return;
  F v0=1/max(1e-6f,c.p.y-a.p.y),v1=1/max(1e-6f,b.p.y-a.p.y),v2=1/max(1e-6f,c.p.y-b.p.y);
  for(int i=i0;i<i1;++i){
   F t=(i-a.p.y)*v0;
   V l=mix(a.p,c.p,t);C x=mix(a.c,c.c,t);
   F k=i<b.p.y?(i-a.p.y)*v1:(i-b.p.y)*v2;
   V r=i<b.p.y?mix(a.p,b.p,k):mix(b.p,c.p,k);
   C y=i<b.p.y?mix(a.c,b.c,k):mix(b.c,c.c,k);
   if(l.x>r.x){swap(l,r);swap(x,y);}
   int j0=max(0,int(ceilf(l.x))),j1=min(w,int(ceilf(r.x)));
   if(j0>=j1)continue;
   F inv=1/max(1e-6f,r.x-l.x);
   auto dest=samples.data()+w*i;
   for(int j=j0;j<j1;j++){
    F u=(j-l.x)*inv,z=mix(l.z,r.z,u);
    if(z<dest[j].z)dest[j]={mix(x,y,u),z};
   }
  }
 }
 inline void panel(Node p,Node q,Node r,Node s){
  if(!active)return;
  p=offset(p);q=offset(q);r=offset(r);s=offset(s);
  triangle(p,q,r);triangle(r,s,p);
 }
 inline void face(V p,V q,V r,V s,C a,C b,C c,C d){
  panel(nd(p,a),nd(q,b),nd(r,c),nd(s,d));
 }
 void resolve(){
  if(!active)return;
  for(int j=0;j<h;j+=2)for(int i=0;i<w;i+=2){
   auto p=samples.data()+w*j+i;
   int n=(y0+j/2)*W+x0+i/2;
   F z=field[n].z;
   F front=min(min(p[0].z,p[1].z),min(p[w].z,p[w+1].z));
   if(front>=z)continue;
   C radiance{};F count=0;
   auto add=[&](Pixel px){if(px.z<z){radiance+=px.col;count+=1;}};
   add(p[0]);add(p[1]);add(p[w]);add(p[w+1]);
   put(n,front,radiance/count,.25f*count);
  }
 }
};
Patch bloom;
} // petal_raster
} // fieldwork
