#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <string>
#include <numeric>
#include <filesystem>
#include <chrono>
#include <embree4/rtcore.h>
namespace film {
using namespace std;
using Clock=chrono::steady_clock;
using F=float; using U=uint32_t;
constexpr F pi=3.14159265358979f,tau=pi*2,rad=pi/180;
constexpr F far=450.f;
constexpr F eps=.00041f;
inline F sq(F x){return x*x;}
inline F sat(F x){return max(0.f,min(1.f,x));}
inline F frac(F x){return x-floorf(x);}
inline F herm(F x){return x*x*(3-2*x);}
inline F ss(F a,F b,F x){return herm(sat((x-a)/(b-a)));}
inline F bell(F x){return expf(-x*x);}
inline F tail(F x){return x*x*x*x*x;}
template<class A> inline A mix(A a,A b,F f){return a+(b-a)*f;}
inline F phase(F x,F period){return period*frac(x/period);}
inline F tile(F x,F period){return phase(x+period*.5f,period)-period*.5f;}
inline U hash32(U a){a^=a>>16;a*=0x7feb352d;a^=a>>15;a*=0x846ca68b;a^=a>>16;return a;}
inline U key(int x,int z){return hash32(4627+U(x)*1666446711u+U(z)*3731970859u);}
inline F uniform(U a){return (a>>8)*(1.f/16777216.f);}
struct Rng{
 U s;
 F operator()(){s^=s<<13;s^=s>>17;s^=s<<5;return uniform(s);}
 F sym(){return 2*(*this)()-1;}
};
struct V{
 F x,y,z;
 constexpr V():x(0),y(0),z(0){}
 explicit constexpr V(F a):x(a),y(a),z(a){}
 constexpr V(F a,F b,F c):x(a),y(b),z(c){}
 F& operator[](int i){return (&x)[i];}
 F operator[](int i)const{return (&x)[i];}
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator-()const{return {-x,-y,-z};}
 V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
 V operator*(F f)const{return {x*f,y*f,z*f};}
 V operator/(F f)const{return *this*(1.f/f);}
 V operator/(V f)const{return {x/f.x,y/f.y,z/f.z};}
 void operator+=(V q){*this=*this+q;}
 void operator-=(V q){*this=*this-q;}
 void operator*=(F f){*this=*this*f;}
 void operator*=(V a){*this=*this*a;}
};
using C=V;
inline V operator*(F f,V v){return v*f;}
inline F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline F length2(V a){return dot(a,a);}
inline F length(V a){return sqrtf(length2(a));}
inline V norm(V a){return a*(1/sqrtf(length2(a)+1e-20f));}
inline V flip(V a,V ref){return dot(a,ref)>0?-a:a;}
inline V reflection(V a,V n){return a-n*(2*dot(a,n));}
inline V refract(V d,V n,F eta){
 F c=dot(n,d),k=1-eta*eta*(1-c*c);
 return d*eta-n*(eta*c+sqrtf(max(0.f,k)));
}
inline F maxc(V a){return max(a.x,max(a.y,a.z));}
inline V absvec(V a){return {fabsf(a.x),fabsf(a.y),fabsf(a.z)};}
inline V clip(V a,F lo=0,F hi=1){return {clamp(a.x,lo,hi),clamp(a.y,lo,hi),clamp(a.z,lo,hi)};}
inline V exponent(V a){return {expf(a.x),expf(a.y),expf(a.z)};}
inline F luma(V a){return dot(a,{.236f,.681f,.083f});}
constexpr V X(1,0,0),Y(0,1,0),Z(0,0,1),white(1),black(0);
inline V circle(F a){return {cosf(a),0,sinf(a)};}
inline V perp(V a){return norm(cross(a,fabsf(a.y)<.91f?Y:X));}
inline V turn(V p,V axis,F a){return p*cosf(a)+cross(axis,p)*sinf(a)+axis*(dot(axis,p)*(1-cosf(a)));}
F noisegrid[256][256];
void init_noise(){Rng r{990342};for(auto &row:noisegrid)for(auto &x:row)x=r();}
inline F noise(F x,F y){
 F fx=floorf(x),fy=floorf(y);F a=herm(x-fx),b=herm(y-fy);
 int i=int(fx)&255,j=int(fy)&255,k=(i+1)&255,l=(j+1)&255;
 return mix(mix(noisegrid[j][i],noisegrid[j][k],a),mix(noisegrid[l][i],noisegrid[l][k],a),b);
}
inline F fbm(F x,F y,int layers=5){
 F f=.513f,n=0;
 for(int i=0;i<layers;i++){
  n+=f*noise(x,y);F a=x*1.693f-y*1.17f;
  y=x*1.17f+y*1.693f;x=a;f*=.501f;
 }
 return n;
}
inline F vol(V v){
 F z=floorf(v.z),k=z*31;
 return mix(noise(v.x+k,v.y-k),noise(v.x+k+31,v.y-k-31),herm(v.z-z));
}
template<class A> struct Img {
 int w,h;vector<A> data;
 Img():w(0),h(0){}
 Img(int W,int H):w(W),h(H),data(W*H){}
 void resize(int W,int H){w=W;h=H;data.resize(w*h);}
 A& operator()(int i,int j){return data[j*w+i];}
 A& operator[](int i){return data[i];}
 const A& operator[](int i)const{return data[i];}
 const A& pixel(int i,int j)const{return data[j*w+i];}
 A sample(F x,F y)const{
  x=clamp(x,0.f,w-1.001f);y=clamp(y,0.f,h-1.001f);
  int i=x,j=y;F a=x-i,b=y-j;auto p=data.data()+j*w+i;
  return mix(mix(p[0],p[1],a),mix(p[w],p[w+1],a),b);
 }
 // Bilinear repeat for power of two dimensions.
 A uv(F x,F y)const{
  F a=x*w,b=y*h,c=floorf(a),d=floorf(b);a-=c;b-=d;
  int i=int(c)&(w-1),j=int(d)&(h-1),k=(i+1)&(w-1),l=(j+1)&(h-1);
  return mix(mix(pixel(i,j),pixel(k,j),a),mix(pixel(i,l),pixel(k,l),a),b);
 }
};
int W=1080,H=540,frame=0,fps=30;
F t=0;
bool quick=false,profile=false;
int stage=0;
struct View {
 V pos,fw,rt,up;
 F fl,focus,aperture,exposure;
 V ray(F i,F j)const{return norm(fw+rt*((i-.5f*W)/fl)+up*((.5f*H-j)/fl));}
 V screen(V p)const{
  p-=pos;F d=dot(p,fw);return {W*.5f+fl*dot(p,rt)/d,H*.5f-fl*dot(p,up)/d,d};
 }
 void aim(V p,V at,F roll,F mm,F fd,F iris,F gain){
  pos=p;fw=norm(at-p);rt=turn(norm(cross(Y,fw)),fw,roll*rad);up=cross(fw,rt);
  fl=mm*(W/36.f);focus=fd;aperture=iris;exposure=gain;
 }
}eye;
struct Stop{
 chrono::steady_clock::time_point started=Clock::now();
 F elapsed()const{return chrono::duration<F>(Clock::now()-started).count();}
 void mark(const char *s){
  if(profile)fprintf(stderr,"  %s %.3fs\n",s,elapsed());
  started=Clock::now();
 }
};
}
