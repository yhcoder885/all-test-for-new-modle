#pragma once
#include "base.h"
namespace film {
struct Knot{F t;V p;};
template<int N> inline V spline(F t,const Knot(&a)[N]){
 if(t<=a[0].t)return a[0].p;
 if(t>=a[N-1].t)return a[N-1].p;
 int i=0;while(t>a[i+1].t)i++;
 auto slope=[&](int j){
  if(j==0||j==N-1)return V{};
  V l=(a[j].p-a[j-1].p)/(a[j].t-a[j-1].t),r=(a[j+1].p-a[j].p)/(a[j+1].t-a[j].t);
  auto h=[](F l,F r){return r*l>0.f?2*l*r/(l+r):.0f;};
  return V{h(l.x,r.x),h(l.y,r.y),h(l.z,r.z)};
 };
 F len=a[i+1].t-a[i].t,u=(t-a[i].t)/len;
 return mix(a[i].p,a[i+1].p,herm(u))+(slope(i)*(1-u)-slope(i+1)*u)*len*(u*(1-u));
}
const Knot approach[]={
 {-2,{-.41f,.216f,-1.98f}},{0,{-.384f,.184f,-.842f}},{2.63f,{-.116f,.119f,.132f}},
 {4.72f,{.34f,.314f,1.18f}},{7.41f,{.281f,.893f,3.31f}},{10.51f,{-.46f,1.38f,6.68f}},
 {13.57f,{-.354f,1.323f,10.462f}},{16.46f,{.205f,1.473f,13.956f}},
 {19.1f,{.419f,1.506f,15.941f}},{21.54f,{.5f,1.37f,17.21f}},
 {24.31f,{.13f,.728f,19.422f}},{26.21f,{-.19f,.59f,20.843f}}};
const Knot gaze[]={
 {-2,{.014f,.024f,-.33f}},{.33f,{.26f,.074f,.37f}},{2.751f,{.131f,.076f,1.16f}},
 {4.52f,{-.233f,.079f,2.02f}},{6.f,{-.448f,.221f,3.738f}},
 {7.87f,{-1.62f,1.26f,7.195f}},{10.33f,{.356f,1.217f,11.597f}},
 {12.65f,{1.04f,1.058f,13.8f}},{14.45f,{.05f,1.62f,18.1f}},
 {16.55f,{-.95f,1.223f,19.578f}},{18.85f,{-1.443f,2.77f,23.274f}},
 {21.51f,{4.11f,3.086f,26.15f}},{24.17f,{1.45f,.383f,25.34f}},
 {26.56f,{-.17f,.05f,25.11f}}};
const Knot lenspath[]={
 {0,{45,.81f,1.35f}},{1.85f,{44,1.071f,-.353f}},{3.64f,{41,1.17f,-1.5f}},{5.64f,{33,1.55f,.18f}},
 {8.5f,{26,3.79f,1.47f}},{12.1f,{28,4.81f,-.68f}},{14.61f,{25,5.1f,.38f}},
 {17.23f,{21,7.5f,-1.422f}},{19.87f,{21,9.37f,.59f}},{24.7f,{26,3.1f,.6f}}};
constexpr F highTide=6.448f;
const Knot seaWalk[]={
 {44,{-.47f,1.467f,74.36f}},{45,{-.16f,1.38f,75.71f}},
 {47.17f,{.163f,1.253f,78.14f}},{49.36f,{-.402f,.957f,81.463f}},
 {51.12f,{-.386f,.581f,84.569f}},{52.81f,{.438f,.29f,86.671f}},
 {53.725f,{.582f,.392f,87.114f}},{54.73f,{.365f,1.061f,87.899f}},
 {55.763f,{-.193f,2.61f,89.017f}},{56.812f,{-.521f,4.427f,90.252f}},
 {58.269f,{.036f,6.16f,91.664f}},{59.52f,{.43f,6.202f,92.376f}},
 {61,{.781f,6.016f,92.954f}}};
const Knot seaAim[]={
 {44,{3.163f,8.12f,78.36f}},{45,{2.437f,6.643f,79.86f}},
 {46.35f,{.826f,3.65f,82.94f}},{47.878f,{.164f,1.997f,85.641f}},
 {49.108f,{-.786f,1.626f,89.464f}},{50.67f,{.754f,1.143f,89.31f}},
 {51.756f,{.463f,.427f,88.54f}},{53.092f,{.092f,.113f,88.283f}},
 {53.782f,{.175f,.453f,88.687f}},{54.856f,{.173f,1.536f,89.734f}},
 {55.825f,{-.102f,3.537f,90.834f}},{56.993f,{-.587f,5.741f,92.206f}},
 {58.093f,{-.146f,6.311f,93.253f}},{59.427f,{.153f,6.339f,94.419f}},
 {61,{-.24f,6.12f,96.126f}}};
// Lens, focus and the continuous change in the gravity vector in camera space.
const Knot seaLens[]={
 {44,{19,6,7.86f}},{46.54f,{21,5.58f,-1.982f}},{48.36f,{23,6.722f,.827f}},
 {50.408f,{25,8.477f,1.423f}},{52.478f,{37.8f,1.824f,-.661f}},
 {53.08f,{38.974f,1.58f,-1.14f}},{54.314f,{33.61f,1.747f,21.48f}},
 {55.75f,{31.13f,1.846f,85.67f}},{57.211f,{36.734f,1.968f,158.63f}},
 {58.523f,{40.126f,1.847f,181.558f}},{60.398f,{45.731f,2.273f,179.874f}}};
int sequence(F x){return x<24.6f?0:(x<45?1:2);}
View camera(F s){
 View view;
 if(s<24.6f){
  V p=spline(s,approach),a=spline(s,gaze),l=spline(s,lenspath);
  F sv=ss(4.8f,7,s);
  F f=s*1.58f+.25f*sinf(s*1.51f);
  V step=V{.014f*sinf(f*3.01f),.011f*sinf(f*6.02f-.37f),.009f*cosf(f*6.02f+.576f)}*sv;
  p+=step;
  F fd=mix(l.y,length(a-p),ss(.283f,1.524f,s)*ss(6.31f,5.34f,s));
  view.aim(p,a+step*.84f,l.z,l.x,fd,2.1f+.97f*sv,1.126f);
 }else if(s<45){
  const Knot path[]={{23,{-.67f,.21f,23}},{27.3f,{.21f,.281f,27.614f}},
  {30.1f,{1.02f,.514f,30.2f}},{34,{1.12f,.854f,33.12f}},
  {37.2f,{.328f,.91f,35.86f}},{41.6f,{-.41f,.765f,37.745f}},{46,{.71f,1.104f,40.2f}}};
  const Knot aim[]={{23,{1.22f,.054f,26.1f}},{25.62f,{.54f,.142f,28.76f}},
   {28.8f,{-.036f,.08f,31.47f}},{31.427f,{-.367f,.747f,33.38f}},
   {33.47f,{-.694f,2.81f,36.67f}},{35.18f,{-2.21f,7.37f,38.42f}},
   {36.87f,{-2.7f,11.71f,38.574f}},{38.83f,{-.433f,13.879f,38.874f}},
   {41.33f,{2.031f,12.943f,39.973f}},{43.519f,{4.87f,11.95f,41.27f}},
   {45.6f,{6.72f,8.921f,43.728f}}};
  V p=spline(s,path),a=spline(s,aim);
  F roll=1.53f*sinf(s)-6.4f*ss(33,39,s)+9.6f*ss(40,45,s);
  F focal=mix(33.f,16.3f,ss(29.7f,37.f,s))+3.3f*ss(40.f,44.5f,s);
  F fd=mix(length(a-p),2.537f,ss(28.89f,30.63f,s)*ss(34.573f,31.89f,s));
  fd=mix(fd,1.749f,ss(25.43f,27.3f,s)*ss(29.1f,28.1f,s));
  view.aim(p,a,0,focal,max(1.15f,fd),mix(1.974f,3.71f,ss(32.4f,35,s)),1-.413f*ss(33.1f,37.42f,s));
  V right=norm(X-view.fw*view.fw.x);
  view.rt=turn(norm(mix(view.rt,right,ss(31.1f,35.27f,s))),view.fw,roll*rad);
  view.up=cross(view.fw,view.rt);
 }else{
  V p=spline(s,seaWalk),aim=spline(s,seaAim),lens=spline(s,seaLens);
  p+=V{.022f*sinf(2.361f*s),.016f*sinf(2.761f*s+.941f),.011f*cosf(s*2.31f)};
  F c=ss(51.17f,52.767f,s);
  F fd=mix(lens.y,length(p-aim),c);
  F exposure=.86f-.242f*ss(46.63f,45.f,s)+.124f*ss(50.92f,53.166f,s);
  view.aim(p,aim,lens.z,lens.x,fd,mix(3.797f,2.769f,c),exposure);
 }
 return view;
}
}
