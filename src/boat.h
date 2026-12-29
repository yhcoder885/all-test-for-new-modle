#pragma once
#include "walk.h"
#include "geo.h"
#include "swell.h"
namespace film{
const Knot voyage[]={
 {-1,{.224f,0,.11f}},{0,{.215f,0,.361f}},{2.55f,{.167f,0,1.073f}},{4.65f,{-.23f,0,2.18f}},
 {6.41f,{-.512f,0,3.326f}},{8.23f,{-.884f,0,5.412f}},{11.f,{-.63f,0,9.056f}},
 {13.83f,{-.146f,0,13.59f}},{16.9f,{.647f,0,16.982f}},
 {20,{1.192f,0,20.276f}},{24.6f,{.683f,0,27.59f}},{27.32f,{.255f,0,29.59f}},
 {30.25f,{.016f,0,31.384f}},{34.f,{-1.511f,0,32.87f}},{43,{-.69f,0,47.f}},
 {45,{.614f,0,85.71f}},{49,{.218f,0,86.911f}},{51.56f,{.175f,0,87.76f}},
 {53.11f,{.127f,0,88.31f}},{53.76f,{.159f,.241f,88.742f}},
 {54.85f,{.239f,1.62f,89.842f}},{55.476f,{-.175f,2.8151f,90.5273f}},{55.841f,{-.318f,3.558f,90.941f}},
 {56.928f,{-.471f,5.589f,92.216f}},{57.77f,{-.211f,6.359f,92.978f}},
 {58.041f,{-.119f,highTide,93.18f}},{59.56f,{.284f,highTide,94.237f}},{61,{.287f,highTide,95.463f}}};
V vessel(F s){
 V p=spline(s,voyage);
 p.x+=.033f*sinf(s*1.15f)+.015f*sinf(s*2.72f);
 return p;
}
struct Pose{
 V p,a,b,c;
 V local(V q)const{V v=q-p;return {dot(v,a),dot(v,b),dot(v,c)};}
 V world(V q)const{return p+a*q.x+b*q.y+c*q.z;}
}ship,lastShip;
F transferAngle(F s){
 // A wet sheet has angular inertia. A first tug on the lower fold, delayed
 // roll into the air current and one soft overrun before the new waterline.
 static const Knot turning[]={
  {53.05f,{0,0,0}},{53.66f,{2.1f,0,0}},{54.39f,{11.7f,0,0}},
  {55.27f,{43.18f,0,0}},{55.982f,{94.2f,0,0}},{56.781f,{153.85f,0,0}},
  {57.543f,{182.33f,0,0}},{58.154f,{178.74f,0,0}},{58.57f,{180.43f,0,0}},
  {59.276f,{180.f,0,0}}};
 return rad*spline(s,turning).x;
}
Pose vesselAttitude(F s){
 V p=vessel(s);
 V wave=stage==2?mix(swell::sea(p,false),swell::sea(p,true),ss(54.41f,56.23f,s)):swell::lower(p,true);
 F lift=ss(53.11f,53.7f,s)*ss(58.077f,57.57f,s);
 F roll=transferAngle(s);
 if(stage==2){
  // The hull gradually loses heave and pitch as the wetted area shrinks.
  // No displacement discontinuity when the other ocean becomes the source.
  p.y+=(s>55.55f?-1.f:1.f)*(.0031f+wave.y)*(1-lift);
  wave*=1-lift;
 }else p.y+=.0031f+wave.y;
 F turnAngle=.433f+.476f*sinf(.842f*s+.317f)+.061f*sinf(2.412f*s);
 if(stage==2)turnAngle=.042f+.221f*sinf(s*1.47f)+.61f*lift*sinf(1.238f*(s-53));
 V up=norm(V{-wave.x*.68f+.048f*sinf(s*2.31f)+.042f*lift,1,-wave.z*.58f+.039f*cosf(2.736f*s)+.13f*lift});
 V q=norm(cross(circle(turnAngle),up)),a=cross(up,q);
 if(stage==2){up=turn(up,Z,roll);a=turn(a,Z,roll);q=turn(q,Z,roll);}
 return {p,a,up,q};
}
void paperShip(F s){
 ship=vesselAttitude(s);
 V a=ship.a,up=ship.b,q=ship.c;
 F lift=ss(53.11f,53.7f,s)*ss(58.077f,57.57f,s);
 Mat side(Kind::paper,C(.867f,.214f,.049f),.656f);
 Mat inner(Kind::paper,C(.96f,.665f,.291f),.743f);
 // Folded paper is a thin sheet. Subdivisions across a crease share the
 // same edge curve, but retain the distinct tangent plane on either side.
 int steps=(s<6.9f||s>24.f)?13:5;
 auto bent=[](V v){
  F wet=ss(.113f,-.01f,v.y);
  v.y+=.0051f*sinf(19*v.x+.71f)+.00126f*cosf(v.x*69.4f+46.1f*v.z)*(.35f+wet);
  v.z+=.00163f*sinf(57.1f*v.x+52.1f*v.y)*(.23f+wet)+.0023f*sinf(v.x*23-v.y*25);
  v.x+=.0042f*sinf(v.y*22.2f+v.z*17.3f);
  return v;
 };
 auto face=[&](V a,V b,V c,Mat m,F sag){
  V n=norm(cross(b-a,c-a));
  auto pos=[&](int j,int k){
   F u=j/F(steps),v=k/F(steps),w=1-u-v;
   V p=bent(a*w+b*u+c*v);
   p+=n*(27.f*sag*max(0.f,w)*u*v);
   return ship.world(p);
  };
  for(int j=0;j<steps;j++)for(int k=0;j+k<steps;k++){
   V a0=pos(j,k),b0=pos(j+1,k),c0=pos(j,k+1);
   triangle(a0,b0,c0,m);
   if(j+k+1<steps)triangle(b0,pos(j+1,k+1),c0,m);
  }
 };
 auto rim=[&](V a,V b,F radius,Mat m){
  tube([&](F f){return ship.world(bent(mix(a,b,f)));},radius,m,steps,5);
 };
 V bow={.186f,.094f,-.001f},stern={-.188f,.084f,.001f},tip={.008f,.148f,-.002f};
 V capL={-.096f,.021f,0.f},capR={.109f,.023f,0};
 for(int i:{-1,1}){
  V footL={-.116f,-.013f,.034f*i},footR={.117f,-.013f,.034f*i};
  V mid={-.004f,.057f,.069f*i};
  face(footL,mid,stern,side.tint(.935f),.00112f*i);
  face(mid,footR,bow,side.tint(1.065f),.00117f*i);
  face(footR,mid,footL,side,.00193f*i);
  V va=capL+Z*(.018f*i),vb=capR+Z*(.014f*i);
  face(va,tip,vb,i==1?inner:inner.tint(.946f),.00293f*i);
  face(va,footL,vb,side,.00087f);face(footL,footR,vb,side,-.00084f);
  face(footL,va,stern,inner,.00012f);face(footR,bow,vb,inner,.00057f);
  rim(stern,mid,.00056f,inner);
  rim(bow,mid,.00047f,inner);
  rim(footR,bow,.00048f,side.tint(.84f));
  rim(va,tip,.00033f,inner);rim(tip,vb,.00031f,inner);
  V orig=mid;
  Rng rng{U(71563+i)};
  for(int k=0;k<19;k++){
   V pos=mix(orig,k%2?bow:stern,rng());
   F w=.00027f+.00133f*sq(rng());
   V pt=ship.world(bent(pos))+up*(.37f*w);
   oval(pt,a*w,up*w*.74f,q*w,{Kind::drop},6,4);
  }
 }
 for(int i:{-1,1}){
  V f=i>0?bow:stern;
  V g=i>0?capR:capL;
  F gap=i>0?.014f:.018f;
  V l=g-Z*gap,r=g+Z*gap;
  face(f,l,r,inner.tint(.64f),.0005f);
  face(l,r,tip,inner.tint(.91f),.00061f);
 }
 for(int i=0;i<7&&lift<1;i++){
  F age=i*.17f+.046f;V w=vessel(s-age);
  swell::circles(w.x,w.z,t-age,.14f*(1-lift));
 }
}
inline F hull(V p){
 if(length2(p-ship.p)>.44f||ship.p.y>.055f)return 1.f;
 V q=ship.local(p);
 F z=abs(q.z)-.039f+.031f*sq(q.x/.132f);
 return max(z,abs(q.x)-.125f);
}
inline V adhesion(V p,V wave){
 F d=hull(p);
 if(d>.042f)return wave;
 F a=expf(-abs(d)*137.f);
 V n=ship.c*copysignf(1.f,dot(p-ship.p,ship.c));
 F end=dot(p-ship.p,ship.a);
 if(abs(end)>.113f)n=norm(n+ship.a*(end*10.f));
 wave.y+=.00263f*a;
 wave.x-=n.x*.37f*a;
 wave.z-=n.z*.37f*a;
 return wave;
}
void drip(F x,F z,F impact,F force,U seed){
 F u=t-impact;
 V p={x,0,z};V h=swell::lower(p,true);p.y=h.y;
 swell::circles(x,z,impact,force);
 if(u<-.81f||u>.43f)return;
 Mat water(Kind::drop);
 if(u<0){
  F v=-u*5.76f-4.9f*u*u;
  F r=.0043f*sqrtf(force);
  oval(p+Y*v+X*(u*.037f),X*r,Y*r*1.73f,Z*r,water,10,7);
  return;
 }
 Rng rng{seed};
 F rad=.0042f+.0153f*ss(0,.043f,u);
 F crown=.011f*force*bell((u-.026f)/.018f);
 F jet=.037f*force*bell((u-.075f)/.035f);
 for(int i=0;i<14;i++){
  F a=(i+rng())*tau/14;
  V d=circle(a);
  F vy=.56f*rng()+.272f;
  F y=u*(vy-4.9f*u);
  F radius=mix(.00084f,.00243f,rng())*force;
  F velocity=.121f+.262f*rng();
  F petal=.51f+.73f*rng();
  if(y>0){
   V m=Y*y+d*(rad+u*velocity);
   oval(p+m,X*radius,Y*radius*1.4f,Z*radius,water,6,4);
  }
  if(crown>.00024f)pipe2(p+d*rad,p+d*(rad+.003f)+Y*(crown*petal),.0037f,.0013f,water,6);
 }
 if(jet>.0002f||u<.21f){
  V tilt=Y+X*.047f+Z*.018f;
  F fold=ss(.102f,.055f,u);
  V prev=p-Y*.001f;
  F r=.0134f;
  for(int k=1;k<=10;k++){
   F t=k*.1f;
   F radius=(.00119f+.0146f*powf(1-t,3.61f)+.0016f*t*t*t)*(.327f+.673f*fold);
   V pos=p+tilt*(jet*t);
   pipe2(prev,pos,r,radius,water,12,false);prev=pos;r=radius;
  }
  F ride=max(jet,.041f*force-4.87f*sq(u-.097f));
  F size=.00304f+.0011f*fold;
  oval(p+tilt*ride,X*size,Y*size*(.92f+.49f*fold),Z*size,water,12,7);
 }
}
const Knot ascending[]={
 {28.7f,{.516f,-.073f,31.592f}},{29.35f,{.415f,-.042f,31.662f}},
 {29.78f,{.347f,.086f,31.829f}},{30.4f,{.184f,.33f,32.362f}},{31.48f,{-.025f,.812f,33.185f}},
 {32.57f,{-.38f,1.492f,34.652f}},{33.54f,{-.876f,3.035f,36.205f}},
 {34.34f,{-1.455f,5.145f,37.481f}},{35.36f,{-2.347f,8.246f,38.366f}},
 {36.19f,{-2.553f,11.707f,39.113f}},{36.81f,{-2.583f,14.497f,39.224f}}};
void weightless(){
 if(t<29.19f||t>39.61f)return;
 Mat m(Kind::drop,C(.059f,.34f,.411f));
 Rng r{239253};
 for(int i=0;i<208;i++){
  F delay=i==0?0:i<11?(.031f*i+.072f*r()):r()*3.021f;
  F s=t-delay;
  F radius=i==0?.0463f:i<11?r()*.015f+.006f:.003f+.013f*sq(r());
  F d=i==0?0:i<11?.167f*r():.17f+3.12f*sq(r());
  F ang=tau*r();
  F phase=tau*r()+5.36f*s;
  V a=circle(ang);
  V o=a*d+V(.041f*sinf(phase*.64f),.094f*r.sym(),.048f*cosf(phase*.593f))*ss(.08f,.31f,d);
  V p=spline(s,ascending)+o;
  if(s<29.19f||p.y+radius<0||p.y-radius>11.54f)continue;
  F deform=(1.f+.161f*sinf(phase)+.57f*bell((s-29.74f)/.147f));
  F widen=1/sqrtf(deform);
  V u=turn(X,Z,.316f*sinf(phase*.68f));
  oval(p,u*(widen*radius),cross(Z,u)*(radius*deform),Z*(widen*radius),m,i?8:28,i?6:20);
  if(i==0){
   F neck=ss(29.35f,29.612f,s)*ss(29.99f,29.638f,s);
   if(neck>.001f){
    V base=V{p.x,-.013f,p.z};
    pipe2(base,p,.056f*neck,.031f*neck,m,22,false);
   }
   swell::circles(.352f,31.781f,29.413f,2.113f);
   swell::circles(.337f,31.803f,29.865f,.911f);
  }
 }
}
void animate(){
 rt::detach();swell::rings.clear();
 if(t<36.62f||t>=45)paperShip(t);
 weightless();
 drip(-.149f,.146f,.478f,1.39f,39842);
 drip(-.106f,.813f,1.633f,1.42f,4825);
 drip(-.116f,.835f,1.762f,.326f,8916);
 drip(.463f,2.446f,4.11f,.891f,7556);
 drip(.693f,3.29f,4.943f,.871f,7567);
 drip(.183f,7.729f,8.493f,.886f,7556);
 drip(-.314f,12.631f,10.948f,1.52f,7843);
 drip(-.583f,30.82f,28.42f,.79f,7536);
}
}

