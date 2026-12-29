#pragma once
#include "base.h"
#include <complex>
namespace film {
// Dispersion is evaluated per spatial mode. The three spectra use unrelated periods.
namespace swell {
constexpr int size=256;
using Complex=complex<float>;
using Buf=array<Complex,size>;
void fft(Buf &values){
 static array<Complex,size> omega=[]{
  array<Complex,size> table;
  for(int i=0;i<size;i++)table[i]={cosf(tau*i/size),sinf(tau*i/size)};
  return table;
 }();
 for(int i=1,j=0;i<size;i++){
  int k=size>>1;
  while(j&k){j^=k;k>>=1;}j^=k;
  if(i<j)swap(values[i],values[j]);
 }
 for(int k=1;k<size;k*=2){
  int step=size/(2*k);
  for(int i=0;i<size;i+=k*2){
   for(int j=0;j<k;j++){
    Complex a=values[i+j],b=omega[j*step]*values[i+j+k];
    values[i+j]=a+b;values[i+j+k]=a-b;
   }
  }
 }
}
struct Mode{Complex init; F omega;};
struct Spectrum{
 F span=1;
 Img<V> img;
 vector<Mode> modes;
 void init(F length,F minL,F maxL,F rms,F speed,U seed){
  span=length;modes.resize(size*size);img.resize(size,size);
  Rng r{seed};F sum=0;
  for(int j=0;j<size;j++)for(int i=0;i<size;i++){
   F x=(i-size/2)*tau/span,z=(j-size/2)*tau/span,k=sqrtf(sq(x)+sq(z))+.00001f;
   F cosine=(.864f*x+.504f*z)/k;
   F w=2*pi/k;
   F a=(.22f+.78f*sq(cosine))*expf(-sq(w/maxL)-sq(minL/w))/(k*k);
   if(k<.0001f)a=0;
   auto &m=modes[j*size+i];m.init={a*r.sym(),a*r.sym()};
   m.omega=speed*sqrtf(k*9.81f+.0000728f*k*k*k)*(cosine<0?1:-1);
   sum+=std::norm(m.init)*.5f;
  }
  for(auto &m:modes)m.init*=rms/sqrtf(sum);
 }
 void move(F seconds){
  static Buf v[size];static F temp[size][size];
  for(int j=0;j<size;j++){
   for(int i=0;i<size;i++){
    auto &m=modes[j*size+i];F a=m.omega*seconds;
    v[j][i]=m.init*Complex(cosf(a),sinf(a));
   }
   fft(v[j]);
  }
  Buf col;
  for(int i=0;i<size;i++){
   for(int j=0;j<size;j++)col[j]=v[j][i];
   fft(col);
   for(int j=0;j<size;j++)temp[j][i]=((i+j)&1?-1:1)*col[j].real();
  }
  F f=size/(span*2);
  for(int j=0;j<size;j++)for(int i=0;i<size;i++){
   F x=(temp[j][(i+1)&255]-temp[j][(i-1)&255])*f;
   F z=(temp[(j+1)&255][i]-temp[(j-1)&255][i])*f;
   img(i,j)={x,temp[j][i],z};
  }
 }
 inline V sample(V p)const{return img.uv(p.x/span,p.z/span);}
} wide,small,ripple,ceiling,chop;
Img<F> caustic;
Img<F> causticMip[5];
constexpr int canvas=512;
void init(){
 wide.init(13.35f,.295f,3.09f,.0098f,.8f,10036);
 small.init(3.56f,.078f,.46f,.00136f,.78f,827);
 ripple.init(.873f,.023f,.103f,.000181f,.74f,35127);
 ceiling.init(24.33f,.41f,4.76f,.071f,.73f,8832);
 chop.init(5.51f,.103f,.84f,.0065f,.76f,34374);
 caustic.resize(canvas,canvas);
 for(int i=0;i<5;i++)causticMip[i].resize(canvas>>(i+1),canvas>>(i+1));
}
void photons(){
 // Refracted flux splatted on the receiving plane. Folds form naturally as the surface rolls.
 fill(caustic.data.begin(),caustic.data.end(),0.f);
 for(int j=0;j<1024;j++)for(int i=0;i<1024;i++){
  V a=small.img.uv(i/1024.f,j/1024.f);
  F x=.5f*i-127*a.x,y=.5f*j-127*a.z;
  int l=int(floorf(x)),k=int(floorf(y));x-=l;y-=k;
  caustic(l&511,k&511)+=.25f*(1-x)*(1-y);
  caustic((l+1)&511,k&511)+=.25f*x*(1-y);
  caustic(l&511,(k+1)&511)+=.25f*(1-x)*y;
  caustic((l+1)&511,(k+1)&511)+=.25f*x*y;
 }
 for(int i=0;i<5;i++){
  auto &src=i?causticMip[i-1]:caustic;
  auto &dst=causticMip[i];
  for(int j=0;j<dst.h;j++)for(int k=0;k<dst.w;k++)
   dst(k,j)=(src(2*k,2*j)+src(2*k+1,2*j)+src(2*k,2*j+1)+src(2*k+1,2*j+1))*.25f;
 }
}
void move(F s){
 wide.move(s);small.move(s);ripple.move(s);ceiling.move(s);chop.move(s);
 photons();
}
struct Ring{V p;F born,size;};
vector<Ring> rings;
void circles(F x,F z,F born,F force){rings.push_back({{x,0,z},born,force});}
F harmonic(F u){return (u<0?0.f:1.f)*sinf(u);}
V boatPosition(F s);
inline V disturbance(V p){
 V add;
 for(auto &e:rings){
  F age=t-e.born;if(age<0||age>2.4f)continue;
  F u=p.x-e.p.x,v=p.z-e.p.z,d2=u*u+v*v;
  if(d2>1.6f)continue;
  F r=sqrtf(d2)+.0001f;
  F vphase=r-.357f*age;
  F angle=92.f*vphase/(1+.24f*age);
  F amp=e.size*.0026f*ss(0,.07f,age)*ss(2.4f,.85f,age)*bell(vphase/(.095f+.04f*age))/(1+3.95f*r);
  F slope=amp*92*cosf(angle)/(r*(1+.24f*age));
  add+=V{u*slope,sinf(angle)*amp,v*slope};
 }
 return add;
}
inline V lower(V p,bool fine){
 F g=ss(10.7f,17.9f,p.z);
 V v=wide.sample(p)*(.304f+.674f*g);
 v+=small.sample(p)*(.568f+.521f*g);
 if(fine)v+=ripple.sample(p)*(.458f+.41f*g);
 if(fine)v+=disturbance(p);
 return v;
}
inline V sea(V p,bool above){
 // Two separate gravity-wave trains. The sign of the height is
 // applied at the interface. The gradient stays in the liquid frame.
 V q=p;
 if(above){
  q.x=-p.z+15.651f;q.z=p.x+9.741f;
 }
 V longwave=ceiling.sample(q*.617f);
 longwave*=.322f;
 longwave.x*=.617f;longwave.z*=.617f;
 V w=wide.sample(q)*.954f+longwave+chop.sample(q)*.438f+small.sample(q)*.524f;
 if(above)w=V{w.z,w.y,-w.x};
 return w;
}
inline V upper(V p){
 V a=ceiling.sample(p),b=chop.sample(p);
 return a+b*.61f;
}
inline F lens(V p,F footprint=0){
 F x=.172f*(p.x-.55f*p.y+.24f*p.z),y=.19f*(p.z-.412f*p.y);
 if(footprint<.0074f)return caustic.uv(x,y);
 F level=clamp(log2f(footprint*133.f),0.f,4.995f);
 int k=int(level);
 return mix((k?causticMip[k-1]:caustic).uv(x,y),causticMip[k].uv(x,y),level-k);
}
}
}
