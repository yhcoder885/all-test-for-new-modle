#pragma once
#include "shade.h"
namespace film {
Img<Sample> image;
Img<C> exposed,formed,bloom,gate;
vector<unsigned char> display;
namespace lens {
using M=air::Medium;
Img<M> front,back;
Img<F> coc;
inline F occlusion(int i,int j,const Sample &s){
 if(!s.layer||s.depth>23)return 1;
 V dir=eye.ray(i+.5f,j+.5f);
 V n=s.normal;
 F a=dot(n,dir),b=dot(n,eye.rt),c=dot(n,eye.up);
 F px=s.depth/eye.fl;
 F radius=min(.362f,.102f+.073f*s.depth);
 F u,v;sincosf(uniform(key(i,j))*tau,&u,&v);
 F sum=0;
 // Contact dirt/shadow at the feet of objects, not a dark contour around them.
 F size=clamp(radius/px,3.f,.073f*W);
 for(int k=0;k<9;k++){
  F step=size*sq((k+.87f)*.1111f);
  F x=u*step,y=v*step;
  int l=clamp(int(i+.5f+x),0,W-1),m=clamp(int(j+.5f-y),0,H-1);
  F gap=image(l,m).depth-s.depth;
  F next=-.73737f*u-.67549f*v;
  v=.67549f*u-.73737f*v;u=next;
  if(abs(gap)>radius)continue;
  F length=sqrtf(sq(gap)+sq(step*px));
  F weight=sat((gap*a+px*(b*x+c*y))/(.0031f+length)-.112f);
  sum+=weight*sq(sat(1-length/radius));
 }
 return 1-sat(sum*.1555f)*ss(23,9,s.depth);
}
void sensor(){
 exposed.resize(W,H);
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  const auto &p=image(i,j);
  auto a=stage==2?M{{},1.f}:air::read(i,j,p.depth);
  F occ=occlusion(i,j,p);
  exposed(i,j)=clip(p.c*min(occ+.025f,1.f)*a.T+a.color,0.f,18.f);
 }
}
inline F cocRadius(F depth){
 F f=eye.fl*(.036f/W);
 F k=.5f*f*eye.fl/(eye.aperture*(1.f-f/eye.focus));
 return clamp(k*(1.f/max(depth,.019f)-1.f/eye.focus),-.031f*W,.034f*W);
}
void focus(){
 // Scatter a circle of confusion per source sample. Horizontal difference
 // arrays make large disks linear in the radius. The foreground has its own
 // coverage so an in-focus edge does not get a halo of background colour.
 formed.resize(W,H);front.resize(W+1,H);back.resize(W+1,H);
 coc.resize(W,H);
 fill(front.data.begin(),front.data.end(),M{{},0});
 fill(back.data.begin(),back.data.end(),M{{},0});
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  const Sample &s=image(i,j);
  F d=s.depth;
  F inv=1.f/sqrtf(1+(sq(i+.5f-W*.5f)+sq(j+.5f-H*.5f))/sq(eye.fl));
  F r=coc(i,j)=cocRadius(d*inv);
  auto& target=r>1.025f?front:back;
  F rr=abs(r);
  C c=exposed(i,j);
  auto add=[&](int x,int y,F f){
   M &a=target(x,y);
   a.color+=c*f; a.T+=f;
  };
  if(rr<=1.01f){
   add(i,j,1);add(i+1,j,-1);continue;
  }
  int n=int(rr+.36f);
  F w=1/(pi*rr*rr);
  // Continuous transition out of focus.
  if(rr<1.75f){
   F f=ss(1.01f,1.75f,rr);
   add(i,j,1-f);add(i+1,j,f-1);w*=f;
  }
  for(int k=max(-n,-j);k<=min(n,H-1-j);k++){
   F dx=sqrtf(max(0.f,sq(rr)-F(k*k)));
   F x=i-dx+.5f,y=i+dx+.5f;
   int a=floorf(x),b=floorf(y);
   F left=x-a,right=y-b;
   add(clamp(a,0,W),j+k,(1-left)*w);
   add(clamp(a+1,0,W),j+k,left*w);
   add(min(b,W),j+k,-(1-right)*w);
   add(min(b+1,W),j+k,-right*w);
  }
 }
 for(int j=0;j<H;j++){
  M f={{},0},b={{},0};
  for(int i=0;i<W;i++){
   f=f+front(i,j);b=b+back(i,j);
   F r=coc(i,j);
   C c=exposed(i,j),base=b.T>.004f?b.color/b.T:c;
   base=mix(c,base,ss(.87f,1.42f,abs(r)));
   F alpha=r>1.026f?max(sat(f.T),ss(1.02f,1.73f,r)*.51f):sat(f.T);
   formed(i,j)=f.T>.002f?mix(base,f.color/f.T,alpha):base;
  }
 }
}
Img<C> levels[8];
void glass(){
 // A measured-looking, compact core and a much wider, faint diffusion tail.
 // Optical effects operate on linear values before the negative is compressed.
 for(int k=0;k<8;k++){
  auto &src=k?levels[k-1]:formed;
  auto &dest=levels[k];
  int w=max(2,(src.w+1)/2),h=max(2,(src.h+1)/2);
  dest.resize(w,h);
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){
   int x=min(i*2,src.w-2),y=min(j*2,src.h-2);
   auto tap=[&](int x,int y){
    C c=src(x,y);
    if(!k){
     F m=luma(c);
     c*=.37f+.56f*ss(.079f,1.47f,m);
    }
    return c;
   };
   C c=tap(x,y)+tap(x+1,y+1)+tap(x+1,y)+tap(x,y+1);
   dest(i,j)=c*.25f;
  }
 }
 // Diffusion mostly occurs in the green/blue emulsion, with some red halation.
 constexpr F weights[8]={.031f,.029f,.028f,.031f,.038f,.028f,.023f,.014f};
 for(int k=7;k>=0;k--){
  auto &s=levels[k];
  C w=weights[k]*(k==1||k==2?C(1.52f,.99f,.77f):C(1.f,.99f,.97f));
  for(int j=0;j<s.h;j++)for(int i=0;i<s.w;i++){
   auto c=s(i,j)*w;
   if(k<7)c+=levels[k+1].sample((i+.5f)*.5f-.5f,(j+.5f)*.5f-.5f);
   s(i,j)=c;
  }
 }
 gate.resize(W,H);
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  C d=levels[0].sample((i+.5f)*.5f-.5f,(j+.5f)*.5f-.5f);
  C c=formed(i,j);
  F daylight=ss(10.f,17.f,t)*ss(40.f,32.f,t);
  C halo=levels[4].sample(i*.03125f,j*.03125f);
  // Local adaptation against diffuse light, with a bounded toe near lamps.
  F ref=luma(halo)*12.36f;
  F gain=clamp((luma(c)-ref)/(.087f+ref),-.96f,.63f);
  c*=1.f+(.081f+.036f*daylight)*gain;
  gate(i,j)=c*(.902f-.051f*daylight)+d*(1.f-.127f*daylight);
 }
}
inline C negative(C c){
 F m=luma(c);
 // Mild cross talk and progressively lower chroma in highlights.
 c=mix(c,C(m),.083f+.186f*ss(.26f,1.24f,m));
 c*=C(.991f,.982f,.959f);
 V a=c*(c*2.51f+C(.034f)),b=c*(c*2.43f+C(.61f))+C(.14f);
 C r=a/b;
 r=mix(C(luma(r)),r,1.024f);
 return clip(r);
}
inline C codes(C c){
 return {powf(c.x,.453f)*250+3.8f,powf(c.y,.453f)*249+4.9f,powf(c.z,.453f)*247+6.4f};
}
void develop(){
 display.resize(W*H*3);
 F inv=1.f/W;
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  F x=i+.5f-W*.5f,y=j+.5f-H*.5f;
  F r=(x*x+y*y)*inv*inv;
  F aperture=1.f+max(.0f,1.1f-eye.fl*inv)*.284f;
  F vig=1.f-aperture*(.714f*r+.738f*sq(r));
  F warp=.9943f+.0207f*r;
  F u=x*warp+.5f*W-.5f,v=y*warp+.5f*H-.5f;
  C c=gate.sample(u,v);
  F dispersion=inv*(.32f+3.f*r);
  c.x=gate.sample(u+x*dispersion,v+y*dispersion).x;
  c.z=gate.sample(u-x*dispersion*.75f,v-y*dispersion*.75f).z;
  c=codes(negative(c*(eye.exposure*vig)));
  Rng rng{hash32(U(frame)*1717364111u+U(j*W+i)+1345329u)};
  F grain=(rng.sym()+rng.sym()+rng.sym())*(.42f+.76f*ss(3,77,c.y)*ss(249,161,c.y));
  for(int k=0;k<3;k++)
   display[(j*W+i)*3+k]=clamp(c[k]+grain+.35f*rng.sym()+.5f,0.f,255.f);
 }
}
}
}

