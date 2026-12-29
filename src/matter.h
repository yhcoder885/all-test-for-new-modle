#pragma once
#include "geo.h"
#include "swell.h"
namespace film {
struct Relief {V color,n;F rough,spec;};
namespace wear {
Img<C> stone[8],slope[8];
void generate(){
 constexpr int D=1024;
 stone[0].resize(D,D);slope[0].resize(D,D);
 Rng r{312777};
 for(int j=0;j<D;j++)for(int i=0;i<D;i++){
  F x=F(i)/D,y=F(j)/D;
  auto period=[&](int base,F off){
   F sum=0,power=.532f;
   for(int k=base;k<1024;k*=2){
    F a=x*k,b=y*k;
    int p=int(a),q=int(b);
    auto rand=[&](int i,int j){return uniform(key((i&(k-1))+int(off),j&(k-1)));};
    F u=herm(a-p),v=herm(b-q);
    sum+=power*mix(mix(rand(p,q),rand(p+1,q),u),mix(rand(p,q+1),rand(p+1,q+1),u),v);
    power*=.546f;
   }
   return sum;
  };
  F a=period(4,51),b=period(32,77),c=period(128,991);
  F pore=sq(ss(.192f,.027f,c));
  stone[0](i,j)={a-.5f,b-.5f,c-.5f+.166f*r.sym()-pore*.82f};
 }
 for(int j=0;j<D;j++)for(int i=0;i<D;i++){
  auto height=[](int i,int j){
   V c=stone[0](i&1023,j&1023);return c.x*1.2f+c.y*.72f+c.z*.6f;
  };
  slope[0](i,j)={height(i-1,j)-height(i+1,j),height(i,j-1)-height(i,j+1),r.sym()};
 }
 for(int m=1;m<8;m++){
  int size=D>>m;
  auto shrink=[&](Img<C>* a){
   a[m].resize(size,size);
   auto &p=a[m-1];
   for(int j=0;j<size;j++)for(int i=0;i<size;i++){
    a[m](i,j)=(p(i*2,j*2)+p(i*2+1,j*2)+p(i*2,j*2+1)+p(i*2+1,j*2+1))*.25f;
   }
  };
  shrink(stone);shrink(slope);
 }
}
inline V lookup(Img<C>* a,F u,F v,F footprint){
 F f=clamp(log2f(max(.5f,footprint*1024)),0.f,6.998f);
 int k=int(f);
 if(k==0&&f==0)return a[0].uv(u,v);
 return mix(a[k].uv(u,v),a[k+1].uv(u,v),f-k);
}
}
inline V axes(const Hit& h){
 V n=absvec(h.gn);
 if(n.y>n.x&&n.y>n.z)return {h.p.x,h.p.z,1};
 if(n.x>n.z)return {h.p.z,h.p.y,0};
 return {h.p.x,h.p.y,2};
}
Relief material(const Hit& h,V view,F footprint,bool simple=false){
 const auto &m=h.tri->mat;V p=h.p,n=h.n;
 C color=m.base;
 F rough=m.rough,spec=.042f;
 V uv=axes(h);
 F u=uv.x,v=uv.y;
 F ndv=abs(dot(n,view));
 F pixel=footprint/(.215f+.86f*ndv);
 F wet=ss(.87f,-.1f,p.y);
 F dirt=0;
 auto tex=wear::lookup(wear::stone,u*.37f,v*.37f,pixel*.36f);
 V b=wear::lookup(wear::slope,u*.519f,v*.519f,pixel*.49f);
 F grayNoise=tex.x+.76f*tex.y+tex.z*.39f;
 F du=b.x,dv=b.y;
 F weather=noise(u*.87f+11,p.z*.93f+p.y*1.27f);
 F drip=ss(.481f,.883f,noise(u*6+.01f,v*.283f+4)*.81f+.5f*tex.y+.17f*weather);
 F colorStain=ss(.39f,.845f,weather+.25f*grayNoise+drip*.25f);
 switch(m.type){
 case Kind::ceramic:{
  F size=p.z>14?.16f:.147f;
  if(uv.z==1)size=p.y<-.4f?.164f:.213f;
  F x=u/size,z=v/size;
  int ix=floorf(x),iz=floorf(z);
  U id=key(ix,iz);
  F random=uniform(id);
  F dx=frac(x)-.5f,dz=frac(z)-.5f;
  F layer=(.5f-max(abs(dx),abs(dz)))*size;
  F damage=ss(.057f,.211f,tex.y*.35f+tex.z*.56f);
  F gap=.00116f+.00052f*random+.00043f*tex.z+.00064f*damage;
  F joint=ss(gap+pixel*.56f+.0004f,gap-pixel*.56f,layer);
  F miplevel=ss(.023f,.112f,pixel);
  joint=mix(joint,.036f,miplevel);
  F tilt=uniform(hash32(id))-.5f;
  F bevel=.46f*bell((layer-gap-.0012f)/(.00129f+pixel*.25f))*ss(.014f,.002f,pixel);
  du=.029f*du+.017f*dx+.027f*tilt;
  dv=.029f*dv+.018f*dz+.028f*(random-.5f);
  if(abs(dx)>abs(dz))du+=copysignf(bevel,dx);else dv+=copysignf(bevel,dz);
  F chip=ss(.008f,0,layer)*damage;
  F salt=ss(.058f,.012f,abs(p.y-.142f+.028f*tex.x));
  dirt=.089f*drip+.159f*colorStain+wet*.112f+.171f*chip;
  color*=((.94f+.13f*random+.083f*grayNoise)*(1-dirt));
  color+=C(.103f,.097f,.086f)*salt*(.613f+.65f*tex.z);
  color=mix(color,C(.107f,.114f,.11f)*(.74f+.42f*grayNoise-.35f*drip),joint);
  if(uv.z!=1){
   F damp=.64f*ss(1.05f,.117f,p.y-.27f*drip-.16f*tex.x);
   F old=ss(.393f,.691f,weather+.33f*grayNoise);
   F mineral=bell((p.y-.278f-.049f*grayNoise-.034f*old)*49);
   color*=1.f-.28f*damp-.139f*drip*old;
   color=mix(color,C(.425f,.427f,.362f),min(.471f,mineral*old*.45f));
   F cracked=ss(.82f,.97f,random)*ss(.83f,.38f,p.y);
   F loose=cracked*ss(.311f,.482f,dx*.72f+dz*.537f+.173f*tex.y+.041f*tex.z);
   color=mix(color,C(.076f,.073f,.051f)*(.76f+.393f*grayNoise),loose);
   if(p.y>-.011f){
    F film=ss(.142f,.0f,p.y+.028f*tex.x);
    color=mix(color,C(.031f,.059f,.037f),.43f*film*(.6f+.39f*old));
   }
  }
  rough=mix(.179f+.13f*random+.083f*tex.x-.091f*wet,.581f,joint);
  break;
 }
 case Kind::concrete:
 case Kind::plaster:{
  bool cast=m.type==Kind::concrete;
  F aggregate=grayNoise+tex.z*.77f;
  F mark=0;
  if(cast){
   F a=tile(u,1.1f),b=tile(v,1.48f);
   mark+=.18f*ss(.014f,.001f,min(abs(a),abs(b)));
   F d=sqrtf(sq(abs(a)-.218f)+sq(abs(b)-.55f));
   mark+=.67f*ss(.027f,.016f,d);
   mark-=.13f*bell((d-.026f)/.008f);
  }
  F mildew=ss(.48f,1,weather*.92f+aggregate*.23f+drip*.24f);
  color*=max(.155f,1+.25f*aggregate-.23f*drip-.31f*mildew-.32f*wet-mark);
  color=mix(color,C(.116f,.113f,.068f),mildew*.16f);
  F amt=cast?.416f:.237f;
  color*=1.f-.119f*ss(.4f,.79f,drip+aggregate*.46f);
  du*=amt;dv*=amt;rough-=.36f*wet;
  break;
 }
 case Kind::enamel:case Kind::iron:{
  F r=max(.6f*wet,ss(1.513f,2.41f,p.y)*.14f);
  F corrosion=ss(.62f,.86f,.47f*grayNoise+.27f*weather+.37f*drip+.42f*r+.19f*tex.z);
  color*=.937f+.21f*grayNoise-.32f*drip;
  F scuff=ss(.074f,.212f,tex.z*.53f+tex.y*.37f)*ss(.591f,.837f,weather+.21f*tex.x);
  F streak=ss(.674f,.81f,noise(u*71.f,v*.793f)*.62f+.31f*weather+.214f*tex.y);
  color=mix(color,C(.223f,.157f,.092f),.163f*scuff);
  color*=1.f-.136f*streak;
  color=mix(color,C(.215f,.086f,.023f)*(1+.66f*tex.z),corrosion);
  rough+=.27f*corrosion+.12f*tex.x-.104f*wet;
  du*=.108f+.28f*corrosion;dv*=.108f+.28f*corrosion;
  if(m.type==Kind::iron)spec=.185f;
  break;
 }
 case Kind::brass:case Kind::bronze:case Kind::chrome:{
  F f=.029f+.05f*wet+.07f*drip;
  du*=f;dv*=f;
  rough+=.19f*colorStain+.054f*grayNoise-.07f*wet;
  spec=m.type==Kind::chrome?.83f:.51f;
  color*=1-.279f*colorStain;
  break;
 }
 case Kind::wood:{
  F vein=noise(u*216.f+.746f*tex.x,v*4.01f+u*3.9f);
  color*=.86f+.37f*tex.x+.53f*(vein-.5f)*ss(.018f,.001f,pixel)-.175f*wet;
  du*=.13f;dv*=.093f;rough-=.18f*wet;break;
 }
 case Kind::paper:{
  V r=ship.local(p);
  F x=r.x,y=r.y+.35f*abs(r.z);
  C fibre=wear::lookup(wear::stone,7.26f*x+2.f*y,4.28f*y-1.82f*x,pixel*5.3f);
  F pulp=.61f*fibre.x+.94f*fibre.y+.76f*fibre.z;
  F stain=ss(.023f,.004f,r.y+.008f*pulp+.005f*sin(89*x));
  F thread=ss(.00028f+pixel,.0f,abs(tile(y+.23f*x,.0097f)))*ss(.0028f,.0004f,pixel);
  F fold=bell((y-.047f-.493f*x)/(.00054f+pixel))+.67f*bell((y-.048f+.484f*x)/(.00073f+pixel));
  F emboss=abs(sqrtf(sq(x-.081f)+sq(y-.061f))-.0314f);
  F seal=(.34f*ss(.00133f+pixel,.0004f,emboss)+.24f*ss(.00072f+pixel,.00021f,abs(emboss-.00307f)))*ss(.004f,.00046f,pixel);
  color*=max(.41f,.96f-.39f*stain+.193f*pulp+.132f*fold);
  color=mix(color,C(.16f,.071f,.023f),.136f*thread+seal);
  du=pulp*.043f+.061f*fold;dv=fibre.y*.083f;rough+=.054f-.38f*stain;
  break;
 }
 default:du*=.04f;dv*=.04f;break;
 }
 V bump=uv.z==1?V{du,0,dv}:uv.z==0?V{0,dv,du}:V{du,dv,0};
 V bumped=norm(n+bump-n*dot(n,bump));
 if(dot(bumped,view)>-.01f)bumped=n;
 return {clip(color,0.f,16.f),bumped,clamp(rough,.062f,.93f),spec};
}
}
