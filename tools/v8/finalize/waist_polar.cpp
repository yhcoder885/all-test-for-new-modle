// Plane-segment coverage of triangulated opaque garment, not a bounds/pixel heuristic.
#include <cmath>
#include <algorithm>
#include <vector>
struct P { double x,y,z; };
struct S { double u,v; };
static inline P at(const double*a){return {a[0],a[1],a[2]};}
static inline P lerp(const P&a,const P&b,double t){return {a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t,a.z+(b.z-a.z)*t};}
static bool segment(const double*t,double x0,double y0,double c,double s,double rlo,double rhi,double zmn,double zmx,S&out){
 P a[3]={at(t),at(t+3),at(t+6)};double pr[3],rr[3];
 if(std::max({a[0].z,a[1].z,a[2].z})<zmn||std::min({a[0].z,a[1].z,a[2].z})>zmx)return false;
 for(int i=0;i<3;++i){a[i].x-=x0;a[i].y-=y0;pr[i]=-s*a[i].x+c*a[i].y;rr[i]=c*a[i].x+s*a[i].y;}
 if(std::max({rr[0],rr[1],rr[2]})<rlo||std::min({rr[0],rr[1],rr[2]})>rhi)return false;
 if(std::min({pr[0],pr[1],pr[2]})>0||std::max({pr[0],pr[1],pr[2]})<0)return false;
 P pp[6];int n=0;
 for(int i=0;i<3;++i){int j=(i+1)%3;double pi=pr[i],pj=pr[j];if(pi==0.)pp[n++]=a[i];
  if((pi<0.&&pj>0.)||(pi>0.&&pj<0.))pp[n++]=lerp(a[i],a[j],pi/(pi-pj));}
 if(n==0)return false;
 // A triangle coplanar with this ray plane may contribute multiple edges.
 double lo=1000,hi=-1000;
 for(int i=0;i<n;++i){int j=(i+1)%n;double r0=c*pp[i].x+s*pp[i].y,r1=c*pp[j].x+s*pp[j].y,z0=pp[i].z,z1=pp[j].z;
  if(r0>r1){std::swap(r0,r1);std::swap(z0,z1);}if(r1<rlo||r0>rhi)continue;
  if(r1-r0>1e-14){double m=(z1-z0)/(r1-r0),v=z0,w=z1;if(r0<rlo)v=z0+(rlo-r0)*m;if(r1>rhi)w=z0+(rhi-r0)*m;lo=std::min({lo,v,w});hi=std::max({hi,v,w});}
  else{lo=std::min({lo,z0,z1});hi=std::max({hi,z0,z1});}
 }
 if(hi<lo)return false;out={std::max(lo,zmn),std::min(hi,zmx)};return out.u<=out.v;
}
extern "C" int waist(const double*W,int wn,const double*U,int un,const double*center,int A,double rlo,double rhi,double reserve,double*tab){
 std::vector<S> waist,upper;waist.reserve(96);upper.reserve(96);int bad=0;
 for(int k=0;k<A;++k){const double p=k*6.2831853071795864769/A,c=std::cos(p),s=std::sin(p);S interval;double whi=-1000,wlo=1000;
  waist.clear();upper.clear();
  for(int j=0;j<wn;++j)if(segment(W+j*9,center[0],center[1],c,s,rlo,rhi,.82,1.22,interval)){
   whi=std::max(whi,interval.v);wlo=std::min(wlo,interval.u);waist.push_back(interval);}
  double *o=tab+k*5;
  if(whi<.9||whi>1.15){bad++;for(int l=0;l<5;++l)o[l]=-999;continue;}
  double minU=1000;for(int j=0;j<un;++j)if(segment(U+j*9,center[0],center[1],c,s,rlo,rhi,whi-.075,whi+reserve+.001,interval)){
   minU=std::min(minU,interval.u);upper.push_back(interval);}
  std::sort(upper.begin(),upper.end(),[](S a,S b){return a.u<b.u;});
  double h=whi,big=0,total=0;
  for(auto q:upper){if(q.v<whi)continue;if(q.u>whi+reserve)break;
   if(q.u>h){double gap=q.u-h;big=std::max(big,gap);total+=gap;}h=std::max(h,q.v);}
  if(h<whi+reserve){double gap=whi+reserve-h;big=std::max(big,gap);total+=gap;}
  o[0]=big;o[1]=total;o[2]=whi-minU;o[3]=whi;o[4]=wlo;
 }
 return bad;
}
