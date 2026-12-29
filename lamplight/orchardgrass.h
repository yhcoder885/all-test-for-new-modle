#pragma once
#include "flowers.h"
namespace fieldwork {
namespace grasses3d {
struct Blade{
 V root;
 C pigment;
 F length,radius,theta,hold,side,dry,direct;
 U id;
 int tier,head;
};
vector<Blade> leaves;
void rootall(){
 constexpr F step=.071f;
 for(int j=-14;j<427;j++){
  F z0=j*step;
  int limit=int((2.21f+1.29f*max(z0,0.f))/step);
  for(int i=-limit;i<=limit;i++){
   U id=key(i+531,j+66);
   Rng r{id};
   F x=(i+r())*step,z=z0+r()*step;
   if(r()>ss(30.3f,16.4f,z))continue;
   F y=earth(x,z);
   F patch=detail(.841f*x,.713f*z,3);
   F flowering=detail(.473f*x-3.21f,.267f*z+.059f*x,3);
   F a=r();
   int head=a>.954f?2:a>.929f-.043f*(flowering-.43f)?1:0;
   F growth=.509f+.316f*r()+.229f*patch;
   if(head)growth+=.113f+.134f*(flowering-.51f);
   growth*=1-.334f*opening(x,z);
   F phase=tau*r();
   F direct=lightwell({x,y+growth,z});
   F age=.56f*flowering+.44f*r();
   F dry=head?.56f+.43f*r():ss(.477f,.849f,age);
   C green=mix(C(33,66,46),C(107,122,52),.34f+.467f*patch+.187f*r.s());
   C pigment=mix(green,C(191,145,65),dry)*(.709f+.504f*r());
   F width=head?.00094f+.00063f*r():.0033f+.0056f*r();
   F s=r.s(),hold=head?.143f*s:.35f*s+.281f*s*s*s;
   F side=head?.157f*r.s():.538f*r.s();
   int tier=detailClass(x,z);
   leaves.push_back({{x,y,z},pigment,growth,width,phase,hold,side,dry,direct,id,tier,head});
  }
 }
}
inline void oat(const Blade &a,V p,V axis,F light){
 Rng r{a.id^53491};
 F length=.096f+.118f*r();
 C husk=mix(C(112,92,41),C(231,177,83),a.dry)*light;
 C glint=mix(C(173,123,52),C(365,278,158),a.direct)*(.604f+.478f*r());
 V side=axis.cross(Z).norm(),perp=axis.cross(side);
 F rattle=.093f*sinf(a.theta+T*7.47f);
 auto at=[&](F u){return p+axis*(length*u)+X*(length*u*u*(rattle+.16f));};
 int count=a.tier<3?17:9;
 V low=p;
 for(int k=0;k<count;k++){
  F t=(k+1)/F(count);
  V origin=at(t);
  F az=2.39996f*k+a.theta+.22f*r.s();
  V dir=radial(side,perp,az);
  F spread=(a.head==2?.25f:.075f)*(.77f+.329f*r());
  V branch=(dir*spread+axis*(.343f+.29f*r()))*(1-.75f*t);
  branch+=X*(.116f+.079f*t);
  V tip=origin+branch*length;
  V mid=mix(origin,tip,.64f)+up*(length*.028f);
  C c=mix(husk,glint,(.19f+.54f*t)*(.724f+.397f*r()));
  F w=.0015f+.00134f*r();
  if(a.tier<=2){
   twig(low,origin,.00082f*(1-.5f*t),.00071f*(1-.5f*t),husk*.82f,c);
   twig(origin,mid,.00037f,w*.53f,husk*.913f,c,.91f);
   twig(mid,tip,w,.00055f,c*.83f,c);
   V tip2=tip+(axis+dir*.14f)*(.021f+.016f*r());
   twig(tip,tip2,.00029f,.000065f,c,glint,.83f);
   if(a.head==2){
    V spine=mid+(dir+axis*.54f)*(.008f+.019f*r());
    twig(mid,spine,.00052f,.00124f,c*.66f,c);
    twig(spine,spine+axis*.016f,.00026f,.000088f,c,glint);
   }
  }else{
   twig(origin,tip,.0013f,.00036f,husk,c);
  }
  low=origin;
 }
}
inline void blade(const Blade &a){
 V p=a.root;
 F x=p.x,z=p.z;
 F force=breeze(x,z,T);
 F ph=a.theta;
 F flutter=sinf(4.67f*T+ph+1.21f*force);
 F lean=a.hold+force*(a.head?1.73f:2.17f)+(.051f+.027f*a.dry)*flutter;
 F tilt=a.side+.137f*force+.043f*cosf(ph+3.11f*T);
 V bend={lean,0,tilt};
 F bendAngle=bend.len()+.0001f;
 V horizontal=bend/bendAngle;
 F radius=a.length/bendAngle;
 // A circular arc lies within its chord plus the sagitta. Cull only if
 // this entire envelope, including every projecting awn, misses the lens.
 V tip=p+(horizontal*(1-cosf(bendAngle))+up*sinf(bendAngle))*radius;
 V lo=cam.local(p),hi=cam.local(tip);
 F margin=1.33f*(radius*(1-cosf(.5f*bendAngle))+(a.head?.388f:.017f));
 auto outside=[&](F x,F y,F u,F v){return min(x-u,y-v)>margin||max(x+u,y+v)<-margin;};
 if(max(lo.z,hi.z)<-margin||outside(lo.x,hi.x,.775f*lo.z,.775f*hi.z)||
    outside(lo.y,hi.y,.326f*lo.z,.326f*hi.z))return;
 F crest=ss(.092f,.368f,force+.092f*a.dry);
 F sun=a.direct*(.592f+.561f*crest+.093f*flutter);
 C pigment=a.pigment*(.39f+.617f*sun);
 C wet=mix(C(125,146,82),C(261,204,98),a.dry)*(.493f+.638f*sun);
 F heading=ph+.62f*flutter;
 int count=a.tier==1?9:a.tier==2?6:4;
 V prev=p,l=p,m=p,h=p;
 C c=pigment*.227f;
 F width=a.radius;
 F endAngle=0;
 bool near=!a.head&&a.tier==1;
 for(int k=1;k<=count;k++){
  F u=k/F(count);
  F angle=bendAngle*u;
  F sn=sin(angle),co=cos(angle);
  V center=p+(horizontal*(1-co)+up*sn)*radius;
  F twist=heading+u*(1.24f+1.39f*a.dry);
  F projected=abs(cos(twist));
  F taper=a.head?1-.38f*u:1-.994f*sq(u);
  F w=taper*a.radius;
  F openness=ss(.36f,.974f,u);
  F ribbon=.526f+.354f*projected+.17f*sin(4.17f*u+ph);
  F glint=bell((projected-.897f)*13.7f);
  C col=pigment*(.227f+u*(.23f+ribbon*.533f)*u);
  col+=wet*((.37f*ribbon+.351f*glint)*openness*sun);
  if(near){
   V axis=horizontal*sn+up*co;
   V side=radial(X,Z,twist);
   side=(side-axis*side.dot(axis)).norm();
   V rib=side.cross(axis);
   V a=center-side*w,b=center+side*w,t=center+rib*(.191f*w);
   if(k==1){l=l-side*width;h+=side*width;}
   F turn=.817f+.224f*side.z;
   face(l,m,t,a,c*turn,c*1.09f,col*1.09f,col*turn);
   face(m,h,b,t,c*1.09f,c*(1.67f-turn),col*(1.67f-turn),col*1.09f);
   twig(m-Z*.00014f,t-Z*.00014f,.00028f,.00018f,c*1.43f,col*1.51f,.75f);
   if(u>.53f){
    twig(h-Z*.00012f,b-Z*.00012f,.00017f,.000094f,c*1.36f,col*1.48f,.64f);
    twig(l-Z*.00012f,a-Z*.00012f,.00017f,.000094f,c*1.36f,col*1.48f,.64f);
   }
   l=a;h=b;m=t;
  }else{
   w*=a.head?1:.36f+.64f*projected;
   filament(prev,center,width,w,c,col);
  }
  width=w;prev=center;c=col;
  endAngle=angle;
 }
 if(a.head)oat(a,prev,horizontal*sinf(endAngle)+up*cosf(endAngle),.64f+.49f*sun);
}
}
void grasses(){
 using namespace grasses3d;
 static bool created=false;if(!created){rootall();created=true;}
 for(auto &a:leaves){
  V p=cam.local(a.root+up*(a.length*.58f));
  if(p.z<-.83f||abs(p.x)>.776f*p.z+1.06f||abs(p.y)>.326f*p.z+1.04f)continue;
  blade(a);
 }
}
} // fieldwork
