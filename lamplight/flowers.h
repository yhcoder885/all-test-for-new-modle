#pragma once
#include "prairie.h"

namespace fieldwork {
enum Species{daisy,papaver,blue,yellow,lacy};
struct Plant{
 V root;
 F growth,phase,lean,lateral,radius,light,variety;
 U id;
 int tier;
 Species species;
};
vector<Plant> plants;
inline F opening(F x,F z){
 F route=.17f+.471f*ss(1,4,z)-.187f*ss(4,7,z);
 F narrow=ss(.82f,.29f,abs(x-route));
 return ss(3.82f,1.13f,abs(z-3.49f))*narrow;
}
inline F inflorescence(F x,F z){
 return detail(x*.632f-.201f*z+2.1f,z*.441f+.17f*x);
}
void wildseed(){
 // A single population for the full shot. Seed patches and gaps are
 // attached to terrain, regardless of which direction the lens points.
 for(int j=-3;j<154;j++)for(int i=-6-int(1.43f*(j+3));i<=6+int(1.43f*(j+3));i++){
  U id=key(i+6343,j);
  Rng r{id};
  F x=.2f*(i+r()),z=.2f*(j+r());
  F clear=opening(x,z);
  F patch=inflorescence(x,z);
  F fill=(.294f+.521f*patch)*ss(30.6f,19.f,z);
  F corridor=ss(.42f,.17f,abs(x-.68f))*ss(2.77f,.72f,abs(z-4.2f));
  if(r()>fill*(1-.317f*corridor))continue;
  F y=earth(x,z);
  F phase=tau*r();
  F family=detail(.36f*x+.14f*z,.593f*z+48.41f);
  F link=.46f*r()+.42f*family+.12f*patch;
  Species species=link<.319f?blue:link<.455f?yellow:link>.714f?papaver:
            link>.619f?lacy:daisy;
  F growth=.643f+.294f*r()+.234f*(patch-.37f);
  F radius=.02f+.022f*r();
  if(species==blue){radius=.18f+.175f*r();growth-=.076f;}
  if(species==yellow){radius=.017f+.015f*r();growth-=.057f;}
  if(species==papaver){radius=.039f+.029f*r();growth+=.058f;}
  if(species==lacy){radius=.047f+.067f*r();growth+=.024f;}
  F light=lightwell({x,y+growth,z});
  F variety=r();
  F lean=.144f*r.s(),lat=.141f*r.s();
  growth*=1-.397f*clear-.103f*corridor;
  if(species==blue)growth-=.22f*clear*radius;
  int tier=detailClass(x,z);
  plants.push_back({{x,y,z},growth,phase,lean,lat,radius,light,variety,id,tier,species});
 }
}
void featured(){
 auto a=study();
 V head=a.p-a.n*(a.radius*.225f);
 Branch stalk={a.root,head,2};
 stem(stalk,.0039f,C(102,104,52),1,1,3780231);
 // Curved stem of a second, still closed bud with two hairy sepals.
 V origin=stalk.at(.602f);
 V base=stalk.at(.873f)+V{-.147f,-.026f,.082f};
 V hook=base+V{-.062f,.042f,.022f};
 V point=hook+V{-.032f,-.071f,.024f};
 C hue={94,98,48};
 filament(origin,base,.00231f,.00194f,hue*.67f,hue);
 V p=base;
 for(int j=1;j<=12;j++){
  F u=j/12.f;
  V q=mix(mix(base,hook,u),mix(hook,point,u),u);
  filament(p,q,.002f,.0016f,hue*.74f,hue);
  p=q;
 }
 V d=(point-hook).norm(),e=d.cross(Z).norm(),v=e.cross(d);
 Node ring[2][19];
 for(int j=0;j<=9;j++)for(int i=0;i<=18;i++){
  F t=j/9.f,az=i*tau/18;
  V side=radial(e,v,az);
  V q=point+d*(.046f*t)+side*(.014f*sqrtf(max(0.f,4*t*(1-t))));
  C c=hue*(.741f+.181f*side.y+.23f*side.z+.113f*sinf(az*7));
  if(abs(cosf(az))<.211f)c=c*.67f;
  Node *a=ring[j&1]+i,*q0=ring[(j+1)&1]+i;
  *a=nd(q,c);
  if(i&&j)quad(a[-1],a[0],q0[0],q0[-1]);
  twig(q,q+(side+d*.63f)*.00188f,.000212f,.000071f,c,c*1.94f,.74f);
 }
 poppy({a.p,a.n,a.radius,3780231,C(247,45,30),0,1.09f},a.angle,true);
}
void meadow(){
 static bool created=false;if(!created){wildseed();created=true;}
 for(const Plant &a:plants){
  V root=a.root;
  V view=cam.local(root+up*.695f);
  if(view.z<-.95f||abs(view.x)>.782f*view.z+1.27f||abs(view.y)>.34f*view.z+1.29f)continue;
  F x=root.x,z=root.z;
  Rng r{hash32(a.id^47803)};
  F b=breeze(x,z,T);
  F lag=.8f+.312f*r();
  F flex=b*lag+.027f*sinf(T*(3.3f+1.37f*r())+a.phase);
  F force=(a.lean+flex)*a.growth;
  F depth=a.lateral+.034f*sinf(T*2.77f+a.phase)+.049f*b;
  F y=a.growth*sqrtf(max(.46f,1.f-1.173f*sq(force/a.growth)-sq(depth/a.growth)));
  V tip=root+V{force,y,depth};
  V n=V{.816f*r.s()+1.28f*flex,.339f+.63f*r(),-.19f+.752f*r.s()+.089f*cosf(T*3.27f+a.phase)}.norm();
  F light=(.529f+.562f*a.light)*(.706f+.393f*a.variety);
  F top=ss(.642f,1.02f,y+b*.11f);
  light*=.69f+.31f*top;
  F height=light*(.71f+.54f*top);
  C stemCol=mix(C(37,62,43),C(119,113,45),a.variety)*(.673f+.447f*light);
  auto kind=a.species;
  V node=kind==papaver?tip-n*(.217f*a.radius):tip;
  Branch stemLine{root,node,a.phase};
  F thick=kind==blue?.00357f:kind==papaver?.00284f:.00157f;
  stem(stemLine,thick,stemCol,a.tier,kind==papaver?1:kind==blue?2:0,a.id);
  if(kind==blue){
   V axis=V{force*1.09f+flex*.72f,1,depth*.76f}.norm();
   C hue=mix(C(54,45,103),C(147,101,157),r());
   lupine(tip,axis,a.radius,hue*(.87f+.37f*light),a.id,a.tier,.718f+.321f*light);
  }else if(kind==papaver){
   C col=mix(C(193,16,24),C(251,56,24),r());
   poppy({tip,n,a.radius,a.id,col,a.tier,light},a.phase+.61f*flex);
  }else if(kind==lacy){
   yarrow(tip,a.radius,a.phase,a.id,a.tier,.624f+.473f*height);
  }else{
   bool butter=kind==yellow;
   C hue=butter?C(269,163,21):C(272,245,188);
   C c=hue*(.363f+.677f*height);
   chamomile({tip,n,a.radius,a.id,c,a.tier,light},butter);
   int forks=butter?(r()>.42f?2:1):(r()>.58f?1:0);
   for(int j=0;j<forks;j++){
    V fork=tip+V{.136f*r.s(),-.108f*r(),.114f*r.s()};
    V start=stemLine.at(.72f);
    V elbow=mix(start,fork,.62f)+up*.018f;
    twig(start,elbow,.00127f,.0009f,stemCol*.71f,stemCol);
    twig(elbow,fork,.00091f,.00074f,stemCol*.82f,stemCol*1.15f);
    chamomile({fork,(n+X*r.s()*.53f).norm(),a.radius*.73f,a.id+6+U(j),c,a.tier,light},butter);
   }
  }
 }
 featured();
}
} // fieldwork
