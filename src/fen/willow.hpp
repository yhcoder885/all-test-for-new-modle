#pragma once
#include "flora.hpp"
// Positions of two shutter samples on a connected, flexing skeleton. Child
// nodes grow in their parent's frame. A stem can bend but has fixed arc length.
struct PairP{
 V p,q;
 V vel()const{return (p-q)/dt;}
 PairP operator+(V b)const{return {p+b,q+b};}
 PairP operator+(PairP b)const{return {p+b.p,q+b.q};}
 PairP operator-(PairP b)const{return {p-b.p,q-b.q};}
 PairP offset(V a,V b,float l)const{return {p+unit(a)*l,q+unit(b)*l};}
};
inline V twigLight(V p){
 float lifting=sm(1.18f,6.31f,p.y);
 float west=sm(1.2f,-4.89f,p.x);
 float lit=.33f+.48f*lifting+.35f*west+.29f*nf(p.x*1.31f,p.z*1.65f);
 return V(.091f,.161f,.041f)*lit;
}
void leaf(PairP start,V gravity,float phase,float l,V tint,float width,float bias,float rag){
 float z=start.p.z-eye.o.z;
 if(z<-.6f)return;
 float phi=phase+.341f*sinf(11.61f*T+phase);
 V torq=V(sinf(phi),cosf(phi),.63f*sinf(phi*1.56f));
 V center=unit(gravity);
 V edge=norm(center,torq);
 V n=norm(edge,center);
 float bend=l*(.13f+.058f*bias),twist=.61f*sinf(phase+9.72f*T);
 float wave=phase+14.07f*T;
 V tipVel=n*(.38f*l*14.07f*cosf(wave));
 V tip=unit(center+n*.34f*sinf(wave))*(l*.97f);
 float distance=max(.12f,z);
 int nseg=distance>6?3:distance>3.75f?4:7;
 float size=width*(.111f+.019f*bias)*l;
 bool split=distance<5.f;
 A a,b,c;
 V v=start.vel();
 V view=unit(eye.o-start.p);
 for(int i=0;i<=nseg;i++){
  float t=float(i)/nseg,fall=t*(1.f-t);
  float span=sqrtf(fall)*2.f;
  float curl=bend*4.f*fall;
  V mid=start.p+tip*t+n*curl;
  V tangent=unit(tip+n*(bend*4.f*(1-2*t)));
  V right=unit(edge+n*(t*twist));
  V plane=norm(tangent,right);
  float wet=sq(sq(sq(sq(abs(dot(plane,unit(view+V(.15f,.96f,.28f))))))));
  float forward=sq(sq(sat(plane.y*.51f+.55f)));
  float lambert=.415f+.57f*abs(plane.y)+.26f*forward+.27f*t;
  V wetColor=V(.174f,.217f,.239f)*(wet*sat(.64f+bias));
  V color=tint*lambert+wetColor;
  float erosion=rag>.86f?1.f-.48f*bell(t,.36f+.4f*bias,.06f):1.f;
  V ve=v+tipVel*t;
  A left(mid-right*(size*span*erosion),color*.91f,ve);
  A centerline(mid+plane*span*(.18f*size),color*1.08f,ve);
  A rightedge(mid+right*(size*span),color*(1.f+.22f*bias),ve);
  if(i){
   if(split){
    face(a,b,centerline,left,LEAF);
    face(b,c,rightedge,centerline,LEAF);
   }else face(a,c,rightedge,left,LEAF);
  }
  a=left;b=centerline;c=rightedge;
 }
}
struct Drag{float force,heave,dz;};
Drag flex(V p,float t,float a){
 float k=t-.12f*a;
 float power=front(p.x,p.z,k);
 float f=1.16f*power+.28f*nf((p.x+7.51f*k)*.78f,p.z*.86f)+.12f*sinf(7.61f*t+p.y+p.z);
 float h=.77f*power-.96f+.24f*nf(p.x*1.22f+5*k,p.z*.89f);
 return {f,h,.19f*nf(p.x*.81f+k*3.25f,p.z*.72f)};
}
void whip(PairP root,float l,float hang,V tint,R &r){
 int count=8;
 float y=r.f(-.62f,.77f)-hang;
 float z=r.f(-.71f,.71f);
 float sway=r()*TAU;
 float phase=11.8f*T+sway;
 float phase0=phase-11.8f*dt;
 Drag d=flex(root.p,T,1.f),d0=flex(root.q,T-dt,1.f);
 float curl=r.f(.89f,1.48f);
 float h=r.f(.67f,1.44f);
 V stem(.04f,.053f,.018f);
 float golden=r.f(.74f,1.47f);
 for(int i=0;i<count;i++){
  float k=(i+.5f)/count;
  float bow=y-h*k+.13f*sinf(k*5.3f+sway);
  float wave=phase-k*3.72f,wave0=phase0-k*3.72f;
  V v(-d.force*curl-.12f*sinf(wave),bow+d.heave*k+.23f*k*sinf(wave),z+d.dz+.29f*k*cosf(wave));
  V v0(-d0.force*curl-.12f*sinf(wave0),bow+d0.heave*k+.23f*k*sinf(wave0),z+d0.dz+.29f*k*cosf(wave0));
  PairP end=root.offset(v,v0,l/count);
  V edge=norm(v,eye.f)*(.0046f*(1.f-.79f*k));
  if(root.p.z-eye.o.z<7)
   face({root.p-edge,stem,root.vel()},{root.p+edge,stem,root.vel()},{end.p+edge,stem,end.vel()},{end.p-edge,stem,end.vel()},TRUNK);
  V axis=unit(v);
  for(int j=0;j<2;j++){
   int sign=j?1:-1;
   float theta=sway+i*2.42f;
   V out=V(.04f,sinf(theta)*sign,cosf(theta)*sign);
   V dir=axis*.79f+out*r.f(.26f,.72f)+V(-.31f,.11f*sinf(wave),0);
   float len=r.f(.149f,.293f);
   V leafTint=tint*(r.f(.69f,1.31f)*(.83f+.29f*k))*V(golden,1.f,golden*.93f);
   float width=r.f(.81f,1.18f);
   float bias=r.s(),erode=r();
   leaf(end,dir,theta*sign,len,leafTint,width,bias,erode);
  }
  root=end;
 }
}
void bark(PairP a,PairP b,float ra,float rb,V c,int segments,float curl){
 V dir=unit(b.p-a.p);
 V n=norm(abs(dir.x)>.9f?up:V(1,0,0),dir);
 V t=cross(dir,n);
 A x,y;
 for(int i=0;i<=segments;i++){
  float ang=TAU*i/segments;
  V rad=t*cosf(ang)+n*sinf(ang);
  V fac=rad*(1.f+curl*nf(rad.x*6.37f,rad.z*5.54f));
  V light=c*(.61f+.17f*rad.x+.35f*rad.y+.12f*rad.z+.21f*nf(rad.x*9.f,rad.z*9.f));
  A s(a.p+fac*ra-dir*(ra*.19f),light,a.vel());
  A e(b.p+fac*rb+dir*(rb*.24f),light*1.11f,b.vel());
  if(i)face(x,y,e,s,TRUNK);
  x=s;y=e;
 }
}
void spray(PairP base,float spread,float hang,V dir,V tint,R &r){
 for(int j=0;j<15;j++){
  V vec=dir*.44f+r.ball()*spread+V(-.16f,.14f-hang*.154f,0);
  V dark=V(.027f,.032f,.014f);
  float size=r.f(.248f,.752f);
  float theta=r.f(0,TAU);
  float t=sinf(T*7.4f+theta),t0=sinf((T-dt)*7.4f+theta);
  PairP tip=base.offset(vec+V(-.1f,.14f*t,0),vec+V(-.1f,.14f*t0,0),size);
  if(base.p.z-eye.o.z<7)bark(base,tip,.01f,.0038f,dark,3,.05f);
  float l=r.f(.79f,1.61f)*spread;
  whip(tip,l,hang,tint*r.f(.66f,1.36f),r);
 }
}
void crown(PairP shoulder,V target,float arch,float width,float hang,float rad,R &r){
 V d=target-shoulder.p;
 const int steps=8;
 V prev=shoulder.p;
 PairP a=shoulder;
 V dark(.041f,.035f,.022f);
 float theta=r.f(0,TAU);
 Drag g=flex(target,T,.67f),k=flex(target,T-dt,.67f);
 for(int i=1;i<=steps;i++){
  float u=float(i)/steps;
  float fall=4.f*(1.f-u)*u;
  V rest=shoulder.p+d*u+up*(fall*arch)+V(.13f*cosf(5.92f*u+theta),.065f*sinf(9.41f*u+theta),.11f*sinf(4.61f*u+theta))*fall;
  V axis=rest-prev;
  float h=len(axis),q=.26f*(.15f+u);
  V v=unit(axis)+V(1.17f-g.force,g.heave,g.dz)*q;
  V v0=unit(axis)+V(1.17f-k.force,k.heave,k.dz)*q;
  PairP b=a.offset(v,v0,h);
  bark(a,b,rad*(1.16f-.85f*u),rad*(1.02f-.85f*u),dark,rad>.095f?10:6,.11f);
  prev=rest;a=b;
  if(i>=3){
   for(int side:{1,-1}){
    float sideway=side*r.f(.21f,1.f);
    float lift=r.f(-.32f,.61f);
    V v=V(r.f(-.46f,.69f),lift,sideway);
    PairP off=a.offset(v+V(.18f*(1.17f-g.force),g.heave*.21f,g.dz),v+V(.18f*(1.17f-k.force),k.heave*.21f,k.dz),width*(.33f+.41f*r()));
    bark(a,off,.041f,.014f,dark,4,.07f);
    V tint=twigLight(off.p)*r.f(.62f,1.32f);
    spray(off,width,hang,unit(v),tint,r);
   }
  }
 }
}
void tree(){
 if(shot>=3)return;
 R r(94972u);
 V root=willow-up*.24f;
 PairP s{root,root};
 V tint(.05f,.036f,.022f);
 array<PairP,9> trunk;
 trunk[0]=s;
 Drag g=flex(root,T,0),k=flex(root,T-dt,0);
 for(int i=1;i<=8;i++){
  float u=i/8.f;
  V d=V(.146f+.163f*sinf(u*7.8f)-.4f*u,1.f,.14f*sinf(u*5.6f));
  PairP n=s.offset(d+V(.028f*u*(1.22f-g.force),0,0),d+V(.028f*u*(1.22f-k.force),0,0),.52f);
  bark(s,n,.324f-.23f*u,.294f-.233f*u,tint,23,.187f);
  trunk[i]=n;s=n;
 }
 struct Crown {int start; V goal;float arch,width,hang,radius;};
 Crown canopy[]={
  {4,V(2.81f,2.87f,.34f),.49f,1.09f,1.04f,.138f},
  {4,V(-1.99f,2.77f,.46f),.37f,.99f,.52f,.124f},
  {4,V(-.26f,3.12f,-1.06f),.26f,.83f,.21f,.104f},
  {5,V(.83f,3.12f,1.9f),.49f,1.11f,.23f,.089f},
  {5,V(-1.66f,3.81f,-1.46f),.32f,1.12f,.17f,.119f},
  {5,V(1.83f,3.94f,-.99f),.21f,1.01f,.28f,.096f},
  {6,V(1.61f,4.81f,.56f),.28f,1.18f,.41f,.091f},
  {6,V(-1.72f,4.28f,.64f),.27f,.96f,.06f,.084f},
  {7,V(-.42f,5.21f,-1.17f),.37f,.96f,-.17f,.072f},
  {7,V(.58f,5.3f,1.43f),.37f,1.14f,-.29f,.074f},
  {8,V(-.94f,5.98f,.63f),.16f,.89f,-.56f,.061f},
  {8,V(.51f,5.77f,-.47f),.19f,1.01f,-.48f,.069f},
 };
 for(auto c:canopy)crown(trunk[c.start],willow+c.goal,c.arch,c.width,c.hang,c.radius,r);
 for(int i=0;i<11;i++){
  float phi=i*TAU/11;
  V dir(cosf(phi),0,sinf(phi));
  V a=willow+up*(.49f+r.s()*.15f);
  V b=willow+dir*r.f(.29f,.55f)+up*.216f;
  V c=willow+dir*r.f(.65f,1.11f)-up*.016f;
  V dark=V(.054f,.036f,.022f)*r.f(.72f,1.31f);
  roundBar(a,b,.118f,.094f,dark,TRUNK,7);
  roundBar(b,c,.108f,.021f,dark,TRUNK,7);
 }
}

