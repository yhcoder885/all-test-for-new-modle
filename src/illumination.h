#pragma once
#include "geo.h"
namespace film {
// All incident and exitant radiance lives in a linear working space.
const C tungsten={1.f,.484f,.165f}, emerald={.18f,1,.748f}, vapor={.53f,.91f,1};
const V beamDir=norm(V{.56f,1,.369f});
const V sunsetDir=norm(V{-.138f,.062f,1});
inline F hall(F z){return ss(10.2f,15.8f,z);}
inline F outside(F z){return ss(66,84,z);}
struct Lamp{
 V p,halfAxis; C flux; F radius;F extent;bool down;
};
vector<Lamp> lamps;
void lamp(V p,V halfAxis,C flux,F radius,F extent=7,bool down=true){
 lamps.push_back({p,halfAxis,flux,radius,extent,down});
}
inline C skyBounce(V p,V dir){
 F daylight=hall(p.z);
 F up=sat(dir.y);
 C tint=mix(C(.31f,.63f,.735f),C(.125f,.31f,.379f),daylight);
 if(dir.y<0)return C(.067f,.118f,.129f)*(.51f+.24f*dir.z);
 return tint*(.74f+.44f*up);
}
struct Irr{
 C amb;F direct=0;F open=0;
 Irr operator+(Irr b)const{return {amb+b.amb,direct+b.direct,open+b.open};}
 Irr operator-(Irr b)const{return {amb-b.amb,direct-b.direct,open-b.open};}
 Irr operator*(F f)const{return {amb*f,direct*f,open*f};}
};
vector<Irr> lighting;
struct LightList {array<int,16> ids;int count=0;};
constexpr int gx=37,gy=8,gz=67;
LightList active[gx][gy][gz];
inline const LightList& nearby(V p){
 return active[clamp(int(floorf(.5f*p.x+18)),0,gx-1)][clamp(int(floorf(.5f*p.y+2)),0,gy-1)][clamp(int(floorf(.5f*p.z+6)),0,gz-1)];
}
void mapLights(){
 for(int i=0;i<gx;i++)for(int j=0;j<gy;j++)for(int k=0;k<gz;k++){
  auto &l=active[i][j][k];l.count=0;
  V p={2.f*i-35.f,2.f*j-3.f,2.f*k-11.f};
  vector<pair<F,int>> weights;
  for(int m=0;m<int(lamps.size());m++){
   auto &a=lamps[m];F d=length2(p-a.p);
   if(d>sq(a.extent+1.76f))continue;
   weights.push_back({-luma(a.flux)/(.43f+d),m});
  }
  sort(weights.begin(),weights.end());
  for(auto q:weights)if(l.count<int(l.ids.size()))l.ids[l.count++]=q.second;
 }
}
inline V closest(V o,const Lamp& l){
 return l.p+l.halfAxis*clamp(dot(o-l.p,l.halfAxis)/(length2(l.halfAxis)+1e-7f),-1.f,1.f);
}
C bulbs(V o,V n,bool visibility,Rng &r){
 const auto &l=nearby(o);C c;
 for(int i=0;i<l.count;i++){
  const auto &a=lamps[l.ids[i]];
  V v=(visibility?a.p+a.halfAxis*r.sym():closest(o,a))-o;
  F d2=length2(v),nd=dot(n,v);
  if(nd<=0||d2>sq(a.extent))continue;
  F d=sqrtf(d2);V u=v/(d+.000001f);
  if(visibility&&rt::blocked(o,u,d-.08f))continue;
  F coef=(nd/(d+.001f))*sq(1-d2/sq(a.extent));
  if(a.down)coef*=sat(.33f-.74f*u.y);
  c+=a.flux*(coef/(d2+.026f+sq(a.radius)));
 }
 return c;
}
inline Irr interp(const Hit& h,const vector<Irr>& src){
 const auto &p=patches[h.tri->patch];
 F x=(h.tri->second?h.u:h.u+h.v)*(p.w-1);
 F y=(h.tri->second?h.u+h.v:h.v)*(p.h-1);
 int i=min(int(x),p.w-2),j=min(int(y),p.h-2);
 F a=x-i,b=y-j;
 auto q=&src[p.index+j*p.w+i];
 return mix(mix(q[0],q[1],a),mix(q[p.w],q[p.w+1],a),b);
}
inline C sunlight(V p){
 return mix(C(2.62f,2.32f,1.62f),C(2.51f,4.47f,4.21f),hall(p.z));
}
inline Irr approximate(V p,V n,bool contact=false){
 F h=hall(p.z);
 F sky=.6f+.4f*n.y;
 sky*=.33f+.66f*ss(-.1f,1.72f,p.y);
 Rng rng{6023};
 C fill=mix(C(.034f,.061f,.081f),C(.137f,.264f,.29f),h);
 F direct=contact&&n.y>-.63f&&dot(n,beamDir)>0?!rt::blocked(p+n*.004f,beamDir,38)*hall(p.z):0;
 return {fill*sky+bulbs(p+n*.011f,n,false,rng),direct,h*.57f};
}
inline Irr readlight(const Hit& h){
 if(h.tri->patch<0)return approximate(h.p,h.n,!h.dyn);
 return interp(h,lighting);
}
struct BakeSettings{
 int sunCount=4,rays=32,passes=2;
};
void bake(const char *file,bool draft=false){
 Stop timer;
 mapLights();
 lighting.resize(countSamples);
 fprintf(stderr,"geometry %zu triangles, %d probes, %zu lights\n",building.data.size(),countSamples,lamps.size());
 if(file&&filesystem::exists(file)&&filesystem::file_size(file)==sizeof(Irr)*lighting.size()){
  FILE *b=fopen(file,"rb");if(!b)exit(5);
  if(fread(lighting.data(),sizeof(Irr),lighting.size(),b)!=lighting.size())exit(5);
  fclose(b);return;
 }
 BakeSettings opt=draft?BakeSettings{1,6,1}:BakeSettings{16,68,2};
 vector<Irr> direct(countSamples),incoming(countSamples);
 vector<V> coords(countSamples);
 for(auto &q:patches)for(int j=0;j<q.h;j++)for(int i=0;i<q.w;i++){
  int k=q.index+q.w*j+i;Rng r{hash32(k+438)};
  F u=clamp(i/F(q.w-1),.002f,.998f),v=clamp(j/F(q.h-1),.002f,.998f);
  V p=q.p+q.u*u+q.v*v+q.warp*(u*v)+q.n*.003f;
  coords[k]=p;
  F sun=0;
  C a;
  bool check=dot(q.n,beamDir)>-.031f&&p.z>9;
  for(int n=0;n<opt.sunCount;n++){
   if(check){
    V dir=beamDir+V{r.sym(),0,r.sym()}* .019f;
    sun+=rt::blocked(p,dir,35)?0:1;
   }
   a+=bulbs(p,q.n,true,r);
  }
  direct[k]={a/opt.sunCount,sun/opt.sunCount,0};
 }
 timer.mark("direct");
 lighting=direct;
 for(int bounce=0;bounce<opt.passes;bounce++){
  int rays=opt.rays;
  for(auto &q:patches){
   V ex=norm(q.u),ey=cross(q.n,ex);
   for(int k=q.index;k<q.index+q.w*q.h;k++){
    Rng rng{hash32(184327+k)};
    F phase=rng()*tau,op=0;
    C accum;
    V p=coords[k];
    for(int j=0;j<rays;j++){
     F a=(j+.15f+.68f*rng())/rays,phi=phase+j*2.39996323f;
     V d=q.n*sqrtf(1-a)+(ex*cosf(phi)+ey*sinf(phi))*sqrtf(a);
     Hit h;
     if(rt::trace(p,d,h,40)){
      if(h.tri->mat.type==Kind::light)continue;
      C albedo=clip(h.tri->mat.base,0,.78f);
      Irr amb=h.tri->patch>=0?interp(h,lighting):approximate(h.p,h.n);
      C c=amb.amb+sunlight(h.p)*(sat(dot(h.n,beamDir))*amb.direct*.46f);
      c=albedo*c*(h.p.y<-.03f?.48f:.74f);
      F fade=ss(6,28,h.dist);
      accum+=mix(c,skyBounce(p,d),fade*.64f);
      op+=min(.82f,h.dist*.32f);
     }else{
      accum+=skyBounce(p,d);
      op+=1;
     }
    }
    auto a=direct[k];
    a.amb+=accum/F(rays);a.open=op/rays;
    a.amb+=C(.017f,.026f,.034f)*(.21f+.46f*a.open);
    incoming[k]=a;
   }
  }
  lighting.swap(incoming);
  timer.mark("radiosity");
 }
 if(file){
  string tmp=string(file)+".part";
  FILE *b=fopen(tmp.c_str(),"wb");if(!b)exit(5);
  if(fwrite(lighting.data(),sizeof(Irr),lighting.size(),b)!=lighting.size())exit(5);
  fclose(b);rename(tmp.c_str(),file);
 }
}
}
