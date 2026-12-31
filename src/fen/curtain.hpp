#pragma once
#include "weather.hpp"
// A falling sheet is many related parabolas. The leading lip leaves each
// fracture with its own velocity and breaks into fine light-catching spray.
struct Fountain{
 V start; float width,dir,rate,bend,life,rough;
};
V sprayPath(Fountain a,float t,float offset,float theta){
 float wind=-.27f*t*t*a.bend;
 float free=t*t*(3.82f-.35f*sat(t-2.f));
 float x=t*a.dir+wind;
 float z=a.width*offset*(1.f+.17f*t);
 float turbulence=sq(t)*a.rough;
 float turn=theta+.74f*t;
 return a.start+V(x+.63f*turbulence*sinf(turn),-free-1.18f*t,z+.61f*turbulence*cosf(.71f*turn));
}
void vapor(V p,float size,V color,float density){
 P a=eye.project(p);
 if(a.z<.3f)return;
 float radius=eye.focal*size/a.z;
 if(radius<.3f)return;
 float inverse=1.f/(radius*radius);
 int x0=max(0,int(a.x-radius)),x1=min(W-1,int(ceilf(a.x+radius)));
 int y0=max(0,int(a.y-radius)),y1=min(H-1,int(ceilf(a.y+radius)));
 for(int y=y0;y<=y1;y++){
  float k=1.f-sq(y+.5f-a.y)*inverse;
  if(k<=0)continue;
  for(int x=x0;x<=x1;x++){
   float m=k-sq(x+.5f-a.x)*inverse;
   if(m<=0)continue;
   int i=y*W+x;
   float depth=sm(-size,size*.73f,1.f/max(focal[i].w,.00061f)-a.z);
   float alpha=density*depth*m*m;
   rgb[i]=ler(rgb[i],color,alpha);
  }
 }
}
void fountain(int side,float z,float span,float rate,int seed){
 Section shell(z,side);
 V source=shell.point(z,1.f)-V(side*.77f,0,0)+up*1.13f;
 if(!onscreen(source-up*25.f,47.f))return;
 R rng(seed);
 int n=int(2691*rate);
 float angle=T*.91f+seed*.048f;
 V sky=V(.588f,.72f,.706f)*(1.f+air.flash*.48f);
 V shaded=V(.202f,.237f,.245f)*(1.f+air.flash*.54f);
 Fountain a={source,span,-side*rng.f(.86f,1.61f),rate,rng.f(.61f,1.14f),rng.f(3.12f,4.13f),rng.f(.059f,.113f)};
 for(int i=0;i<n;i++){
  float age=a.life*fract((T+rng()*a.life)/a.life);
  float u=age/a.life;
  float fall=sm(.0f,.057f,u)*sm(1.f,.48f,u);
  float k=rng.s();
  float theta=4.f*k+angle-age*.91f+rng.s()*.611f;
  float speed=rng.f(.81f,1.33f);
  Fountain b=a;
  b.start+=V(.19f*rng.s(),.16f*rng.s(),.33f*rng.s());
  b.dir+=.22f*k+.43f*rng.s();
  b.rough*=rng.f(.51f,1.53f);
  V p=sprayPath(b,age,k,theta);
  float dist=len(p-eye.o);
  if(dist<2.f)continue;
  float far=sat(131.f/dist);
  float bright=.83f+.29f*nf(k*3.13f,theta+1.19f);
  float light=sat(.09f+1.27f*u);
  V tint=ler(sky,shaded,light)*bright;
  if(i%18==0){
   float mix=.079f*fall*far*bright;
   float radius=(.51f+2.48f*u)*speed;
   vapor(p,radius,tint,mix);
  }
  if(i%42==0){
   float k=age+rng.f(.07f,.94f);
   V spray=p+V(-k*k*.53f,.7f*rng.s()*k,.97f*rng.s()*k);
   vapor(spray,speed*(2.19f+2.31f*u),tint,.056f*fall*bright*far);
  }
  V next=sprayPath(b,age+.083f*speed,k,theta);
  P head=eye.project(p),tail=eye.project(next);
  float radius=eye.focal/dist*rng.f(.083f,.239f);
  streak(head,tail,radius,tint,.087f*far*fall*bright);
 }
}
void falls(){
 if(shot<3)return;
 fountain(-1,63.5f,1.67f,.93f,149);
 fountain(1,81.1f,2.45f,1.69f,325);
 fountain(1,85.9f,1.07f,.53f,465);
 fountain(-1,94.4f,3.06f,1.66f,372);
 fountain(-1,98.1f,.54f,.79f,533);
 fountain(1,109.1f,1.21f,.49f,983);
 fountain(-1,112.1f,2.14f,1.17f,353);
 fountain(1,135.4f,2.94f,1.36f,931);
 fountain(1,139.6f,2.1f,.89f,313);
 fountain(-1,155.2f,3.17f,1.6f,54);
 fountain(1,165.2f,1.91f,.97f,613);
 fountain(-1,191.6f,2.53f,1.31f,203);
 fountain(1,201.8f,2.96f,.68f,38);
}

