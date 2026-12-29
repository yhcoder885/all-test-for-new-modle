#pragma once
#include "geo.h"
namespace film::migration{
// Humpback moving over the oculus. Coordinates are metres, U from
// rostrum to peduncle, eta around a cross section in the transverse plane.
constexpr F L=14.73f;
Mat dorsal(Kind::whale,{.076f,.121f,.161f});
Mat flipper(Kind::fin,{.614f,.666f,.608f});
Mat umber(Kind::whale,{.049f,.074f,.087f});
V center,front,up,lateral;
inline V coord(V local){
 return center+front*local.x+up*local.y+lateral*local.z;
}
F pumpAt(F s,F u){
 F d=s-39.1f;
 return sinf(d*1.091f+.26f*sinf(.681f*d)+1.36f-4.21f*u);
}
F pump(F u){return pumpAt(t,u);}
V spineAt(F s,F u){
 F pulse=pumpAt(s,u);
 F y=.071f*sinf((u-.1f)*8.f)+pulse*(.061f+1.442f*ss(.431f,1,u));
 F z=.52f*(u-.3f)*sinf(.62f*s+2.75f*u);
 return V{(.487f-u)*L,y,z};
}
V spine(F u){return spineAt(t,u);}
struct Attitude{
 V o,a,b,c;
 V world(V p)const{return o+a*p.x+b*p.y+c*p.z;}
};
Attitude pose(F s){
 F f=s-39.13f;
 V o={3.07f*f+.35f*sinf(f*.69f),14.556f+.303f*sinf(f*.76f+.23f)+.064f*f,38.324f+.403f*f};
 F roll=.559f*sinf(f*.438f-.412f)-.096f;
 V a=norm({1,.042f*cosf(f*.724f),.084f+.095f*sinf(f*.613f)});
 V c=turn(norm(cross(a,Y)),a,roll);
 return {o,a,cross(c,a),c};
}
void vortices(F s){
 // Follow the actual fin-tip curve at the time each parcel is shed.
 // Tiny pockets of entrained air are buoyant toward this sea's underside.
 if(s<33.f||s>=45.f)return;
 for(int k=0;k<2138;k++){
  Rng rng{key(k,616521)};
  F emit=32.42f+rng()*12.69f,age=s-emit;
  if(age<0||age>2.614f)continue;
  Attitude then=pose(emit);
  F sign=(k&1)?1.f:-1.f;
  bool tail=k%5<3;
  F f=emit-39.13f;
  F drive=pumpAt(emit,1.173f);
  F duty=tail?.59f+.41f*sq(drive):.717f+.26f*cosf(.812f*emit-2.051f+.971f*sign);
  if(rng()>duty)continue;
  F phase=rng()*tau+sign*age*3.41f;
  V p;
  if(tail){
   F a=.81f+.188f*rng();
   F x=.252f-1.651f*a-.29f*a*a;
   F y=.34f*(drive-pumpAt(emit,1.f))+.229f*a*a-.31f*x*cosf(1.091f*f-2.76f);
   p=spineAt(emit,.962f)+V{x,y,a*sign*2.667f};
  }else{
   F u=1-.151f*rng();
   F y=-.25f-.673f*sinf(u*3.27f)+.55f*u*sinf(.812f*emit-2.051f*u+.971f*sign);
   p=spineAt(emit,.294f)+V{-2.02f*u-.841f*u*u,y,(.82f+4.14f*u)*sign};
  }
  F radius=(.017f+.183f*age)*(.49f+.72f*rng());
  V q=then.world(p)+then.b*(radius*cosf(phase))+then.c*(radius*sinf(phase));
  q+=then.a*(1.694f*(1.f-expf(-1.494f*age))+.11f*rng.sym());
  q.y-=age*(.123f+.207f*rng());
  F r=(.0048f+.0197f*sq(rng()))*ss(.01f,.17f,age)*ss(2.614f,1.32f,age)*ss(11.43f,11.55f,q.y);
  if(r<.0026f)continue;
  Mat m(Kind::foam,C{.051f,.179f,.247f}*(.49f+1.53f*rng()));
  oval(q,X*(r*1.19f),Y*(r*.93f),Z*r,m,5,3);
 }
}
template<class Func>void loft(Func surf,int nu,int nv,Mat m){
 vector<V> pos((nu+1)*(nv+1)),normal(pos.size());
 for(int i=0;i<=nu;i++)for(int j=0;j<=nv;j++){
  F u=i/F(nu),v=j/F(nv);
  int id=i*(nv+1)+j;
  pos[id]=surf(u,v);
  V a=surf(min(1.f,u+.00031f),v)-surf(max(0.f,u-.00031f),v);
  V b=surf(u,v+.00031f)-surf(u,v-.00031f);
  normal[id]=norm(cross(a,b));
 }
 auto tri=[&](int a,int b,int c){
  mesh->tri(pos[a],pos[b],pos[c],normal[a],normal[b],normal[c],m);
 };
 for(int i=0;i<nu;i++)for(int j=0;j<nv;j++){
  int k=i*(nv+1)+j;
  tri(k,k+nv+1,k+nv+2);
  tri(k+nv+2,k+1,k);
 }
}
V body(F s,F v){
 static const Knot profile[]={
 {0,{.051f,.052f,.076f}},{.023f,{.573f,.307f,.086f}},{.07f,{.851f,.494f,.059f}},
 {.147f,{1.083f,.766f,.016f}},{.23f,{1.208f,1.048f,0}},{.32f,{1.213f,1.262f,-.083f}},
 {.396f,{1.139f,1.218f,-.104f}},{.557f,{.894f,1.087f,.0f}},
 {.68f,{.63f,.859f,.028f}},{.765f,{.436f,.601f,.054f}},
 {.87f,{.263f,.403f,.013f}},{.933f,{.228f,.29f,0}},{1,{.113f,.138f,0}}};
 V section=spline(s,profile);
 F sn,cs;sincosf(v*tau,&sn,&cs);
 F throat=ss(.008f,.128f,s)*ss(.536f,.327f,s)*ss(.15f,-.6f,cs);
 F pleat=1+.013f*throat*sinf(v*226.19f);
 F jaw=ss(.309f,.211f,s)*bell((cs-.154f-.138f*sinf(s*9.1f))/.068f);
 V local=spine(s)+V{0,section.z+section.y*cs*pleat,section.x*sn*(pleat-.054f*jaw)};
 return coord(local);
}
void leviathan(F s){
 if(s<28.81f||s>=45.f)return;
 F f=s-39.13f;
 Attitude rig=pose(s);
 center=rig.o;front=rig.a;lateral=rig.c;up=rig.b;
 vortices(s);
 loft(body,86,62,dorsal);
 // Rostral tubercles. Throat-stripes tighten from chin to chest.
 for(int sign:{1,-1}){
  Rng r{U(851231+sign*3643)};
  for(int k=0;k<27;k++){
   F u=.011f+r()*.188f,v=(.133f+r()*.165f)*sign;
   V a=body(u,v);
   F radius=.029f+.051f*r();
   oval(a,front*(radius*1.351f),up*radius,lateral*radius,k%4?dorsal:flipper.tint(.461f),6,4);
  }
  tube([&](F u){u=.004f+.247f*u;return body(u,(.25f-asinf(.157f+.138f*sinf(u*9.1f))/tau)*sign);},
   .035f,umber,20,7);
  V socket=body(.248f,sign*.247f);
  oval(socket,front*.135f,up*.085f,lateral*.044f,umber,9,6);
  // Pectoral flippers with independent pitch and a lobed leading edge.
  auto fin=[&](F u,F v){
   F w=.578f*powf(max(0.f,sinf(u*pi)),.49f)*(.923f+.22f*sinf(u*6.37f))+.166f*ss(.321f,0,u);
   F b=.119f*sq(sinf((u+.019f)*pi*9))*ss(.89f,.67f,u)*ss(.04f,.13f,u);
   F a=cosf(v*tau),l=sinf(v*tau);
   F x=-2.02f*u-.841f*u*u+w*(a-.39f*u)+b*ss(.1f,.8f,a);
   F y=-.25f-.673f*sinf(u*3.27f)+.55f*u*sinf(.812f*t-2.051f*u+.971f*sign)+w*(.196f*l-.229f*a);
   F z=(.82f+4.14f*u+.213f*w*a)*sign;
   return coord(spine(.294f)+V{x,y,z});
  };
  loft(fin,52,14,flipper);
  // Crescent fluke. Spanwise flex lags the vertical drive of the peduncle.
  auto lobe=[&](F u,F v){
   F a=cosf(tau*v),b=sinf(tau*v);
   F sweep=1.651f*u+.29f*u*u;
   F width=.695f*(1-.278f*u)*sqrtf(max(0.f,1-u*u));
   F phase=pump(1.f+.173f*u);
   F notch=.264f*bell(u/.09f);
   F serr=.039f*sinf(47.73f*u)*ss(-.19f,-.93f,a);
   F x=.252f-sweep+width*a+notch+serr;
   F y=width*b*.147f+.34f*(phase-pump(1))+.229f*u*u-.31f*x*cosf(1.091f*f-2.76f);
   return coord(spine(.962f)+V{x,y,u*sign*2.667f});
  };
  loft(lobe,64,14,dorsal);
 }
 // Small hooked dorsal fin.
 auto dorsalFin=[&](F u,F v){
  return coord(spine(.699f)+V{-.68f*u+.533f*(1-u)*cosf(v*tau),.652f+.631f*u,.153f*(1-u)*sinf(v*tau)});
 };
 loft(dorsalFin,13,10,dorsal);
 // A shoal rolls through the beam ahead of the whale.
 Rng r{1124491};
 for(int i=0;i<147;i++){
  F a=(s-38.31f)+r.sym()*2.74f;
  F z=r.sym()*1.63f;
  F u=sin(1.023f*a+z*.168f);
  V p={a*2.09f+.712f*r.sym()+4.42f,13.181f+r.sym()*.915f+.341f*u,41.421f+z-.581f*a+.62f*u};
  F size=.056f+r()*.081f;
  V dir=norm({1,.156f*cosf(a*1.17f),-.36f+.43f*cosf(a)});
  V side=norm(cross(dir,Y));V b=cross(side,dir);
  Mat m(Kind::fish,C(.18f,.272f,.29f)*(.51f+r()));
  oval(p,dir*size,b*(size*.24f),side*(size*.139f),m,5,3);
  V w=p-dir*(size*1.427f)+side*(size*.25f*sinf(t*15.07f+i));
  triangle(p-dir*size*.656f,w+b*(size*.366f),w-b*(size*.327f),m);
 }
}
inline C animal(const Hit& h,V d,F mu){
 if(h.tri->mat.type==Kind::foam){
  V r=reflection(d,h.n);
  F cosine=sat(-dot(d,h.n));
  F edge=1.63f*sq(1-cosine);
  F rim=6.63f*bell((1-dot(r,beamDir))*27.f)+.965f*tail(sat(dot(-r,beamDir)));
  return h.tri->mat.base*(.214f+edge)+C(.39f,.951f,1.03f)*rim;
 }
 if(h.tri->mat.type==Kind::fish)
  return C(.045f,.154f,.172f)+C(.814f,1.734f,1.94f)*tail(sat(dot(reflection(d,h.n),beamDir)));
 V q=h.p-center;
 V p={dot(q,front),dot(q,up),dot(q,lateral)};
 F u=.487f-p.x/L;
 V v=p-spine(u);
 F a=atan2f(v.z,-v.y)+.014f*sinf(27.f*u+v.z*9.75f)+.031f*sinf(18.f*u);
 F throat=ss(.019f,.152f,u)*ss(.668f,.416f,u)*ss(1.39f,.592f,abs(a));
 F grooves=a+.0029f*sinf(u*57.71f+a*3.6f)+.0013f*sinf(u*177.13f);
 F pleat=ss(.008f,.274f,abs(tile(grooves,.113f))/.113f);
 F salt=fbm(p.x*3.41f,p.z*4.46f,4);
 F freckle=ss(.66f,.81f,salt+.116f*noise(p.x*44.f,p.z*44.f));
 F rim=sq(1-sat(-dot(d,h.n)));
 C skin=h.tri->mat.base;
 if(h.tri->mat.type!=Kind::fin){
  skin=mix(skin,C(.492f,.541f,.536f),throat*(.51f+.455f*pleat));
  skin+=C(.514f,.499f,.482f)*(freckle*(.26f+.74f*ss(.61f,.871f,u)));
  skin+=C(.237f,.231f,.215f)*ss(.856f,.977f,u)*ss(.37f,.66f,salt);
 }else{
  F root=ss(.916f,3.7f,abs(v.z)+salt*.37f);
  skin*=.044f+.748f*root+.095f*freckle;
 }
 // Linear scars, encrustations and skin pigment live in the whale's frame.
 F frecks=fbm(11.71f*p.x+3.31f*p.z,15.3f*p.z+5.31f*p.y,4);
 F scuff=ss(.0041f,.00061f,abs(tile(.327f*p.x+.486f*p.z+.41f*p.y+.0067f*frecks,.074f)));
 F cover=ss(.547f,.681f,frecks+.031f*salt)*ss(.31f,.76f,u);
 F scar=ss(.611f,.739f,salt)*scuff;
 skin+=C(.39f,.485f,.52f)*(.432f*scar+cover*.41f);
 skin*=.79f+.413f*frecks;
 F ripple=clamp(swell::lens(h.p),.37f,2.38f);
 C band=C(.048f,.23f,.347f)*(1.234f*rim);
 C bounce=C(.002f,.018f,.03f)*(.59f+salt*.48f);
 F direct=sat(dot(h.n,beamDir));
 C c=skin*(C(.157f,.402f,.433f)*(.26f+.74f*sat(-h.n.y))+C(.737f,1.38f,1.41f)*(direct*(.361f+.73f*ripple)));
 c*=.412f+.843f*salt+.182f*min(1.6f,ripple);
 c*=.179f+.74f*sat(dot(h.n,V{-.173f,-.693f,.713f}));
 // A narrow rim and a broad, shifting light field model the shallow
 // counterlight from the suspended water. Keep the pleats in shadow.
 V returnRay=norm(V{-.472f,-.673f,.571f});
 F side=sat(dot(h.n,returnRay));
 F spec=tail(sat(dot(reflection(d,h.n),returnRay)));
 F grazing=tail(1.f-sat(-dot(h.n,d)));
 F stria=.53f*noise(h.p.x*.42f+t*.109f,h.p.z*.71f)+.47f*noise(h.p.x*.7f,h.p.z*.413f-t*.063f);
 F flux=swell::lens(h.p-V{.81f,1,.271f}*h.p.y*.22f,.017f);
 F lance=ss(.553f,.748f,.79f*stria+.21f*(.7f+.26f*flux));
 C diffuse=skin*C(.099f,.322f,.371f)*((.31f+.61f*ripple)*side*(.02f+1.32f*lance));
 C specular=C(.115f,.374f,.432f)*(spec*(.17f+.27f*flux)*(.27f+.77f*stria)+.47f*grazing);
 F lightwell=ss(-.78f,.13f,sinf(h.p.x*.79f+h.p.z*.476f+t*.334f+salt*.327f));
 F penumbra=.687f+.364f*lightwell;
 F nearFin=h.tri->mat.type==Kind::fin?ss(15.42f,12.6f,h.p.y):0.f;
 C edge=C(.173f,.423f,.481f)*((.36f+nearFin*.94f)*grazing*(.61f+.36f*stria));
 return (c*.87f+diffuse)*penumbra+band+bounce+specular+edge;
}
}

