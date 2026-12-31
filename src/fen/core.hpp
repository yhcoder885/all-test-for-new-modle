// Fen | Wetland and vault. All distances in metres, +z along the boardwalk.
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <omp.h>
using namespace std;
using uint = uint32_t;
using byte8 = uint8_t;
constexpr float PI=3.14159265359f, TAU=PI*2.f;
inline float sq(float x){return x*x;}
inline float cb(float x){return x*x*x;}
inline float sat(float x){return min(1.f,max(0.f,x));}
inline float ramp(float a,float b,float x){return sat((x-a)/(b-a));}
inline float ease(float s){return s*s*(3.f-2*s);}
inline float sm(float a,float b,float x){return ease(ramp(a,b,x));}
template <class T> inline T ler(T a,T b,float f){return a+(b-a)*f;}
inline float fract(float a){return a-floorf(a);}
inline float bell(float t,float c,float w){return expf(-sq((t-c)/w));}
inline float pow4(float a){return sq(sq(a));}
struct V{
 float x,y,z;
 constexpr V(float a=0):x(a),y(a),z(a){}
 constexpr V(float a,float b,float c):x(a),y(b),z(c){}
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator-()const{return {-x,-y,-z};}
 V operator*(float b)const{return {x*b,y*b,z*b};}
 V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
 V operator/(float b)const{return *this*(1.f/b);}
 V &operator+=(V b){return *this=*this+b;}
 V &operator-=(V b){return *this=*this-b;}
 V &operator*=(float b){return *this=*this*b;}
};
inline V operator*(float k,V a){return a*k;}
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float len(V a){return sqrtf(dot(a,a));}
inline V unit(V a){return a*(1.f/sqrtf(max(1e-20f,dot(a,a))));}
inline V norm(V a,V b){return unit(cross(a,b));}
inline V vv(float a){return V(a,a,a);}
inline V unclipped(V a){return V(max(0.f,a.x),max(0.f,a.y),max(0.f,a.z));}
constexpr V up(0,1,0);
inline uint mixbits(uint n){
 n^=n>>16;n*=0x7feb352dU;n^=n>>15;n*=0x846ca68bU;n^=n>>16;return n;
}
inline float randf(uint n){return (mixbits(n)>>8)*(1.f/16777216.f);}
inline uint coord(int i,int j){return i*0x7fc3851u+j*0xb0733ad9u;}
struct R{
 uint n;
 R(uint seed):n(mixbits(seed)){}
 float operator()(){n+=0x9e3779b9U;return randf(n);}
 float s(){return 2*(*this)()-1;}
 float f(float a,float b){return ler(a,b,(*this)());}
 V ball(){return {s(),s(),s()};}
};
constexpr int N=512;
float grid[N*N];
void initNoise(){for(uint i=0;i<N*N;i++)grid[i]=randf(i+27187)*2-1;}
inline float h2(int x,int z){return grid[((z&(N-1))*N)+(x&(N-1))];}
inline float nf(float x,float z){
 int i=floorf(x),j=floorf(z);
 float u=ease(x-i),v=ease(z-j);
 return ler(ler(h2(i,j),h2(i+1,j),u),ler(h2(i,j+1),h2(i+1,j+1),u),v);
}
inline float n3(V p){
 int i=floorf(p.y);
 float f=ease(p.y-i);
 float a=p.x+i*43.f,b=p.z+i*117.f;
 return ler(nf(a,b),nf(a+43,b+117),f);
}
inline float fb(float x,float z){
 auto r=V(x*1.66f-z*1.27f,0,z*1.66f+x*1.27f);
 return nf(x,z)+.51f*nf(r.x+33,r.z+12)+.258f*nf(-z*4.29f,x*4.29f)+.139f*nf(-r.z*4.32f,r.x*4.32f);
}
inline float fb3(V p){
 return n3(p)+.53f*n3(V(p.z,p.x,p.y)*2.12f+V(74,6,91))+.23f*n3(p*4.61f);
}
float localT,T,dt;
int shot,F,W,H,Q,AA;
const float mark[]={0,4,8,11,17,21};
const V willow(-.6f,.15f,19.8f), house(10.8f,1.7f,53.2f);
float pathX(float z){
 return -.65f+1.88f*sinf(.279f*z-.93f)+.16f*sinf(.79f*z-.2f)+max(0.f,z-22)*.26f;
}
float channel(float x,float z){
 return abs(x+2.32f-2.6f*sinf(.244f*z+1.42f)-1.5f*sinf(.491f*z-.76f)-.23f*nf(x*.7f,z*.6f));
}
float ground(float x,float z){
 float d=channel(x,z),n=fb(.29f*x,.29f*z),v=fb(.079f*x,.079f*z-35);
 float h=.165f+.112f*n+.245f*v-.64f*sm(2.3f,.45f,d)-.54f*sm(1.9f,.48f,abs(x-4.1f-2.3f*sinf(.32f*z+.81f)));
 h+=sm(25,53,z)*(1.55f+.61f*n+.55f*v)+sm(13,38,abs(x))*(1.1f+1.51f*v);
 h=ler(h,min(h,.065f),sm(1.35f,.55f,abs(x-pathX(z))));
 h=ler(h,.18f+nf(x*2.3f,z*2.17f)*.027f,sm(3.1f,.58f,sqrtf(sq(x-willow.x)+sq(z-willow.z))));
 h=ler(h,house.y,sm(11.f,4.f,sqrtf(sq(x-house.x)+sq(z-house.z))));
 return h;
}
float deck(float z){return .248f+.012f*sinf(z*1.39f)+.025f*sinf(z*.55f)+1.6f*sm(25,51,z);}
struct P {float x,y,z;};
struct Cam{
 V o,r,u,f; float focus,focal,aperture,roll;
 P project(V p)const{
  V d=p-o;
  float z=dot(d,f),s=focal/max(.002f,z);
  return {.5f*W+s*dot(d,r),.5f*H-s*dot(d,u),z};
 }
 V ray(float x,float y)const{return f+r*((x-.5f*W)/focal)+u*((.5f*H-y)/focal);}
} eye,lastEye;
Cam camera(float t){
 float time=t+mark[shot];
 float stride=time*2.22f+.087f*sinf(time*3.1f)+.045f*sinf(time*5.4f);
 float s=TAU*stride;
 float step=sinf(s)*.029f-.008f*cosf(2*s);
 float sway=sinf(.5f*s);
 float drop=bell(time,2.84f,.3f)+bell(time,7.4f,.28f)+bell(time,10.16f,.34f);
 float q=sm(13.1f,11.f,time);
 float z=0,x=0,y=1.65f,yaw=0,pitch=0,roll=0,fov=80,focus=9,aperture=.0029f;
 switch(shot){
 case 0:{
  float move=sm(.3f,4.8f,t);
  z=-5.3f+t*1.9f+move*.63f;
  x=pathX(z)+.047f*sway;
  y=1.46f-.13f*drop+.095f*move;
  yaw=atanf((pathX(z+3)-pathX(z))/3.f)*.81f-.056f*bell(t,2.86f,.34f);
  pitch=-.68f+.445f*sm(-.45f,4.65f,t)+.034f*sinf(t*1.7f);
  roll=-.046f+.09f*sm(.2f,2.68f,t)-.079f*drop;
  fov=82-3.8f*move;focus=2.52f+2.12f*move;aperture=.0044f;
  break;}
 case 1:{
  float move=sm(.1f,4.6f,t);
  z=3.02f+1.81f*t-.53f*move;
  x=pathX(z)+.07f*sway;
  y=1.78f+.085f*move-.095f*drop;
  yaw=atanf((willow.x-.78f-x)/(willow.z-z))*.68f+.08f*sinf(t*1.32f)+.064f;
  pitch=-.018f+.191f*sm(-.4f,4.4f,t)+.009f*sinf(t*2.14f);
  roll=.029f-.051f*move;
  fov=86+5*move;focus=15.6f-5*move;
  break;}
 case 2:{
  float move=sm(-.35f,3.1f,t);
  z=16.56f+1.92f*t+.36f*move;
  x=pathX(z)+.054f*sway;
  y=1.47f+.094f*move-.093f*drop;
  yaw=.024f+.267f*move-.067f*sinf(t*1.8f);
  pitch=.042f-.011f*sm(-.5f,2.75f,t);
  roll=.046f-.06f*move;
  fov=59-10*move;focus=2.24f+27*sm(.17f,1.66f,t);aperture=.0124f;
  break;}
 case 3:{
  float move=sm(.05f,5.9f,t),lift=sm(.43f,5.63f,t);
  z=21.4f+2.82f*sm(-1.2f,2.77f,t)+.25f*t;
  x=pathX(z)-.45f*move+.055f*sway*q;
  y=1.8f+.29f*lift;
  yaw=.184f-.235f*sm(-.58f,5.58f,t);
  pitch=-.047f+.459f*lift;
  roll=-.02f+.061f*move;
  fov=90+17*move;focus=22;
  break;}
 case 4:{
  float move=sm(-.95f,5.18f,t);
  z=28.1f+3.3f*t;
  x=-1.7f-.68f*t;
  y=2.12f+.42f*t;
  yaw=-.137f+.52f*move;
  pitch=.59f+.413f*move;
  roll=.197f+.361f*move;
  fov=65-19*move;focus=150;
  break;}
 }
 x+=.017f*nf(time*2.3f,19)+.023f*sinf(time*1.81f);
 y+=step*q+.017f*nf(time*2.4f,13);
 pitch+=.006f*sinf(s-.67f)*q+.004f*nf(time*3.6f,9)+.002f*nf(time*7.64f,65)+.009f*nf(time*.8f,11);
 yaw+=.009f*sway*q+.005f*nf(time*1.6f,31)+.0017f*nf(time*8.94f,81);
 roll+=.009f*sinf(.5f*s+1.f)*q+.005f*nf(time*3.7f,49);
 V f(sinf(yaw)*cosf(pitch),sinf(pitch),cosf(yaw)*cosf(pitch));
 V r=norm(up,f),u=cross(f,r);
 return {V(x,y,z),r*cosf(roll)+u*sinf(roll),u*cosf(roll)-r*sinf(roll),f,focus,W*.5f/tanf(fov*.5f*PI/180.f),aperture,roll};
}

