#pragma once
#include <algorithm>
#include <cmath>
#include <complex>
#include <cstdio>
#include <cstdlib>
#include <chrono>
#include <vector>
#include <cstdint>
#include <utility>
#include <array>
#include <omp.h>

// Metres, +Y up, camera initially towards +Z.
using std::min;
using std::max;
using std::vector;
using uint=uint32_t;
constexpr float pi=3.14159265359f,tau=pi*2,deg=pi/180;
inline float sq(float x){return x*x;}
inline float fourth(float x){return sq(sq(x));}
inline float sat(float x){return std::clamp(x,0.f,1.f);}
inline float fract(float x){return x-floorf(x);}
inline float cubic(float t){return t*t*(3.f-2*t);}
inline float smooth(float a,float b,float x){return cubic(sat((x-a)/(b-a)));}
inline float bell(float x){return expf(-x*x);}
template<typename T> inline T mix(T a,T b,float t){return a+(b-a)*t;}
template<typename T> inline T cat(T a,T b,T c,T d,float t){return b+((c-a)+((a*2-b*5+c*4-d)+(b*3-c*3+d-a)*t)*t)*(.5f*t);}
struct V{
 float x,y,z;
 V()=default;
 constexpr V(float a,float b,float c):x(a),y(b),z(c){}
 explicit constexpr V(float s):x(s),y(s),z(s){}
 constexpr V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
 V operator-()const{return {-x,-y,-z};}
 V operator*(float s)const{return {x*s,y*s,z*s};}
 V operator*(V a)const{return {x*a.x,y*a.y,z*a.z};}
 V operator/(float s)const{return *this*(1.f/s);}
 V& operator+=(V v){*this=*this+v;return *this;}
 V& operator-=(V v){*this=*this-v;return *this;}
 V& operator*=(float f){*this=*this*f;return *this;}
};
inline V operator*(float s,V v){return v*s;}
constexpr V U{0,1,0},X{1,0,0},Z{0,0,1};
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline float len2(V a){return dot(a,a);}
inline float len(V a){return sqrtf(len2(a));}
inline V unit(V a){return a*(1/sqrtf(len2(a)+1e-18f));}
inline V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline V refl(V d,V n){return d-n*(2*dot(d,n));}
inline V yaw(float a){return {sinf(a),0,cosf(a)};}
inline float luma(V c){return .24f*c.x+.69f*c.y+.07f*c.z;}
inline V vabs(V v){return {fabsf(v.x),fabsf(v.y),fabsf(v.z)};}
inline V vmin(V v,float s){return {min(v.x,s),min(v.y,s),min(v.z,s)};}
inline V vmax(V v,float s){return {max(v.x,s),max(v.y,s),max(v.z,s)};}
inline uint hash32(uint x){x^=x>>16; x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;return x^(x>>16);}
inline float h01(uint x){return (hash32(x)>>8)*(1.f/(1<<24));}
struct Rand{
 uint state;
 Rand(uint seed):state(seed){}
 float r(){return h01(state++);}
 float s(){return r()*2-1;}
 float r(float a,float b){return mix(a,b,r());}
 V vec(){return V(s(),s(),s());}
 float norm(){return (r()+r()+r()+r()-2)*1.73205f;}
};
constexpr int NP=512;
float nt[NP][NP];
void initNoise(){
 for(int y=0;y<NP;y++)for(int x=0;x<NP;x++)nt[y][x]=h01(y*NP+x)*2-1;
}
inline float noise(float x,float y){
 int ix=int(floorf(x)),iy=int(floorf(y));
 float a=cubic(x-ix),b=cubic(y-iy);int x0=ix&(NP-1),x1=(ix+1)&(NP-1),y0=iy&(NP-1),y1=(iy+1)&(NP-1);
 return mix(mix(nt[y0][x0],nt[y0][x1],a),mix(nt[y1][x0],nt[y1][x1],a),b);
}
inline float n3(V p){
 int k=int(floorf(p.z));float t=cubic(p.z-k);
 float x=p.x+17*(k&511),y=p.y+119*(k&511);
 return mix(noise(x,y),noise(x+17,y+119),t);
}
inline float fb(float x,float y,int oct=4,float fall=.52f){
 float v=0,g=1;
 for(int i=0;i<oct;i++){v+=g*noise(x,y);float p=x;x=1.63f*p-1.23f*y+7.44f;y=1.63f*y+1.23f*p+31.31f;g*=fall;}return v;
}
inline float fb3(V p,int oct=4,float fall=.52f){
 float v=0,g=1;
 for(int i=0;i<oct;i++){v+=g*n3(p);p=V(p.y+p.z-p.x*.5f,p.z+p.x-.5f*p.y,p.x+p.y-p.z*.5f)*1.364f+V(13.1f,51,7.2f); g*=fall;}return v;
}
struct Camera{
 V p,right,up,front;
 float f; int w,h;
 void set(V eye,V target,float fov,float roll,int W,int H){
  w=W;h=H;p=eye;front=unit(target-p);
  V r=unit(cross(U,front)),u=cross(front,r);
  right=r*cosf(roll)+u*sinf(roll);up=cross(front,right);
  f=.5f*W/tanf(fov*deg*.5f);
 }
 V project(V wp)const{
  V d=wp-p;float z=dot(d,front);
  return {.5f*w+dot(d,right)*f/z,.5f*h-dot(d,up)*f/z,z};
 }
 V dir(float sx,float sy)const{return unit(right*(sx-w*.5f)+up*(h*.5f-sy)+front*f);}
 V dirZ(float sx,float sy)const{return (right*(sx-w*.5f)+up*(h*.5f-sy))/f+front;}
};
float globalTime(int shot,float t){
 const float starts[]={0,2,7,12,15}; return starts[shot]+t;
}
struct Film{
 int shot,quality,w,h;float t,g;
 Camera cam;
 Film(int s,float time,int q,int W,int H):shot(s),quality(q),w(W),h(H),t(time),g(globalTime(s,time)){}
};
double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
