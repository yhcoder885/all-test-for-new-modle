#pragma once
#include "optics.hpp"
// Droplets in three interleaved air volumes. The velocity is evaluated in
// metres before projection and each streak spends its shutter interval in
// front of the depth buffer, including the bent reeds and twig silhouettes.
float coverageAt(int i,float z){
 float tr=sat(1.f+(1.f-focal[i].w*z)*28.f);
 if(shot==2&&branch[i].coverage>.0f&&branch[i].w*z>1.f)
  tr*=1.f-.94f*branch[i].coverage;
 return tr;
}
inline void rainPixel(int x,int y,float z,V c,float q){
 if(unsigned(x)>=unsigned(W)||unsigned(y)>=unsigned(H)||q<=0)return;
 int i=y*W+x;
 float weight=sat(coverageAt(i,z)*q);
 rgb[i]=ler(rgb[i],c,weight);
}
void streak(P a,P b,float dia,V c,float alpha){
 if(a.z<=.063f||b.z<=.063f)return;
 float dx=b.x-a.x,dy=b.y-a.y;
 float len=sqrtf(dx*dx+dy*dy);
 if(len<.02f)return;
 float r=max(.63f,dia*.49f);
 float gain=alpha*min(1.f,dia*.79f);
 bool hor=fabsf(dx)>fabsf(dy);
 float u=hor?a.x:a.y,v=hor?a.y:a.x;
 float du=hor?dx:dy,dv=hor?dy:dx;
 if(du<0){u+=du;v+=dv;du=-du;dv=-dv;swap(a,b);}
 int range=hor?W:H;
 int i0=max(0,int(floorf(u))),i1=min(range-1,int(ceilf(u+du)));
 float inv=1.f/du;
 float width=r*len*inv+.52f;
 float invr=1.f/width;
 for(int i=i0;i<=i1;i++){
  float t=sat((i+.5f-u)*inv);
  float d=v+t*dv;
  float k=gain*(.36f+.64f*(4.f*t*(1.f-t)));
  float z=ler(a.z,b.z,t);
  int j0=int(floorf(d-width)),j1=int(ceilf(d+width));
  for(int j=j0;j<=j1;j++){
   float m=1.f-abs((j+.5f)-d)*invr;
   if(m<=0)continue;
   float g=k*m*m*(3.f-2.f*m);
   if(hor)rainPixel(i,j,z,c,g);else rainPixel(j,i,z,c,g);
  }
 }
}
float wrap(float x,float l){return x-l*floorf(x/l+.5f);}
void rain(){
 float shutter=.46f*dt;
 float strength=shot==2?.65f:shot==4?.64f:.89f;
 float U=T+.051f*eye.o.x;
 float gust=.26f*sinf(2.79f*U)+.11f*sinf(5.48f*U);
 float pressure=.23f*bell(U,2.74f,.58f)+.41f*bell(U,5.42f,.71f)+.62f*bell(U,14.46f,.53f)+.36f*bell(U,19.63f,.57f);
 for(int band=0;band<3;band++){
  int count=band==0?31500:band==1?23100:11500;
  float size=band==0?77.f:band==1?29.f:10.f;
  float range=size*.49f;
  
  for(int i=0;i<count;i++){
   R r(14637u+i*637u+72319u*band);
   float phase=r()*TAU;
   float speed=r.f(.63f,1.23f);
   float fall=(4.21f+3.83f*r())*speed;
   float fx=r.f(3.14f,6.67f)*(.42f+.58f*speed);
   float fz=r.f(.94f,2.18f);
   V birth=r.ball()*(size*.5f);
   float theta=3.22f*T+phase;
   float sinp=sinf(theta),cosp=cosf(theta);
   V displacement(-fx*T+.44f*sinf(2.79f*U)+.242f*sinp,-fall*T+.071f*cosp,-fz*T+.161f*sinp);
   V offset=birth+displacement-eye.o;
   V v(wrap(offset.x,size),wrap(offset.y,size),wrap(offset.z,size));
   float rad2=dot(v,v);
   if(rad2>range*range||rad2<.072f||dot(v,eye.f)<.13f)continue;
   float rad=sqrtf(rad2);
   float cloud=sm(range,range*.74f,rad)*sm(.27f,.86f,rad);
   if(band!=2)cloud*=sm(size*.065f,size*.17f,rad);
   V p=eye.o+v;
   if(p.y<.012f)continue;
   V velocity(-fx+1.23f*cosf(2.79f*U)+.78f*cosp,-fall-.229f*sinp,-fz+.519f*cosp);
   P a=eye.project(p);
   if(a.x<-.12f*W||a.x>1.12f*W||a.y<-.28f*H||a.y>1.28f*H)continue;
   P b=lastEye.project(p-velocity*shutter);
   float projected=eye.focal/a.z;
   float physical=projected*r.f(.00106f,.00242f)*(band==0?2.96f:band==1?1.72f:1.f);
   float pupil=abs(1.f/a.z-1.f/eye.focus)*eye.focal*eye.aperture;
   float dia=sqrtf(physical*physical+1.11f*pupil*pupil);
   float fade=cloud*max(.29f,physical/dia);
   float bright=r.f(.46f,1.11f)*(1.f+pressure+.37f*gust);
   V c=V(.424f,.537f,.543f)*(bright+air.flash*.32f);
   float alpha=fade*r.f(.076f,.244f)*(1+pressure)*strength;
   if(band==0)alpha*=.71f;
   if(band==2)alpha*=.63f;
   if(band>0&&i%31==0){c*=1.71f;alpha*=1.12f;}
   streak(a,b,dia,c,alpha);
  }
 }
}
void impact(V o,float phase,float energy,R &r){
 P p=eye.project(o);
 if(p.z<.28f||p.z>17.f||p.x<-.06f*W||p.x>1.06f*W||p.y<-.09f*H||p.y>1.09f*H)return;
 float time=phase*.21f;
 for(int j=0;j<7;j++){
  float angle=r()*TAU;
  float radius=r.f(.11f,.48f);
  V speed=V(cosf(angle)*radius-.123f,r.f(.38f,.89f),sinf(angle)*radius)*energy;
  V prev=o+speed*time-up*(4.904f*time*time);
  float tt=time+.013f;
  V next=o+speed*tt-up*(4.904f*tt*tt);
  if(next.y<o.y)continue;
  P a=eye.project(prev),b=lastEye.project(next);
  float size=eye.focal/p.z*r.f(.0013f,.00278f);
  V tint=V(.434f,.513f,.507f)*r.f(.74f,1.27f);
  streak(a,b,max(.48f,size),tint,.26f*(1.f-phase));
 }
}
void sprayback(){
 if(shot>2)return;
 for(int i=0;i<1358;i++){
  R r(i*1237u+6683u);
  float z=r.f(-5.7f,34.f);
  if(z<eye.o.z-.67f||z>eye.o.z+19.f)continue;
  float x=pathX(z)+r.s()*.457f;
  bool land=i>571;
  float y=deck(z)+.011f;
  if(!land){
   x+=r.s()*5.f;
   if(ground(x,z)>-.022f||abs(x-pathX(z))<.63f)continue;
   y=0;
  }
  float clk=T*r.f(.71f,1.97f)+r();
  float timer=fract(clk);
  if(timer>.51f)continue;
  float amplitude=r.f(.61f,1.43f);
  impact(V(x,y,z),timer/.51f,amplitude,r);
 }
}

