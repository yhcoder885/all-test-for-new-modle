#pragma once
// Included by water.h inside namespace water.
struct Cap{F h,cover,run;};
struct Film{C c;F a;};
Cap surface[N];
Film coating[N],softened[N];

inline void wet(int n,F height,F alpha,bool trail=false){
 auto &q=surface[n];
 q.h=max(q.h,height);
 if(trail)q.run=max(q.run,alpha);
 q.cover=max(q.cover,alpha);
}
inline void track(F x,F y,F r,F thickness,F opacity){
 if(r<.63f||opacity<.018f)return;
 for(int j=max(0,int(y-r));j<min(H,int(y+r+1));j++){
  F v=sq((j-y)/r);
  for(int i=max(0,int(x-r));i<min(W,int(x+r+1));i++){
   F u=1-v-sq((i-x)/r);
   if(u>0)wet(j*W+i,thickness*u,opacity*sqrtf(u),true);
  }
 }
}
void printCap(const Bead& d,F age){
 // The footprint trails behind its centre of mass. Advancing and receding
 // contact angles depend on speed. Perturbations are pinned to the coating.
 F speed=sqrtf(sq(d.vx)+sq(d.vy)+.001f);
 F impact=bell((age-.039f)*34);
 F r=d.r*ss(-.017f,.042f,age)*(1+.225f*impact);
 if(r<.61f)return;
 F x=d.x,y=d.y;
 F ex=d.vx/speed,ey=d.vy/speed;
 F slip=ss(17.f,315.f,speed);
 F shape=.145f+.161f*sinf(d.phase*4.8f);
 F stretch=.091f+.711f*slip+.135f*impact+shape*.44f;
 F span=r*(1.19f+stretch);
 F inv=1.f/r;
 F swivel=.246f*sinf(d.phase*1.881f);
 F rib=.11f*cosf(d.phase);
 F scale=ss(3,12,r);
 F rough=.083f+.149f*scale;
 for(int j=max(0,int(y-span));j<min(H,int(y+span+1));j++)for(int i=max(0,int(x-span));i<min(W,int(x+span+1));i++){
  F dx=(i-x)*inv,dy=(j-y)*inv;
  F a=dx*ey-dy*ex;
  F b=dx*ex+dy*ey;
  F tension=ss(.51f,-1.22f,b);
  b/=1+stretch*tension;
  a*=(1+.268f*slip*tension+.18f*shape*b);
  a+=swivel*b+.061f*sinf(d.phase+3.29f*b)+rib*b*b;
  F ripple=noise(i*.059f+41.34f,j*.053f)-.5f;
  F cap=sq(a)+sq(b+.063f*sinf(d.phase+4.7f*a))+rough*ripple;
  if(cap>1.263f)continue;
  F theta=ss(1.236f,.639f,cap);
  F f=sat(1-.897f*cap);
  F h=r*(.41f+.122f*scale)*(f*(.76f+.24f*f));
  wet(j*W+i,h,d.alpha*theta);
 }
}
void material(int n,int i,int j){
 auto d=surface[n];
 if(d.cover<.001f){coating[n]={};return;}
 F dx=.5f*(surface[n+(i<W-1)].h-surface[n-(i>0)].h);
 F dy=.5f*(surface[n+(j<H-1?W:0)].h-surface[n-(j>0?W:0)].h);
 F m=1/sqrtf(1.f+sq(dx)+sq(dy));
 dx*=m;dy*=m;
 // Snell's-law approximation through the film's two interfaces. A large
 // bead inverts the ridge/sky boundary. A thin track only distorts it.
 F amount=.41f+.59f*ss(.51f,9.1f,d.h);
 F u=i+dx*(421.f*amount),v=j+dy*(689.f*amount);
 C c=sample(tmp,u,v);
 F ground=ss(H-.24f*H,H+236.f,v),sky=ss(101.f,-127.f,v);
 c=mix(c,C(22,42,32),ground*.77f);
 c=mix(c,C(121,138,145),sky*.83f);
 F fresnel=ss(.94f,.72f,m);
 F dark=.082f+.293f*fresnel;
 F silver=ss(-.146f,-.67f,dy)*(.22f+.34f*ss(.58f,1.f,m));
 F shine=bell((dy+.351f)*7.64f)*bell((dx+.08f-j*.00024f)*4.54f)*(.68f+.31f*ss(0,4,d.h));
 F hotspot=bell((dy-.33f)*10.41f)*bell((dx-.295f)*12.82f);
 F rim=ss(.96f,.66f,m)*(.26f+.74f*ss(-.15f,-.63f,dy));
 C glow=C(54,57,53)*(silver+.72f*shine)+C(111,118,111)*hotspot+C(41,47,46)*rim;
 c=c*(1-dark)+glow;
 if(d.run>.003f){
  F tube=ss(.02f,.1f,d.run)*sat(d.run/d.cover);
  F angle=clamp((dx-.232f*dy)*4.57f,-1.f,1.f);
  F shine=ss(-.136f,.937f,-angle);
  c+=C(41,44,40)*(tube*(1.082f*shine-.93f*angle));
 }
 F alpha=d.cover*(.91f+.072f*ss(.16f,2.5f,d.h));
 coating[n]={c*alpha,alpha};
}
inline Film soften(Film a,Film b,Film c,Film d,Film e,Film f,Film g){
 constexpr F u=.072f,v=.124f,w=.188f,s=1-2*(u+v+w);
 return {(a.c+g.c)*u+(b.c+f.c)*v+(c.c+e.c)*w+d.c*s,
         (a.a+g.a)*u+(b.a+f.a)*v+(c.a+e.a)*w+d.a*s};
}
void wetGlass(int frame){
 simulate();
 for(const auto& d:arrivals){
  F age=T-d.birth;
  if(age<-.052f||age>0.f||d.r<8.5f)continue;
  F traveling=(-age/.052f);
  V dir=V(.61f+.42f*surge(T),1,0).norm();
  V p{d.x,d.y,.167f};
  p=p-dir*(traveling*(d.r*7.1f+78));
  F r=d.r*(.13f+.62f*sq(1-traveling));
  exposure(p-dir*(83.f+2.4f*d.r),p,r,.195f*ss(.99f,.17f,traveling),C(224,238,244),.841f);
 }
 fill_n(surface,N,Cap{});
 for(int f=max(0,frame-151);f<=frame;f++){
  F t=(frame-f)/60.f;
  for(const auto& path:trails[f]){
   F age=t*(.69f+.41f*noise(path.y*.043f,path.angle+6));
   F dropoff=ss(2.31f,.0f,age)/(1+1.36f*age);
   F r=path.r*(.56f+.44f*dropoff);
   F opacity=(.314f+.17f*path.drag)*dropoff;
   F height=r*(.204f+.12f*path.drag)*sqrtf(dropoff);
   track(path.x,path.y,r,height,opacity);
  }
 }
 // Small satellites on the same impact ray merge optically into the track.
 for(const auto& d:arrivals){
  F age=T-d.birth;
  if(age<0||age>2.77f||d.r<12.1f)continue;
  Rng rng{hash32(int(d.phase*14514.f)+8711)};
  for(int i=0;i<7;i++){
   F sign=rng.s(),v=rng.s();
   F span=(.83f+1.99f*rng())*d.r*(.34f+.66f*ss(0,.107f,age));
   F r=d.r*(.056f+.154f*rng());
   F angle=rng();
   F slide=age*(2.47f+5.71f*angle);
   F x=d.x+span*(sign+.46f)+.23f*slide;
   F y=d.y+span*(v+.21f)+slide;
   F alpha=.57f*ss(2.77f,.59f,age)*ss(.0f,.032f,age);
   track(x,y,r,.68f*r,alpha);
  }
 }
 for(const auto& d:frames[frame])printCap(d,T-d.birth);

 blur(result,tmp,5);
 for(int j=0;j<H;j++)for(int i=0;i<W;i++)material(j*W+i,i,j);
 // Defocus both premultiplied energy and area to avoid a hard icon-like rim.
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  int n=j*W+i;auto p=&coating[n];
  softened[n]=i<3||i>=W-3?*p:soften(p[-3],p[-2],p[-1],*p,p[1],p[2],p[3]);
 }
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  int n=j*W+i;auto p=&softened[n];
  Film q=j<3||j>=H-3?*p:soften(p[-3*W],p[-2*W],p[-W],*p,p[W],p[2*W],p[3*W]);
  result[n]=result[n]*(1-q.a)+q.c;
 }
}
