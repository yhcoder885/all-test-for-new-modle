#pragma once
#include "surface.hpp"
// Optical resolve. Store a source sample's shutter displacement, inverse
// depth and fraction of the sensor pupil it covers. This makes a foreground
// branch occlude its environment in proportion to the time it spent there.
// A complete latent background is rendered under every near branch.
struct Sample {
 V light;
 float dx,dy,w,coverage;
};
struct Surface {
 V s;
 float n;
 inline void add(V c,float k){s+=c*k;n+=k;}
};
vector<Sample> focal,branch;
vector<Surface> layer;
vector<V> rgb;
inline V shadeRay(const Px &v,float x,float y){
 V d=eye.ray(x,y);
 return v.m==WATER?river(eye.o+d/v.w,unit(d),x,y,1.f/v.w):shade(v,x,y,false);
}
void capture(bool treeLayer){
 auto &film=treeLayer?branch:focal;
 film.resize(W*H);
 float norm=1.f/(AA*AA);
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  V c;
  float w=0,dx=0,dy=0,count=0;
  if(!treeLayer&&AA==2){
   int base=2*x+2*y*mainview.nx;
   const Px *p=mainview.buf.data()+base;
   const Px &a=p[0],&b=p[1],&k=p[mainview.nx],&l=p[mainview.nx+1];
   if((a.m==SKY||a.m==STNL||a.m==STNR)&&a.m==b.m&&a.m==k.m&&a.m==l.m){
    float lo=min(min(a.w,b.w),min(k.w,l.w)),hi=max(max(a.w,b.w),max(k.w,l.w));
    if(hi-lo<.0031f*hi+.000001f){
     w=(a.w+b.w+k.w+l.w)*.25f;
     Px v={w,(a.col+b.col+k.col+l.col)*.25f,0,0,a.m};
     c=shadeRay(v,x+.5f,y+.5f);
     V world=eye.o+eye.ray(x+.5f,y+.5f)*(1.f/max(.0001f,w));
     P old=lastEye.project(world);
     film[y*W+x]={c,x+.5f-old.x,y+.5f-old.y,w,1.f};
     continue;
    }
   }
  }
  for(int j=0;j<AA;j++)for(int i=0;i<AA;i++){
   int a=x*AA+i,b=y*AA+j;
   Px &v=mainview.buf[b*mainview.nx+a];
   if(treeLayer&&v.m!=LEAF&&v.m!=TRUNK)continue;
   float px=(a+.5f)/AA,py=(b+.5f)/AA;
   c+=shadeRay(v,px,py);
   w+=v.w;
   if(v.m==WATER||v.m==SKY||v.m==STNL||v.m==STNR||v.m==EARTH){
    // Large triangles may straddle the near plane in the previous shutter
    // sample. Reproject the actual surface point, not its clipped vertices.
    V world=eye.o+eye.ray(px,py)*(1.f/max(.0001f,v.w));
    P l=lastEye.project(world);
    dx+=px-l.x;dy+=py-l.y;
   }else {dx+=v.dx;dy+=v.dy;}
   count++;
  }
  float inv=1.f/max(1.f,count);
  film[y*W+x]={c*inv,dx*inv,dy*inv,w*inv,count*norm};
 }
}
inline void exposePoint(float x,float y,V c,float weight){
 int i=floorf(x),j=floorf(y);
 float f=x-i,g=y-j;
 if(i<0||j<0||i>=W-1||j>=H-1){
  if(i>=-1&&j>=-1&&i<W&&j<H)layer[clamp(j,0,H-1)*W+clamp(i,0,W-1)].add(c,weight);
  return;
 }
 Surface *s=layer.data()+i+j*W;
 float l=(1.f-f)*weight,r=f*weight;
 s[0].add(c,l*(1-g));s[1].add(c,r*(1-g));
 s[W].add(c,l*g);s[W+1].add(c,r*g);
}
void expose(bool treeLayer){
 auto &film=treeLayer?branch:focal;
 if(!treeLayer)rgb.resize(W*H);
 float plane=1.f/eye.focus;
 layer.assign(W*H,Surface{});
 int samples=Q?(Q==1?66:149):28;
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int idx=y*W+x;
  const Sample &s=film[idx];
  if(s.coverage==0)continue;
  float radius=min(W*.033f,eye.aperture*eye.focal*abs(plane-s.w));
  float shutter=shot==0?.488f:shot==2?.84f:.92f;
  float mx=s.dx*shutter,my=s.dy*shutter;
  float speed=sqrtf(mx*mx+my*my);
  float limit=.047f*W;
  if(speed>limit){float f=limit/speed;mx*=f;my*=f;speed=limit;}
  if(speed<.49f&&radius<.44f){
   layer[idx].add(s.light,s.coverage);
   continue;
  }
  int taps=clamp(int(1.f+speed*1.07f+radius*(3.f+radius*.32f+speed*.52f)),3,samples);
  float inv=1.f/taps;
  float weight=s.coverage*inv;
  if(radius<.38f){
   for(int i=0;i<taps;i++){
    float t=(i+.5f)*inv-.5f;
    exposePoint(x+t*mx,y+t*my,s.light,weight);
   }
  }else{
   float seed=randf(idx+31489u),angle=TAU*seed;
   float a=cosf(angle),b=sinf(angle);
   if(radius>5.f)radius*=.95f;
   float q=randf(idx*57u);
   for(int i=0;i<taps;i++){
    float t=(i+.5f)*inv-.5f;
    float r=radius*sqrtf(q);
    exposePoint(x+t*mx+r*a,y+t*my+r*b,s.light,weight);
    float x1=a*(-.7373688780f)-b*.67549029426f;
    b=a*.67549029426f-b*.7373688780f;a=x1;
    q=fract(q+.4142135624f);
   }
  }
 }
 #pragma omp parallel for
 for(int i=0;i<W*H;i++){
  Surface u=layer[i];
  if(treeLayer&&i>=W*2+2&&i<W*H-2*W-2){
   float energy=4.f*u.n;V color=u.s*4.f;
   for(int j:{i-2*W,i-W-1,i-W,i-W+1,i-2,i-1,i+1,i+2,i+W-1,i+W,i+W+1,i+2*W}){energy+=layer[j].n;color+=layer[j].s;}
   u.n=energy/16.f;u.s=color/16.f;
  }
  if(!treeLayer)rgb[i]=u.n>.003f?u.s/u.n:focal[i].light;
  else if(u.n>0)rgb[i]=ler(rgb[i],u.s/u.n,sat(u.n));
 }
}

