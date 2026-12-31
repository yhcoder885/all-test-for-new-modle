#pragma once
#include "surge.h"

Camera take(const Film& f,float offset=0){
 float t=f.t+offset,g=f.g+offset;
 V p;float tilt=0,pan=0,roll=0,F=68;
 auto noiseBand=[&](float seed,float hz){
  return noise(t*hz+32.54f,seed*.87f)+.35f*noise(t*2.04f*hz+17.17f,seed);
 };
 float gust=.56f+.47f*noiseBand(12.3f,.79f);
 float body=0;
 if(f.shot==0){
  float st=t*12.82f-1.4f+.26f*sinf(t*4.f);
  p=V(-.07f+.103f*cosf(st*.5f),8.96f+t*.287f+.064f*sinf(st),-.41f+t*1.53f-.056f*cosf(st));
  tilt=-44.f+9.f*smooth(.02f,1.06f,t)+20.f*smooth(1.31f,2.08f,t)+.71f*sinf(st+1.87f);
  pan=8.f-16.f*smooth(0.f,1.36f,t)+6.f*smooth(1.23f,2.23f,t);
  roll=-6.f+9.8f*smooth(.46f,1.63f,t)-3.2f*smooth(1.55f,2.f,t)+.64f*cosf(st*.5f);
  F=77.4f;
  body=1.f;
 }else if(f.shot==1){
  float dz=1.726f*t-.105f*t*t+.081f*sinf(t*1.85f);
  float st=9.14f*dz+.25f*sinf(t*3.5f);
  float kick=1.f-.91f*smooth(3.f,4.92f,t);
  p=V(-.15f+.12f*dz+.085f*cosf(st*.5f)*kick,9.64f+.87f*smooth(-.3f,3.65f,t)+.057f*sinf(st)*kick,2.76f+dz-.04f*cosf(st)*kick);
  pan=-8.f+9.f*smooth(-.13f,2.38f,t)-9.7f*smooth(2.42f,5.3f,t)+.31f*cosf(st*.5f)*kick;
  tilt=-15.f+18.4f*smooth(-.23f,2.87f,t)+4.9f*smooth(3.18f,5.48f,t)+.42f*sinf(st+1.87f)*kick;
  roll=2.3f-4.73f*smooth(-.21f,2.72f,t)+3.36f*smooth(2.67f,5.f,t)+.53f*sin(st*.5f)*kick;
  F=74.7f-7.41f*smooth(-.44f,4.29f,t);
  body=.62f*kick;
 }else if(f.shot==2){
  float lean=smooth(.12f,2.76f,t),back=smooth(3.02f,5.32f,t);
  p=V(.53f-1.06f*lean-.42f*back,10.14f+.3f*lean-.45f*back,8.38f+.92f*lean-1.63f*back);
  pan=-13.8f+20.2f*smooth(-.26f,4.28f,t)-4.64f*smooth(3.86f,5.46f,t);
  tilt=7.1f+16.81f*smooth(-.61f,3.36f,t)+11.32f*smooth(3.16f,5.33f,t);
  roll=-1.59f+4.73f*smooth(-.33f,3.36f,t)-4.13f*smooth(3.06f,5.22f,t);
  F=88.2f+8.68f*smooth(-.01f,4.47f,t);
  body=.5f*back;
 }else if(f.shot==3){
  p=V(-.3f+.37f*t,10.16f+.17f*sinf(t*2.9f),7.43f-.06f*t);
  pan=14.23f-2.4f*smooth(.14f,2.17f,t)+1.8f*smooth(1.91f,3.1f,t);
  tilt=4.2f+3.6f*smooth(-.3f,2.54f,t)+.68f*smooth(2.34f,3.2f,t);
  roll=1.84f-3.28f*smooth(.14f,2.74f,t);
  F=38.f-8.61f*smooth(-.11f,3.17f,t);
  gust*=.5f;
 }else{
  float tr=2.81f*t*t;
  p=V(.32f-.76f*smooth(.16f,1.83f,t),10.41f-.63f*smooth(.32f,1.37f,t)-1.6f*smooth(1.21f,2.f,t)+.17f*sinf(2.3f+tr*2),8.62f-.54f*t*t);
  pan=2.8f-12.78f*smooth(-.12f,.88f,t)+28.53f*smooth(1.06f,1.97f,t);
  tilt=13.f+46.f*smooth(-.21f,1.36f,t)+18.71f*smooth(1.32f,1.97f,t)+1.15f*cosf(1.4f*tr);
  roll=-4.17f+8.46f*smooth(-.03f,.88f,t)-26.f*smooth(.82f,2.04f,t)+1.2f*sinf(tr);
  F=99.2f;
  body=1.23f+1.63f*smooth(1.22f,1.8f,t);
  gust*=2.13f;
 }
 float sway=.54f*gust+.23f*body;
 p+=V(noiseBand(19.1f,1.92f),noiseBand(7.63f,1.19f),noiseBand(101,1.51f))*(.027f+.021f*body);
 tilt+=sway*noiseBand(1.93f,2.73f)+body*.074f*noiseBand(67.47f,10.f);
 pan+=sway*noiseBand(44.1f,1.41f)+body*.063f*noiseBand(71.61f,8.44f);
 roll+=sway*noiseBand(8.95f,2.19f);
 Camera cam;cam.set(p,p+yaw(pan*deg)*cosf(tilt*deg)+U*sinf(tilt*deg),F,roll*deg,f.w,f.h);
 return cam;
}
