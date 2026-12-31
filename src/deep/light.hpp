#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <cstdint>
#include <functional>
#include <chrono>
#include <embree4/rtcore.h>
#include <omp.h>

using namespace std;
using u32=uint32_t;
constexpr float pi=3.14159265359f,tau=pi*2.0f, deg=pi/180;
inline float sat(float x){return std::clamp(x,0.f,1.f);}
inline float sq(float x){return x*x;}
inline float fifth(float x){return sq(x*x)*x;}
inline float frac(float x){return x-floorf(x);}
template<class T> inline T ler(T a,T b,float t){return a+(b-a)*t;}
inline float smooth(float x){return x*x*(3.f-2.f*x);}
inline float step(float a,float b,float x){return smooth(sat((x-a)/(b-a)));}
inline float sm(float a,float b,float x){return sat((x-a)/(b-a));}
inline float bell(float x){return expf(-x*x);}
inline float pulse(float a,float b,float x){return step(a,b,x)*step(b*2-a,b,x);}
inline float pow2(float a){return exp2f(a);}
struct v {
 float x,y,z;
 constexpr v():x(0),y(0),z(0){}
 constexpr v(float a):x(a),y(a),z(a){}
 constexpr v(float a,float b,float c):x(a),y(b),z(c){}
 constexpr v operator-()const{return v(-x,-y,-z);}
 constexpr v operator+(v a)const{return v(x+a.x,y+a.y,z+a.z);}
 constexpr v operator-(v a)const{return v(x-a.x,y-a.y,z-a.z);}
 constexpr v operator*(v a)const{return v(x*a.x,y*a.y,z*a.z);}
 constexpr v operator*(float a)const{return v(x*a,y*a,z*a);}
 constexpr v operator/(float a)const{return *this*(1.f/a);}
 constexpr v operator/(v a)const{return v(x/a.x,y/a.y,z/a.z);}
 v& operator+=(v a){x+=a.x;y+=a.y;z+=a.z;return *this;}
 v& operator-=(v a){x-=a.x;y-=a.y;z-=a.z;return *this;}
 v& operator*=(float a){x*=a;y*=a;z*=a;return *this;}
 v& operator*=(v a){x*=a.x;y*=a.y;z*=a.z;return *this;}
 float operator[](int i)const{return (&x)[i];}
 float& operator[](int i){return (&x)[i];}
};
constexpr v operator*(float k,v p){return p*k;}
constexpr v operator+(float k,v p){return p+k;}
constexpr v operator-(float k,v p){return v(k)-p;}
constexpr v Y(0,1,0),X(1,0,0),Z(0,0,1);
constexpr v warm(1,.69f,.42f),cold(.48f,.77f,1);
constexpr float dot(v a,v b){return a.x*b.x+a.y*b.y+a.z*b.z;}
constexpr v cross(v a,v b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
constexpr float len2(v a){return dot(a,a);}
inline float len(v a){return sqrtf(len2(a));}
inline float len(float a,float b){return sqrtf(a*a+b*b);}
inline v unit(v a){return a/sqrtf(dot(a,a)+1e-22f);}
inline float lum(v a){return dot(v(.2126f,.7152f,.0722f),a);}
inline v sat(v a){return v(sat(a.x),sat(a.y),sat(a.z));}
inline v positive(v a){return v(max(a.x,0.f),max(a.y,0.f),max(a.z,0.f));}
inline v ex(v a){return v(expf(a.x),expf(a.y),expf(a.z));}
inline v rise(v a,float b){return v(powf(a.x,b),powf(a.y,b),powf(a.z,b));}
inline v reflect(v d,v n){return d-n*(2*dot(d,n));}
inline v refract(v d,v n,float ni) {
 float cosi=-dot(n,d),k=1.f-ni*ni*(1.f-cosi*cosi);
 return k<0?v(): d*ni+n*(ni*cosi-sqrtf(k));
}
inline v axis(v n){return unit(fabsf(n.y)<.92f?cross(n,Y):cross(n,Z));}
inline v cyl(float a){return v(cosf(a),0,sinf(a));}
inline v rotate(v p,v n,float a){return p*cosf(a)+cross(n,p)*sinf(a)+n*(dot(n,p)*(1-cosf(a)));}
inline u32 scramble(u32 x){
 x ^= x>>16; x *= 0x7feb352du; x ^= x>>15; x *= 0x846ca68bu; x ^= x>>16; return x;
}
inline float rand01(u32 q){return float(scramble(q)>>8)*(1.f/16777216.f);}
inline u32 cell(int x,int y,int z=0){return u32(x)*0x8da6b343u+u32(y)*0xd8163841u+u32(z)*0xcb1ab31fu;}
struct Rng{
 u32 n;
 Rng(u32 seed):n(seed){}
 inline float operator()(){return rand01(n+=0x91e10da5u);}
 inline float operator()(float l,float h){return ler(l,h,(*this)());}
 inline int index(int mx){return min(mx-1,int(mx*(*this)()));}
 inline float s(){return 2*(*this)()-1;}
 inline v rnd(){return v(s(),s(),s());}
 inline float normal(){return s()+s()+s();}
};
static constexpr int N=256;
alignas(64) static float field[N*N+N+2];
inline void initialize_noise(){for(int i=0;i<N*N+N+2;i++)field[i]=rand01(i%(N*N)+884917u);}
inline float quadrant(const float*a,float f,float g){return ler(ler(a[0],a[1],f),ler(a[N],a[N+1],f),g);}
inline float no(float x,float y){
 int xi=int(floorf(x)),yi=int(floorf(y));
 float f=smooth(x-xi),g=smooth(y-yi);
 return quadrant(&field[(xi+yi*N)&65535],f,g);
}
inline float no(v a){
 int x=int(floorf(a.x)),y=int(floorf(a.y)),z=int(floorf(a.z));
 float f=smooth(a.x-x),g=smooth(a.y-y),h=smooth(a.z-z);
 int i=(u32(x)+u32(y)*N+u32(z)*10293u)&65535u;
 return ler(quadrant(field+(i&65535),f,g),quadrant(field+((i+10293)&65535),f,g),h);
}
inline float sn(float x,float y){return 2*no(x,y)-1;}
inline float sn(v a){return 2*no(a)-1;}
inline v twist(v p){return {p.y*.84f+p.z*.54f,p.x*.8f+p.y*.324f-p.z*.504f,p.x*(-.6f)+p.y*.432f-p.z*.672f};}
inline float fb(float x,float y,int oct=5){
 float h=0,b=.535f; for(int i=0;i<oct;i++){h+=b*sn(x,y);float q=1.63f*x+1.24f*y;y=1.63f*y-1.24f*x+37;x=q+8;b*=.51f;}return h;
}
inline float fb(v p,int oct=4){
 float h=0,b=.535f;for(int i=0;i<oct;i++){h+=b*sn(p);p=twist(p)*2.03f+v(5,7,3);b*=.51f;}return h;
}
inline float ridges(v p,int oct=5){
 float h=0,b=.6f,k=1;for(int i=0;i<oct;i++){float c=sq(1-fabsf(sn(p)));h+=b*c*k;k=sat(2.3f*c);p=twist(p)*2.15f+v(2,7,1);b*=.52f;}return h;
}
struct Camera {
 v eye,F,R,U;
 float lens,roll,aspect,aperture,focus;
 int w,h;
 void setup(v at,v aim,float hfov,float bank,int width,int height,float near,float iris=0){
  w=width;h=height;aspect=float(w)/h;eye=at;roll=bank*deg;F=unit(aim-eye);
  R=unit(cross(Y,F));U=cross(F,R);R=R*cosf(roll)+U*sinf(roll);U=cross(F,R);
  lens=.5f*w/tanf(hfov*deg*.5f);aperture=iris;focus=near;
 }
 inline v dir(float x,float y)const{return unit(F*lens+R*(x-.5f*w)+U*(.5f*h-y));}
 inline bool project(v p,float& x,float& y,float& d)const{
  v a=p-eye;d=dot(a,F);if(d<.014f)return false;
  float r=lens/d;x=w*.5f+r*dot(a,R);y=h*.5f-r*dot(a,U);return x>-w*.3f&&x<w*1.3f&&y>-.55f*h&&y<h*1.55f;
 }
};
inline float logtime(){return float(omp_get_wtime()-floor(omp_get_wtime()/1.e5)*1.e5);}
struct Tri {u32 a,b,c;};
struct Hit {
 float t=1e5f;int idx=-1;
 float a,b;v ng;
};
struct Attr {v n;float var,u,vv;};
struct Node {v p; Attr a;};
struct Mat {uint16_t kind;float seed;v albedo;};
enum {SILT=1,STONE,SWAMP,STUMP,BARK,NEEDLES,NAIL,IRON,HULL,PLANK,ROOF,FRAME,GLASS,GLOW,LINE,MOSS,ICE,SPINDLE,APRON};
struct Scene {
 RTCDevice device; RTCScene world;
 vector<v> p;
 vector<Attr>a;
 vector<Tri> tri;
 vector<Mat> m;
 Scene(){device=rtcNewDevice("threads=2");world=rtcNewScene(device);}
 ~Scene(){rtcReleaseScene(world);rtcReleaseDevice(device);}
 int vertex(v xyz,v n=v(),float s=1,float u=0,float vv=0){
  int k=(int)p.size();p.push_back(xyz);a.push_back({n,s,u,vv});return k;
 }
 void face(int i,int j,int k,Mat d){tri.push_back({(u32)i,(u32)j,(u32)k});m.push_back(d);}
 void quad(int i,int j,int k,int l,Mat d){face(i,j,k,d);face(k,l,i,d);}
 void rect(v A,v B,v C,v D,Mat m,float l=1,float w=1){
  v n=unit(cross(B-A,D-A));int i=vertex(A,n,1,0,0);vertex(B,n,1,l,0);vertex(C,n,1,l,w);vertex(D,n,1,0,w);quad(i,i+1,i+2,i+3,m);
 }
 void box(v c,v u,v t,v w,Mat m) {
  auto side=[&](v o,v i,v j){rect(o-i-j,o+i-j,o+i+j,o-i+j,m,len(i)*2,len(j)*2);};
  side(c+w,u,t);side(c-w,u,-t);side(c+t,u,-w);side(c-t,u,w);side(c+u,w,-t);side(c-u,w,t);
 }
 void box(v c,v h,Mat m){box(c,X*h.x,Y*h.y,Z*h.z,m);}
 void rod(v A,v B,float ra,float rb,Mat m,int sides=6,bool caps=false){
  v n=unit(B-A),u=axis(n),w=cross(n,u);float L=len(B-A);int base=p.size();
  for(int i=0;i<sides;i++){float b=tau*(float(i)/sides);v out=u*cosf(b)+w*sinf(b);v normal=unit(out+n*((ra-rb)/max(.0002f,L)));
   vertex(A+out*ra,normal,1,b*ra,0); vertex(B+out*rb,normal,1,b*ra,L);}
  for(int i=0;i<sides;i++){int x=base+i*2,y=base+((i+1)%sides)*2;quad(x,y,y+1,x+1,m);}
  if(caps)for(int i=1;i<sides-1;i++){face(base,base+2*i,base+2*(i+1),m);face(base+1,base+2*i+1,base+2*(i+1)+1,m);}
 }
 template<class FN>void grid(int nx,int ny,Mat m,FN gen,bool interp=true){
  int b=p.size();for(int j=0;j<=ny;j++)for(int i=0;i<=nx;i++)gen(i,j);
  int s=nx+1;
  for(int j=0;j<=ny;j++)for(int i=0;i<=nx;i++){
   int k=b+i+s*j;if(i<nx&&j<ny)quad(k,k+1,k+s+1,k+s,m);
   if(interp)a[k].n=unit(cross(p[k+(i<nx)]-p[k-(i>0)],p[k+(j<ny?s:0)]-p[k-(j>0?s:0)]));
  }
 }
 void finish(){
  RTCGeometry mesh=rtcNewGeometry(device,RTC_GEOMETRY_TYPE_TRIANGLE);
  rtcSetSharedGeometryBuffer(mesh,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,p.data(),0,sizeof(v),p.size());
  rtcSetSharedGeometryBuffer(mesh,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,tri.data(),0,sizeof(Tri),tri.size());
  rtcCommitGeometry(mesh);rtcAttachGeometry(world,mesh);rtcReleaseGeometry(mesh);
  rtcSetSceneBuildQuality(world,RTC_BUILD_QUALITY_MEDIUM);rtcCommitScene(world);
 }
 inline bool trace(v o,v d,float far,Hit &hit,float near=.0008f)const{
  RTCRayHit h; h.ray={o.x,o.y,o.z,near,d.x,d.y,d.z,0.f,far,~0u,0,0};h.hit.geomID=RTC_INVALID_GEOMETRY_ID;
  rtcIntersect1(world,&h); if(h.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;
  hit={h.ray.tfar,int(h.hit.primID),h.hit.u,h.hit.v,v(h.hit.Ng_x,h.hit.Ng_y,h.hit.Ng_z)};return true;
 }
 inline bool dark(v o,v d,float far=2e4f,float near=.01f)const{
  RTCRay r={o.x,o.y,o.z,near,d.x,d.y,d.z,0.f,far,~0u,0,0};rtcOccluded1(world,&r);return r.tfar<0;
 }
 inline Attr attributes(const Hit&h)const{
  Tri f=tri[h.idx];const auto &u=a[f.a],&w=a[f.b],&r=a[f.c];float x=1-h.a-h.b;
  return {unit(u.n*x+w.n*h.a+r.n*h.b),u.var*x+w.var*h.a+r.var*h.b,u.u*x+w.u*h.a+r.u*h.b,u.vv*x+w.vv*h.a+r.vv*h.b};
 }
};

