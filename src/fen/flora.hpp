#pragma once
#include "raster.hpp"
// A shared moving wind front sets the mean bend. Longer stems and branches respond
// later and retain the smaller high frequency perturbations at the tips.
inline float front(float x,float z,float t){
 float h=t+.095f*x+.041f*z;
 return 1.f+.57f*bell(h,2.72f,.64f)+.72f*bell(h,6.03f,.79f)+.65f*bell(h,10.74f,.58f)+.45f*bell(h,15.95f,1.26f)+.75f*bell(h,20.2f,.82f);
}
struct Gust{
 float lean,turn,torque;
};
inline Gust gust(float x,float z,float t){
 float r=x+7.21f*t,k=z+1.43f*t;
 float g=front(x,z,t);
 float smooth=.56f*nf(r*.323f,k*.275f)+.23f*nf((x+5.86f*t)*.73f,k*.631f)+.131f*sinf(x*2.71f+z*.51f+12.7f*t+.62f*nf(x,z));
 float l=1.13f*g+.56f*smooth+.23f*nf(x*.103f+t*.84f,z*.144f);
 return {l,-.21f+.37f*nf(x*.138f+t*.63f,z*.188f)+.089f*sinf(t*4.7f+z),smooth};
}
struct Reeds {
 V p;
 float ht;
 V col;
 Gust now,old;
 int lod;
};
inline V bendV(float rad,float turn){return V(-sinf(rad)*cosf(turn),cosf(rad),sinf(rad)*sinf(turn));}
void blade(const Reeds &clump,R &r,float k,bool plume){
 float phi=r()*TAU;
 V p=clump.p+V(cosf(phi),0,sinf(phi))*r.f(.006f,.083f);
 float h=clump.ht*r.f(.67f,1.25f)*(plume?1.54f:1.f);
 float width=h*r.f(.0054f,.0124f)*k;
 float splay=r.f(.04f,.83f);
 float curl=r.f(.89f,1.45f);
 float shift=r.f(-.17f,.123f);
 float turn=r.s()*.28f;
 float orient=phi+.22f*r.s();
 float twist=r.f(-.93f,1.03f);
 float beat=13.8f*T+r()*TAU+.19f*p.x;
 float flutter=.011f*sinf(beat);
 float flutter0=.011f*sinf(beat-13.8f*dt);
 float m=clump.now.lean*curl+shift,mo=clump.old.lean*curl+shift;
 float ta=clump.now.turn+turn,tb=clump.old.turn+turn;
 V ds=V(cosf(phi),0,sinf(phi))*splay;
 V tint=clump.col*r.f(.78f,1.25f);
 V walk=p,walk0=p;
 int n=clump.lod==0?5:clump.lod==1?3:2;
 float inv=1.f/n;
 A a,b;
 V upper,upperV;
 float colourBias=r.s()*.14f;
 for(int i=0;i<=n;i++){
  float u=i*inv;
  float v=(i-.5f)*inv;
  float q=.095f+1.21f*v-.22f*v*v;
  float e=plume?.68f:1.f;
  V dir=unit(bendV(min(2.28f,m*q*e),ta)+ds*(.41f+.79f*v));
  if(i){
   V dir0=unit(bendV(min(2.28f,mo*q*e),tb)+ds*(.41f+.79f*v));
   walk+=dir*(h*inv);walk0+=dir0*(h*inv);
  }
  float angle=orient+twist*u;
  V side=norm(dir,V(sinf(angle),.2f,cosf(angle)));
  V side0=side*(width*((1-.89f*u)*(1+.73f*u)));
  V q1=walk+V(0,flutter*u*u*h,0),q0=walk0+V(0,flutter0*u*u*h,0);
  V vel=(q1-q0)/dt;
  V nrm=cross(side,dir);
  float crest=sq(abs(nrm.y)*.68f+.48f);
  float shine=sq(sq(sq(max(0.f,abs(nrm.y*.85f-nrm.z*.48f+nrm.x*.13f)))))+sq(sq(abs(side.z)))*.26f;
  float bright=((.038f+u*(.24f+.79f*crest)+colourBias*u*u)*(.84f+.33f*u));
  V c=tint*bright+V(.133f,.162f,.158f)*(shine*u*u);
  A x(q1+side0,c*1.119f,vel),y(q1-side0,c*.865f,vel);
  if(i){if(i==n)tri(a,b,{q1,c,vel},HERB);else face(a,b,y,x,HERB);}
  a=x;b=y;upper=q1;upperV=vel;
 }
 if(plume){
  float l=.17f*h;
  V dir=bendV(min(1.89f,m*.88f),ta);
  V end=upper+dir*l-up*(.022f*h);
  V edge=norm(dir,eye.f)*(.008f*h);
  V seed=ler(V(.189f,.182f,.122f),V(.224f,.236f,.129f),r());
  tri({upper,seed*.66f,upperV},{upper+dir*l*.45f+edge,seed,upperV},{end,seed*1.3f,upperV},SPIRE);
  tri({upper,seed*.66f,upperV},{upper+dir*l*.55f-edge,seed*.89f,upperV},{end,seed,upperV},SPIRE);
 }
}
void meadow(){
 if(shot==4)return;
 // Density bands live at fixed coordinates for the entire take, including unseen
 // geometry behind the camera and wet banks reflected in the river.
 float lim=shot==3?58.f:44.f;
 float lo=shot==0?-8:shot==1?2:shot==2?13:19;
 for(int band=0;band<4;band++){
  float tile[]={.138f,.204f,.31f,.472f};
  float radius[5]={0.f,7.7f,14.2f,26.f,95.f};
  V fixed=shot==0?V(-1.8f,0,-1):shot==1?V(.74f,0,8.1f):shot==2?V(-1.75f,0,17.65f):V(-1.2f,0,23.51f);
  float step=tile[band];
  float r=radius[band+1];
  int xmin=floorf((fixed.x-r)/step),xmax=ceilf((fixed.x+r)/step);
  int zmin=floorf(max(lo,fixed.z-r)/step),zmax=ceilf((fixed.z+min(lim,r))/step);
  for(int j=zmin;j<=zmax;j++)for(int i=xmin;i<=xmax;i++){
   R rng(coord(i,j)+194u+band*209827u);
   float x=(i+rng())*step,z=(j+rng())*step;
   float d=sqrtf(sq(x-fixed.x)+sq(z-fixed.z));
   if(d<radius[band]||d>radius[band+1]||abs(x)>44.f)continue;
   if(!onscreen(V(x-.42f,.86f,z),1.78f))continue;
   float pd=abs(x-pathX(z));
   if(pd<.655f)continue;
   float y=ground(x,z);
   if(y<-.13f-.14f*rng())continue;
   float moist=sm(-.14f,.13f,y);
   float b=nf(x*.93f,z*.93f),c=nf(x*.29f,z*.24f),v=nf(x*3.4f,z*3.4f);
   float h=(.935f+.215f*b+.27f*c+.098f*v)*(.61f+.39f*moist)*(.35f+.65f*sm(.53f,1.3f,pd))*rng.f(.9f,1.21f);
   float pl=sm(.97f,.19f,moist)*.031f+.051f*sm(.19f,.84f,b);
   V p(x,y-.028f,z);
   float variation=.45f+.31f*c+.13f*v+.19f*b;
   V color=ler(V(.021f,.067f,.037f),V(.118f,.238f,.079f),sat(variation))*(.93f+.18f*rng.s()+.18f*v+.22f*c);
   float shade=sm(1.1f,5.6f,sqrtf(sq(x-willow.x)+sq(z-willow.z)));
   float root=sqrtf(sq(x-willow.x)+sq(z-willow.z));
   h*=.09f+.91f*sm(.58f,1.82f,root);
   color*=.49f+.59f*shade;
   float t=T-.078f*h;
   Reeds cl{p,h,color,gust(x,z,t),gust(x,z,t-dt),band};
   int blades[]={13,11,8,6};
   float width[]={1.f,1.81f,2.79f,4.1f};
   for(int k=0;k<blades[band];k++)blade(cl,rng,width[band],k==0&&rng()<pl);
  }
 }
}
