#pragma once
#include "prairie.h"

namespace fieldwork {
namespace samara {
// The seed, its beak and its pappus share one moving frame. The local
// tangent stays continuous as the seed tilts through vertical.
inline void parachute(V joint,V n,F radius,F length,F angle,U id,F brightness,bool rosette=false){
 V a=cam.screen(joint);
 F scale=cam.focal*radius/max(.087f,a.z);
 if(!inside(a,scale*(2.4f+length/radius)+3)||a.z<.078f)return;
 F opacity=ss(.083f,.157f,a.z);
 C silk=C(341,302,226)*brightness;
 C silver=C(447,405,327)*brightness;
 F coarse=ss(.86f,2.26f,scale);
 if(coarse<1)dot(a,scale,silk,opacity*(1-coarse)*.76f,1);
 if(coarse<=0)return;
 opacity*=coarse;
 V u={1-n.x*n.x/(1+n.y),-n.x,-n.x*n.z/(1+n.y)};
 V v=n.cross(u);
 V stalk=joint-n*length;
 V pivot=stalk+n*(.24f*length);
 F wav=sin(5.67f*T+angle);
 V waist=mix(pivot,joint,.61f)+u*(.079f*radius*wav);
 auto thread=[&](V from,V to,F ra,F rb,C ca,C cb,F strength){
  V p=cam.screen(from),q=cam.screen(to);
  stroke(p,q,ra,rb,ca,cb,strength*opacity);
 };
 F w=max(.197f,scale*.0149f);
 thread(stalk,pivot,w*.83f,w*1.89f,C(103,66,27),C(175,124,54),.93f);
 thread(pivot,waist,w*1.21f,w*.72f,C(212,164,91),silk*.82f,.94f);
 thread(waist,joint,w*.72f,w*.61f,silk*.78f,silk*.93f,.9f);
 Rng r{id};
 int count=rosette?33:62;
 F thickness=clamp(scale*.00623f,.143f,.369f);
 F fluff=ss(4.71f,17.2f,scale);
 for(int j=0;j<count;j++){
  F t=angle+(j+.43f*r())*tau/count;
  V radial=u*cosf(t)+v*sinf(t);
  F lift=.263f+.64f*r()+.163f*sinf(t*2.86f+angle)+wav*.047f;
  V tip=joint+(radial*(.696f+.39f*r())+n*lift)*radius;
  V mid=mix(joint,tip,.572f)+n*((.113f+.076f*r.s())*radius);
  F direct=.593f+.473f*r();
  C glimmer=silver*direct;
  thread(joint,mid,thickness*.83f,thickness,silk*.714f,silk*direct,.743f);
  thread(mid,tip,thickness,thickness*.71f,silk*direct,glimmer,.92f);
  if(!rosette&&fluff>.001f){
   V side=n.cross(radial)*(.054f*radius);
   V q=mix(mid,tip,.73f);
   thread(q,tip+side+n*(.124f*radius),thickness*.48f,thickness*.3f,glimmer,glimmer*.68f,fluff*.84f);
   thread(mid,q-side,thickness*.43f,thickness*.31f,silk*.84f,glimmer,fluff*.63f);
  }
 }
}
constexpr V plant={1.385f,.0f,6.67f};
V receptacle(F t){
 F force=breeze(plant.x,plant.z,t);
 return plant+V{.074f+.577f*force,earth(plant.x,plant.z)+1.252f-.372f*sq(force),.043f+.019f*force};
}
void release(){
 V center=receptacle(T);
 V root=plant+up*earth(plant.x,plant.z);
 V p=cam.screen(center);
 if(inside(p,cam.focal*.77f/max(p.z,.03f))){
  stem({root,center,.6f},.0041f,C(114,111,57),1,0,13055);
  dot(p,.0131f*cam.focal/p.z,C(122,92,39));
  for(int j=0;j<19;j++){
   V d=radial(X,Z,j*2.4f);
   V q=center+d*.013f-up*.009f;
   V h=center+d*.027f-up*.033f;
   twig(center,q,.0021f,.0032f,C(77,83,46),C(134,121,49));
   twig(q,h,.0032f,.00012f,C(115,104,48),C(198,167,81));
  }
 }
 for(int j=0;j<116;j++){
  Rng r{key(1197,j)};
  F yaw=j*2.39996f+.051f*r.s();
  F y=.997f-1.816f*(j+.32f*r())/116;
  V d=up*y+radial(X,Z,yaw)*sqrtf(1-y*y);
  F launch=(y>-.361f&&r()>.288f)?4.217f+.752f*r()+.174f*(1-d.x):50.f;
  F elapsed=max(0.f,T-launch);
  F phase=tau*r(),spin=.65f+.327f*r.s();
  F angle=phase+spin*elapsed;
  F shaft=.038f+.014f*r();
  F radius=.0146f+.0084f*r();
  V attached=center+d*(shaft+.011f);
  F dt=elapsed;
  V joint=attached;
  V axis=d;
  if(dt>0){
   V start=receptacle(launch)+d*(shaft+.011f);
   F speed=.527f+.611f*r();
   F lift=.236f+.696f*r();
   F pull=1-expf(-dt*8.2f);
   V drift=V{speed*dt+.077f*(sinf(dt*3.7f+phase)-sinf(phase)),
      lift*dt+.143f*(sinf(2.61f*dt+yaw)-sinf(yaw)),
      (.085f+.263f*r.s())*dt};
   V orient=V{.441f+.373f*sinf(T*3.9f+phase),.78f+.163f*sinf(T*5+phase),.42f*r.s()+.31f*cosf(phase+T*3.07f)}.norm();
   axis=mix(d,orient,ss(.014f,.347f,dt)).norm();
   joint=mix(attached,start,ss(.0f,.104f,dt))+drift*pull+(axis-d)*(shaft*.44f);
  }
  parachute(joint,axis,radius,shaft,angle,key(3841,j),.927f+.149f*d.y+.432f*ss(.074f,.52f,dt),true);
 }
}
struct Sail{F time,z,u,v,span,lean;};
constexpr Sail crossing[]={
 {1.09f,1.71f,-.31f,.103f,.018f,.33f},
 {5.67f,1.86f,-.23f,.088f,.024f,.27f},
 {6.71f,1.7f,-.22f,.126f,.019f,.136f},
 {7.97f,1.78f,.213f,-.089f,.024f,.137f},
 {8.33f,2.46f,-.386f,-.06f,.017f,-.331f},
 {9.86f,1.84f,.41f,-.077f,.017f,-.605f},
 {10.76f,1.53f,-.44f,-.109f,.029f,.339f},
 {11.49f,1.34f,.29f,-.164f,.027f,-.12f},
 {12.31f,1.86f,.38f,-.071f,.017f,.421f},
 {12.88f,2.213f,-.423f,.018f,.019f,-.34f},
 {13.28f,.896f,.138f,.096f,.045f,-.21f}
};
V follow(const Sail &s){
 F t=T-s.time,q=s.time*17.38f;
 Camera ref=garden(s.time);
 V start=ref.pos+(ref.fw+ref.rt*s.u+ref.top*s.v)*s.z;
 bool last=s.time>13;
 V drift=V{t*((last?.495f:.74f)+.114f*sinf(q))+.073f*sinf(3.96f*t),
     t*(.264f+.182f*ss(10.56f,13.8f,T))+.054f*(sinf(4.1f*t+q)-sinf(q)),
     (last?.45f:.253f)*t+.096f*sinf(2.41f*t)};
 return start+drift;
}
void unmoored(){
 Rng r{144883};
 for(int j=0;j<306;j++){
  F x=r()*29-18,z=r()*23+2.74f;
  F y=earth(x,z)+.883f+.361f*r()+sq(r())*2.67f;
  F phase=r()*33;
  F tilt=.197f+.459f*r(),lean=.351f*r.s();
  F size=.008f+.0103f*r();
  V pos={x+(.518f+.41f*r())*T+.407f*sinf(T*.89f+phase),
    y+.168f*sinf(T*1.94f+phase)+.592f*ss(5.47f,11.74f,T),
    z+.171f*T+.391f*cosf(phase+T)};
  V n=V{tilt+.34f*sinf(T*3.9f+phase),.85f,lean+.418f*cosf(phase+T*2.39f)}.norm();
  parachute(pos,n,size,size*1.53f,phase+T*.424f,key(2214,j),.769f+.35f*r());
 }
 for(auto &a:crossing){
  F phase=a.time*17.38f;
  V n=V{.391f+.293f*sinf(T*3.19f+phase),.932f,a.lean+.313f*cosf(phase+T*2.36f)}.norm();
  parachute(follow(a),n,a.span,a.span*1.47f,phase+.618f*T,key(5529,int(151*a.time)),a.time>13?1.294f:1.108f);
 }
}
void dust(){
 // Motes are concentrated below the inversion; most remain subpixel.
 Rng r{1451739};
 for(int j=0;j<2970;j++){
  F x=r()*29-18,z=r()*22+1;
  F h=.653f+2.21f*sq(r());
  F e=6.28f*r();
  V q={x+.71f*T+.211f*sinf(1.43f*T+e),h+.092f*sinf(T*2.1f+e),z+.18f*T};
  V p=cam.screen(q);
  if(!inside(p,3)||p.z<.2f)continue;
  F radius=clamp(.00188f*cam.focal/p.z,.27f,.97f);
  F glitter=.25f+.179f*sinf(T*3+e);
  F facing=max(0.f,(q-cam.pos).norm().dot(sun));
  F bright=glitter*sq(sq(facing))*ss(.21f,1.8f,p.z);
  dot(p,radius,C(379,302,161),bright,1);
 }
}
}
void flotilla(){
 samara::release();
 samara::unmoored();
 samara::dust();
}
} // fieldwork
