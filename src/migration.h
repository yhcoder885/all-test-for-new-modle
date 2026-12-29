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
F pump(F u){
 F d=t-39.1f;
 return sinf(d*1.091f+.26f*sinf(.681f*d)+1.36f-4.21f*u);
}
V spine(F u){
 F pulse=pump(u);
 F y=.071f*sinf((u-.1f)*8.f)+pulse*(.061f+1.442f*ss(.431f,1,u));
 F z=.52f*(u-.3f)*sinf(.62f*t+2.75f*u);
 return V{(.487f-u)*L,y,z};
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
 center={3.07f*f+.35f*sinf(f*.69f),14.556f+.303f*sinf(f*.76f+.23f)+.064f*f,38.324f+.403f*f};
 F roll=.559f*sinf(f*.438f-.412f)-.096f;
 front=norm({1,.042f*cosf(f*.724f),.084f+.095f*sinf(f*.613f)});
 lateral=turn(norm(cross(front,Y)),front,roll);up=cross(lateral,front);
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
 if(h.tri->mat.type==Kind::fish)
  return C(.045f,.154f,.172f)+C(.814f,1.734f,1.94f)*tail(sat(dot(reflection(d,h.n),beamDir)));
 V q=h.p-center;
 V p={dot(q,front),dot(q,up),dot(q,lateral)};
 F u=.487f-p.x/L;
 V v=p-spine(u);
 F a=atan2f(v.z,-v.y)+.014f*sinf(27.f*u+v.z*9.75f)+.031f*sinf(18.f*u);
 F throat=ss(.019f,.152f,u)*ss(.668f,.416f,u)*ss(1.39f,.592f,abs(a));
 F pleat=ss(.012f,.228f,abs(tile(a,.113f))/.113f);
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
 F ripple=clamp(swell::lens(h.p),.43f,2.f);
 C band=C(.048f,.23f,.347f)*(1.234f*rim);
 C bounce=C(.002f,.018f,.03f)*(.59f+salt*.48f);
 F direct=sat(dot(h.n,beamDir));
 C c=skin*(C(.157f,.402f,.433f)*(.26f+.74f*sat(-h.n.y))+C(.737f,1.38f,1.41f)*(direct*(.361f+.73f*ripple)));
 c*=.412f+.843f*salt+.182f*min(1.6f,ripple);
 c*=.179f+.74f*sat(dot(h.n,V{-.173f,-.693f,.713f}));
 return c+band+bounce;
}
}

