#pragma once
#include "valley.h"

namespace fieldwork {
namespace eveningair {
// Integrated incident radiance, sampled on camera rays and reconstructed
// at the depth of each stem, seed or tree. The canopy casts into this field.
constexpr int stride=8, SX=W/stride+1,SY=(H+stride-1)/stride+1,SL=29;
struct Integral {C light;F pass;};
Integral air[SY][SX][SL];
inline Integral blend(Integral a,Integral b,F t){return {mix(a.light,b.light,t),mix(a.pass,b.pass,t)};}
void build(){
 for(int j=0;j<SY;j++)for(int i=0;i<SX;i++){
  V ray=cam.ray(i*stride,j*stride);
  V dir=ray.norm();
  F d=1.f-dir.dot(sun.norm());
  F phase=1.f/(1.f+d*17.f);
  F glint=1.f/(1.f+d*153.f);
  F lengths=ray.len();
  Integral accu{{},1};
  auto dest=air[j][i];
  dest[0]=accu;
  for(int k=1;k<SL;k++){
   F z=.325f*(k*k-k+.5f);
   F step=.325f*(2*k-1)*lengths;
   V p=cam.pos+ray*z;
   F h=p.y+.059f*z;
   F blanket=bell((h-.66f)*.27f);
   F curl=noise(p.x*.13f-.175f*T,p.z*.14f+p.y*.277f);
   F wisps=plume(V{p.x*.407f-.295f*T,p.y*.857f,p.z*.318f});
   F mist=sat(.49f+.82f*(curl-.447f)+.5f*(wisps-.46f));
   // A broad break in the cloud deck casts coherent light through
   // successive parcels of low fog along the true solar direction.
   F sx=p.x-p.z*sun.x,sy=p.y-p.z*sun.y;
   F cloud=noise(sx*.186f-.138f*T,sy*.268f+.027f*T);
   F edge=noise(.449f*sx-.229f*T,.766f*sy+.087f*sx+.068f*T);
   F opening=ss(.309f,.742f,.682f*cloud+.318f*edge);
   F bank=bell(.844f*(h-.4f))*ss(.44f,.77f,mist);
   F depth=ss(2,22,z),distance=ss(49,168,z);
   F density=.00083f+.00337f*depth+.00471f*distance;
   density+=blanket*mist*(.00271f+.00346f*depth)+.00478f*bank*depth;
   F transmitted=expf(-density*step);
   F lit=longshadow::lit(p);
   F trans=ss(.362f,.85f,curl)*.449f;
   F beam=(.17f+.83f*lit)*(.767f+trans)*(.896f+.276f*opening);
   C shade=mix(C(59,77,99),C(151,138,157),distance);
   C direct=mix(C(192,137,83),C(216,149,89),depth);
   direct+=C(82,66,26)*(phase+.91f*glint);
   direct+=C(123,117,71)*(phase*phase*beam+.68f*glint);
   F warmth=.26f+.54f*depth+.14f*distance;
   C fog=mix(shade,direct,warmth*(.213f+.787f*beam));
   fog+=C(98,78,31)*(opening*phase*depth*(.17f+.65f*lit)*(.41f+.728f*mist+.423f*bank));
   fog=mix(fog,C(188,146,142)+C(111,87,66)*phase,distance*.85f);
   accu.light+=(fog*fog)*(accu.pass*(1-transmitted));
   accu.pass*=transmitted;
   dest[k]=accu;
  }
 }
}
void apply(){
 build();
 V s=cam.screen(cam.pos+sun*420);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  auto &p=field[y*W+x];
  F d=sq((x-s.x)/cam.focal)+sq((y-s.y)/cam.focal);
  F glare=.094f/(1+7*d)+.166f/(1+82*d)+.392f/(1+264*d);
  if(p.z<400){
   F f=min(SL-1.01f,sqrtf(p.z/.325f));int k=f;
   int i=x/stride,j=y/stride;
   F u=(x-i*stride)*(1.f/stride),v=(y-j*stride)*(1.f/stride);
   auto a=[&](int x,int y){return blend(air[y][x][k],air[y][x][k+1],f-k);};
   auto haze=blend(blend(a(i,j),a(i+1,j),u),blend(a(i,j+1),a(i+1,j+1),u),v);
   p.col=rootC((p.col*p.col)*haze.pass+haze.light);
  }
  p.col+=C(184,121,58)*(glare*ss(257,57,lum(p.col)));
 }
}
}
} // fieldwork
