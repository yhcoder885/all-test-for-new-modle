#pragma once
#include "glass.hpp"
// A few torn leaves give the rift a nearby point of reference. Paths have
// ballistic launch and a tumbling lift component in the crosswind.
void loose(){
 if(shot<3)return;
 int n=shot==4?119:31;
 for(int j=0;j<n;j++){
  R r(j*917u+719u);
  float t0=shot==4?r.f(16.32f,20.81f):r.f(11.19f,16.71f);
  float t=T-t0;
  if(t<0||t>3.7f)continue;
  float z=r.f(4.f,39.f);
  float size=r.f(.081f,.197f);
  float phi=r()*TAU,rate=r.f(8.1f,16.7f);
  float bias=r.f(.61f,1.26f);
  V start=shot==4?V(.51f*z,2.41f+z*.38f,31.f+z):V(.46f*z,.85f,23.f+z);
  float speed=shot==4?r.f(7.6f,13.24f):r.f(4.6f,8.4f);
  auto state=[&](float t){
   float lift=shot==4?t*(13.1f-.89f*t):t*(5.9f-1.61f*t);
   float drag=(.85f*t+.32f*t*t);
   return start+V(-drag*speed+.24f*sinf(rate*t*.62f+phi),lift*bias+.21f*sinf(rate*t*.48f+phi),-t*(1.2f+1.79f*bias));
  };
  float appear=sm(0.f,.37f,t)*sm(3.7f,3.15f,t);
  V p=state(t);
  if(p.y<=.31f||!onscreen(p,.68f))continue;
  V tint=ler(V(.034f,.061f,.029f),V(.114f,.143f,.052f),r());
  float lum=sm(-.93f,.67f,sinf(rate*t+phi));
  float phase=t*rate+phi;
  float length=size*(.78f+.28f*abs(sinf(phase*.66f)));
  float alpha=appear*(.41f+.51f*lum);
  for(int k=0;k<7;k++){
   float f=k/6.f;
   float age=t+.48f*dt*(f-.5f);
   V o=state(age);
   V along=unit(V(cosf(phase),sinf(phase),.43f*cosf(phase*1.98f)));
   P b=eye.project(o-along*length),a=eye.project(o+along*length);
   float w=max(.64f,eye.focal/a.z*length*(.17f+.33f*abs(cosf(phase*.63f))));
   V c=tint*(.53f+.68f*lum);
   streak(a,b,w,c,alpha*.34f);
  }
 }
}

