#pragma once
#include "curtain.hpp"
// The filter is a second, very shallow refracting surface. Each track is
// formed by a bead stretching on impact, pinning in place, then spilling from
// one adhesion site to the next. It leaves a broken capillary trail.
struct Drop {
 float x,y,t0,rad,fall,sweep;
};
static Drop beads[]={
 {.827f,.114f,-.27f,.012f,.48f,-.038f},
 {.108f,.319f,.63f,.017f,.74f,-.078f},
 {.711f,.055f,1.28f,.013f,.71f,-.04f},
 {.508f,.438f,2.62f,.009f,.76f,-.061f},
 {.318f,.094f,2.76f,.016f,.81f,-.108f},
 {.917f,.185f,3.47f,.018f,.95f,-.062f},
 {.739f,.411f,4.08f,.013f,.81f,-.058f},
 {.236f,.272f,5.31f,.015f,.89f,-.079f},
 {.912f,.213f,5.83f,.021f,.79f,-.043f},
 {.386f,.039f,7.14f,.009f,.66f,-.084f},
 {.154f,.115f,7.76f,.019f,1.f,-.069f},
 {.864f,.142f,9.72f,.014f,.81f,-.079f},
 {.547f,.328f,10.68f,.01f,.83f,-.136f},
 {.111f,.222f,11.38f,.012f,.79f,-.072f},
 {.829f,.287f,12.17f,.023f,.95f,-.119f},
 {.271f,.57f,13.94f,.015f,.92f,-.14f},
 {.615f,.103f,14.18f,.008f,.71f,-.047f},
 {.43f,.121f,15.32f,.012f,.71f,-.083f},
 {.764f,.071f,16.41f,.014f,.91f,-.153f},
 {.067f,.063f,17.71f,.012f,.66f,-.067f},
 {.928f,.361f,18.34f,.021f,.81f,-.118f},
 {.512f,.17f,19.32f,.019f,.93f,-.104f},
 {.406f,.11f,19.67f,.014f,.91f,-.113f},
 {.718f,.239f,20.71f,.021f,.92f,-.151f}
};
vector<V> base;
inline V lensSample(float x,float y){
 x=clamp(x,0.f,W-1.01f);y=clamp(y,0.f,H-1.01f);
 int i=int(x),j=int(y);
 const V *p=base.data()+j*W+i;
 float u=x-i,v=y-j;
 return ler(ler(p[0],p[1],u),ler(p[W],p[W+1],u),v);
}
void bead(float x,float y,float rx,float ry,float tilt,float alpha,float uneven){
 if(alpha<=.001f||rx<.2f||ry<.26f)return;
 float radius=rx*1.86f+ry*abs(tilt);
 int x0=max(0,int(x-radius)),x1=min(W-1,int(x+radius+1.f));
 int y0=max(0,int(y-ry*1.67f)),y1=min(H-1,int(y+ry*1.67f));
 V skylight=V(.311f,.379f,.382f)*(1+air.flash);
 for(int j=y0;j<=y1;j++){
  float dy=(j+.5f-y)/ry;
  for(int i=x0;i<=x1;i++){
   float dx=(i+.5f-x-tilt*dy*ry)/rx;
   float edge=sqrtf(dx*dx+dy*dy);
   if(edge>1.39f)continue;
   edge+=uneven*nf(dx*2.76f+dy*.73f,dy*2.13f+x*.024f);
   float disp=1.f-sm(.59f,1.33f,edge);
   float rim=bell(edge,.84f,.22f);
   if(disp<=0)continue;
   float dx1=dx*rx*(1.8f+rim*.94f),dy1=dy*ry*(1.57f+rim*.6f);
   float u=i-dx1,v=j-dy1-ry*.46f;
   V light=lensSample(u,v)*.27f;
   for(int k=0;k<6;k++){
    float phi=k*TAU/6.f;
    light+=lensSample(u+rx*.94f*cosf(phi),v+ry*.89f*sinf(phi))*.122f;
   }
   float s=sm(-.46f,.88f,dy-.21f*dx);
   light=ler(light,skylight,.118f*s);
   float bright=bell(dy,.62f,.28f)*bell(dx,.14f,.53f);
   float dark=bell(dy,-.62f,.27f)*bell(dx,-.28f,.59f);
   light*=1.f-.27f*rim-.24f*dark;
   light+=skylight*(bright*.39f+rim*.018f);
   int index=j*W+i;
   rgb[index]=ler(rgb[index],light,sat(alpha*disp));
  }
 }
}
void filter(){
 base=rgb;
 for(auto &a:beads){
  float age=T-a.t0;
  if(age<-.019f||age>3.18f)continue;
  float k=max(0.f,age);
  auto travel=[&](float t){
   return .17f*sm(-.006f,.143f,t)+.21f*sm(.21f,.57f,t)+.45f*sm(.61f,1.23f,t)+.94f*sm(1.08f,1.9f,t)+.29f*t;
  };
  auto position=[&](float t){
   float d=travel(t);
   float x=a.x+a.sweep*(.72f*d+.17f*sm(0,.29f,t))+.004f*nf(6.7f*d,a.t0*1.43f);
   float y=a.y+a.fall*d+.008f*nf(7.7f*d,43.16f+a.t0);
   return V(x*W,y*H,0);
  };
  V p=position(k),last=position(max(.0f,k-dt));
  float tilt=clamp((p.x-last.x)/max(.46f,p.y-last.y),-.78f,.67f);
  float splat=bell(k,.06f,.059f);
  float broad=sm(-.013f,.08f,age);
  float rad=H*a.rad*(.69f+.36f*broad+.19f*splat-.17f*sm(.31f,1.1f,k));
  float stretch=1.11f+.28f*sat((p.y-last.y)*.087f)+.33f*splat;
  R r(uint(a.t0*41.f+14.f));
  for(int i=0;i<31;i++){
   float t=i*.064f+.047f*r();
   if(t>age)continue;
   V q=position(t);
   float e=r.f(.081f,.313f);
   float opacity=.34f*sm(1.76f,.031f,age-t);
   bead(q.x+r.s()*.41f*rad,q.y,rad*e,rad*e*1.55f,tilt,opacity,.13f);
  }
  bead(p.x,p.y,rad,rad*stretch,tilt,.71f*sm(-.016f,.038f,age),.069f+.14f*splat);
  for(int i=0;i<4;i++){
   float phase=r()*TAU,d=r.f(.81f,3.03f)*rad*(1.3f-.4f*splat);
   float radius=rad*r.f(.067f,.32f);
   V q=position(k*.43f);
   bead(q.x+d*cosf(phase),q.y+d*sinf(phase),radius,radius*1.24f,-.25f,.43f*broad*sm(2.69f,.56f,age),.07f);
  }
 }
}

