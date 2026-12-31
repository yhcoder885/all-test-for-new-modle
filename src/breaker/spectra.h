#pragma once
#include "common.h"

// Directional deep-water spectrum. One inverse transform carries two fields,
// e.g. the horizontal pair of orbital displacements. Components keep their own
// gravity-wave speed at every time sample, including shutter subsamples.
using C=std::complex<float>;
template<int N> struct Spectrum {
 struct Mode {C a;float omega,dx,dz;};
 struct Sample {V off;float foam;V sl;};
 vector<Mode> wave;
 vector<Sample> surf;
 vector<C> rot,heights,orbits,scratch;
 float size{},meter{},yawx{},yawy{};
 int rev[N]{};
 inline int at(int x,int y)const{return (x&(N-1))+((y&(N-1))*N);}
 void init(uint seed,float period,float dominant,float rms,float spread,float yaw){
  size=period;meter=N/size;yawx=cosf(yaw);yawy=sinf(yaw);
  rot.resize(N);wave.resize(N*N);surf.resize(N*N);
  heights.resize(N*N);orbits.resize(N*N);scratch.resize(N*N);
  Rand rng(seed);float sum=0;
  for(int i=0;i<N;i++){
   rot[i]=C(cosf(i*tau/N),sinf(i*tau/N));
   int j=0;for(int k=N/2,bit=1;k>0;k/=2,bit*=2)if(i&bit)j+=k;rev[i]=j;
  }
  for(int y=0;y<N;y++)for(int x=0;x<N;x++){
   float kx=tau*(x<N/2?x:x-N)/period,kz=tau*(y<N/2?y:y-N)/period;
   float k=sqrtf(kx*kx+kz*kz),a=0;float inv=1/max(k,1.e-6f);
   if(k>0&&x!=N/2&&y!=N/2){
    float facing=-(.97f*kz+.243f*kx)*inv;
    float align=.033f+.967f*powf(max(facing,0.f),spread);
    float low=expf(-1.23f*sq(tau*inv/dominant));
    float high=expf(-fourth(3.3f*k/(tau*meter)));
    float peak=1+2*bell((k*dominant/tau-1.05f)*4);
    a=sqrtf(low*high*peak*align)*inv*inv;
   }
   C h=C(rng.norm(),rng.norm())*a;
   wave[y*N+x]={h,sqrtf(9.81f*k),kx*inv,kz*inv};sum+=2*std::norm(h);
  }
  float mult=rms/sqrtf(sum);
  for(auto& t:wave)t.a*=mult;
 }
 void inverse(vector<C>& src){
  for(int a=0;a<2;a++){
   C* in=a==0?src.data():scratch.data();C* out=a==0?scratch.data():src.data();
   #pragma omp parallel for schedule(static)
   for(int y=0;y<N;y++){
    C row[N];for(int x=0;x<N;x++)row[x]=in[y*N+rev[x]];
    for(int h=1;h<N;h*=2){
     int step=N/(h*2);
     for(int base=0;base<N;base+=h*2)for(int j=0;j<h;j++){
      C b=row[base+j+h]*rot[step*j],a=row[base+j];row[base+j]=a+b;row[base+j+h]=a-b;
     }
    }
    for(int i=0;i<N;i++)out[y+i*N]=row[i];
   }
  }
 }
 void update(float t,float chop){
  #pragma omp parallel for schedule(static)
  for(int y=0;y<N;y++)for(int x=0;x<N;x++){
   int k=y*N+x;
   const Mode& m=wave[k];const Mode& b=wave[at(-x,-y)];
   float angle=-t*m.omega;C phase(cosf(angle),sinf(angle));
   C h=m.a*phase+std::conj(b.a*phase);
   heights[k]=h;
   orbits[k]=h*C(-m.dz*chop,m.dx*chop);
  }
  inverse(heights);inverse(orbits);
  #pragma omp parallel for schedule(static)
  for(int y=0;y<N;y++)for(int x=0;x<N;x++){
   int i=at(x,y),r=at(x+1,y),l=at(x-1,y),a=at(x,y+1),b=at(x,y-1);
   auto d=orbits[i];V off(d.real()*yawx+d.imag()*yawy,heights[i].real(),d.imag()*yawx-d.real()*yawy);
   float scale=meter*.5f;
   C dx=(orbits[r]-orbits[l])*scale,dz=(orbits[a]-orbits[b])*scale;
   float h1=(heights[r]-heights[l]).real()*scale,h2=(heights[a]-heights[b]).real()*scale;
   float J=(1+dx.real())*(1+dz.imag())-dx.imag()*dz.real();
   V grad(-(h1*yawx+h2*yawy),J,h1*yawy-h2*yawx);
   surf[i]={off,1-J,grad};
  }
 }
 inline Sample get(float u,float v)const{
  float x=(u*yawx-v*yawy)*meter,z=(v*yawx+u*yawy)*meter;
  int i=(int)floorf(x),j=(int)floorf(z);
  float fx=x-i,fz=z-j;
  auto &a=surf[at(i,j)],&b=surf[at(i+1,j)],&c=surf[at(i,j+1)],&d=surf[at(i+1,j+1)];
  return {
   mix(mix(a.off,b.off,fx),mix(c.off,d.off,fx),fz),
   mix(mix(a.foam,b.foam,fx),mix(c.foam,d.foam,fx),fz),
   mix(mix(a.sl,b.sl,fx),mix(c.sl,d.sl,fx),fz)
  };
 }
};
struct Spectra{
 Spectrum<256> swell,chop,capillary,ripple;
 void init(){
  swell.init(18971,357.38f,44.6f,1.275f,8.f,-.39f);
  chop.init(11787,58.812f,9.124f,.208f,4.5f,.12f);
  capillary.init(713128,12.763f,1.6723f,.0383f,3.3f,-.79f);
  ripple.init(981,2.6768f,.34f,.0065f,2.24f,.51f);
 }
 void update(float g){
  swell.update(g,1.26f);chop.update(g,1.19f);capillary.update(g,1.17f);ripple.update(g,1.13f);
 }
};
