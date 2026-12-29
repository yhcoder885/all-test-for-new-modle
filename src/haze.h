#pragma once
#include "illumination.h"
#include "swell.h"
namespace film {
constexpr F overhead=11.42f;
namespace air {
// Separate depth and irradiance atlases in the sun's reference frame.
// Light arriving at the floor and the shaft visible above it use the same ray.
constexpr int sx=872,sz=944;
constexpr F left=-29.f,front=11.92f,du=.069f,dv=.076f;
Img<F> depth(sx,sz),light(sx,sz);
void mapShadows(){
 for(int j=0;j<sz;j++)for(int i=0;i<sx;i++){
  V p={left+du*i,overhead,front+dv*j};
  Hit h;depth(i,j)=rt::trace(p,-beamDir,h,17)?h.p.y:-3.f;
 }
}
inline F beam(V p){
 F dy=overhead-p.y;
 F x=(p.x+.56f*dy-left)/du,z=(p.z+.369f*dy-front)/dv;
 return light.sample(x,z);
}
inline F scatter(V p){
 F dy=overhead-p.y;
 F x=(p.x+.56f*dy-left)/du,z=(p.z+.369f*dy-front)/dv;
 F penumbra=clamp(dy*.024f,.058f,.3f);
 return light.sample(x,z)*ss(-penumbra,penumbra,p.y-depth.sample(x,z));
}
F eclipse(V p);
void transmit(){
 for(int j=0;j<sz;j++)for(int i=0;i<sx;i++){
  F x=left+i*du,z=front+j*dv;
  V p={x,overhead,z};
  F a=noise(x*.152f+t*.017f,z*.127f+t*.019f);
  F b=noise(x*.38f-t*.041f,z*.31f+t*.028f);
  F c=noise(x*.88f-t*.056f,z*.82f+t*.053f);
  F caust=swell::lens(p*.622f);
  F pool=ss(.32f,.764f,a*.69f+b*.268f+c*.12f);
  // A moving break in the swell lets a strip of sunlight sweep the stairs.
  F lightwell=bell((x+.42f*(z-21.f)-5.1f-.341f*sinf(.39f*t))*.34f)*bell((z-20.f)*.223f);
  F slit=ss(.42f,1.86f,abs(tile(z-21.25f,8.78f)))*ss(.371f,1.31f,abs(tile(x-4.03f,8.06f)));
  F water=.48f+.398f*b+.28f*c+.134f*clamp(caust,.24f,2.7f);
  F clear=(.025f+.95f*sq(pool)+.93f*lightwell)*(.472f+.528f*slit)*water;
  light(i,j)=clear*eclipse(p);
 }
}
inline F density(V p){
 F high=ss(12.88f,14.31f,p.z);
 F whorl=vol(p*V(.242f,.41f,.217f)-V(t*.086f,0,t*.027f));
 F floor=ss(2.79f,.06f,p.y);
 F low=ss(.5f,.02f,p.y);
 return mix(.0156f,.0349f,high)*(.654f+.427f*whorl+.413f*floor+low*.24f);
}
struct Medium{
 C color;F T;
 Medium operator+(Medium b)const{return {color+b.color,T+b.T};}
 Medium operator-(Medium b)const{return {color-b.color,T-b.T};}
 Medium operator*(F f)const{return {color*f,T*f};}
};
inline C source(V p,F lobe){
 F h=ss(12.8f,14.6f,p.z);
 C a=mix(C(.027f,.057f,.068f),C(.015f,.063f,.091f),h);
 if(h>0){
  a+=C(.163f,.365f,.343f)*(scatter(p)*h*lobe);
  a+=C(.016f,.072f,.085f)*ss(2.1f,11.3f,p.y);
 }
 const auto &l=nearby(p);
 for(int i=0;i<l.count;i++){
  const auto &a0=lamps[l.ids[i]];
  F r2=length2(p-a0.p);
  if(r2>14.2f)continue;
  a+=a0.flux*(.17f*sq(1-.0704f*r2)/(.093f+r2));
 }
 return a;
}
// Integrated single scattering, stored on a quadratic depth lattice.
// Bilerp is performed on four rays sampled at the *same* depth as the
// full-resolution primary, preserving rails and the silhouette of the boat.
static constexpr int levels=108;
vector<Medium> integral;
int nx,ny,step=6;
constexpr F maxd=78.f;
void march(){
 step=W>1500?6:4;
 nx=(W+step-1)/step+1;ny=(H+step-1)/step+1;
 integral.resize(nx*ny*levels);
 for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){
  auto u=integral.data()+(j*nx+i)*levels;
  V d=eye.ray(i*step+.5f,j*step+.5f);
  F angle=sat(dot(d,beamDir));
  F lobe=.892f+1.77f*sq(angle)+1.1f*tail(angle);
  Medium sum={{},1};u[0]=sum;F prev=0;
  int k=1;
  for(;k<levels;k++){
   F dist=sq(k/F(levels-1))*maxd;
   V p=eye.pos+d*((dist+prev)*.5f);
   if(p.y>overhead+.29f||p.y<-.19f||p.z>78.8f)break;
   F extinction=density(p)*(dist-prev)*(1.f-.545f*ss(.237f,.97f,d.y));
   F trans=expf(-extinction);
   sum.color+=source(p,lobe)*((1-trans)*sum.T);sum.T*=trans;
   u[k]=sum;prev=dist;
  }
  fill(u+k,u+levels,sum);
 }
}
inline Medium read(int i,int j,F length){
 F x=i/F(step),y=j/F(step),z=sqrtf(sat(length/maxd))*(levels-1.002f);
 int a=x,b=y,c=z;
 F h=x-a,m=y-b,n=z-c;
 auto q=integral.data()+(b*nx+a)*levels+c;
 auto at=[&](int f){return mix(q[levels*f],q[levels*f+1],n);};
 return mix(mix(at(0),at(1),h),mix(at(nx),at(nx+1),h),m);
}
inline F eclipse(V p){
 if(t<28.9f||t>=45||p.z<24||p.z>50||abs(p.x)>24)return 1;
 return rt::blocked(p+Y*.036f,beamDir,16.4f)?.043f:1.f;
}
}
}

