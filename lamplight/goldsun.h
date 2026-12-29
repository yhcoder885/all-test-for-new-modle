#pragma once
#include "path.h"

namespace fieldwork {
constexpr V sun={-.129f,.083f,1.f};

// Atmospheric perspective is evaluated in radiance, with the rendering
// primitives kept in perceptual units for compatibility with film.h.
inline V rootC(V x){return {sqrtf(max(.0f,x.x)),sqrtf(max(.0f,x.y)),sqrtf(max(.0f,x.z))};}
inline C scatter(C original,C haze,F w){return rootC(mix(original*original,haze*haze,w));}

namespace skybank {
// The cloud bases are horizontal. Rays skimming beneath the layer travel
// through more density; perspective takes care of the narrowing bands.
// Includes the overscan above the last rolled, upward frame.
constexpr int SX=2460, SY=928;
constexpr F kx=749.f, ky=852.f;
C vault[SY][SX];
inline F broad(F x,F z){
 F q=noise(x*.55f,z*.69f);
 return .49f*q + .285f*noise(x*1.601f+.68f*q,z*1.304f)+
        .155f*noise(x*3.52f-.27f*z,z*2.71f+.38f*x) +
        .084f*noise(x*6.86f+.85f*z,z*5.4f-.12f*x);
}
inline F cloud(V p,F base){
 F height=ss(-.11f,.23f,p.y)*ss(1.1f,.56f,p.y);
 F n=plume(V{p.x*3.82f, p.y*1.54f, p.z*3.82f});
 F a=plume(V{p.x*10.72f+.32f*n,p.y*4.73f,p.z*9.81f-.46f*n});
 return sat(height*2.81f*(base-.231f)+.79f*n+.41f*a-1.273f);
}
C sampleCloud(F x,F y) {
 F da=sqrtf(sq(x-sun.x)+sq(y-sun.y));
 F horizon=expf(-max(0.f,y)*6.9f);
 C env=mix(C(79,132,164),C(271,187,108),horizon);
 env+=C(58,32,14)*expf(-3.87f*da);
 // A thin cirrus band beyond the denser altocumulus, streaked by shear.
 F q=detail(x*2.81f-y*5.16f+63.8f,y*18.28f+4*x+4.1f,6);
 F cirrus=ss(.345f,.78f,q);
 env=mix(env,mix(C(233,195,183),C(264,181,99),horizon),.47f*cirrus);
 if(y<-.035f)return env;
 const int count=15;
 F v=1.f/(.118f+max(y,-.03f)),z0=.69f*v;
 F alpha=0; C illum{};
 F u=x*v;
 F rim=expf(-4.79f*da);
 F low=ss(.014f,.17f,y);
 F aperture=.123f*expf(-6.68f*da);
 F small=detail(u*52+12,z0*29.3f+u*5.2f,5);
 F warp=detail(.53f*u*52+2.61f,z0*17.8f-u*6.28f,4);
 F density=.012f*low-aperture+.237f*(small-.49f)+.132f*(warp-.53f);
 for(int i=0;i<count && alpha<.993f;i++){
  F h=(i+.5f)/count;
  // Sub-kilometre depth ranges for each of the five lighting bands.
  F z=z0*(1.f+.156f*h)+.062f*(warp-.49f),a=x*z+.053f*(small-.51f);
  V p=V{1.96f*a+6.212f-.86f*z, h, z*.799f+a*.31f+15.78f};
  F base=broad(p.x,p.z)+density;
  if(base<.209f)continue;
  F mass=cloud(p,base);
  if(mass<.001f)continue;
  F tau=mass*mix(.91f,1.05f,sat(v*.19f));
  F weight=(1-alpha)*(1-expf(-tau));
  V dp={-.174f,.048f,.113f};
  F second=cloud(p+dp,broad(p.x+dp.x,p.z+dp.z)+density);
  F forward=broad(p.x+3.68f*dp.x,p.z+3.68f*dp.z)+density;
  F facing=sat(.46f+2.17f*(mass-second));
  F direct=expf(-3.6f*second-3.8f*max(0.f,forward-.32f));
  F edge=ss(.64f,.041f,mass);
  F hot=(.13f+.87f*direct)*(.38f+.78f*facing)+.64f*edge*direct;
  C dark=mix(C(61,68,91),C(117,75,67),horizon);
  dark=dark*(.74f+.61f*h+.34f*direct);
  C light=mix(C(205,148,119),C(285,155,50),horizon);
  C color=dark+light*((.108f+.26f*rim)*edge+hot*(.58f+1.5f*rim));
  color+=C(117,79,69)*(low*.089f+.19f*q);
  illum+=color*weight;
  alpha+=weight;
 }
 C c=mix(env,env*(1-alpha)+illum,.2f+.8f*ss(.026f,.158f,y));
 // Forward scattering inside the thin veil at the sun, plus a broad warm horizon.
 F veil=sat(horizon*.91f+.84f*rim*rim);
 c=mix(c,mix(C(247,170,112),C(283,195,112),rim),.85f*veil);
 c+=C(83,57,27)*((.46f+.73f*(1-alpha))*rim);
 c+=C(56,51,48)*(.27f*(q-.5f)+.31f*rim+alpha*.41f*(small-.57f));
 return c;
}
void build(){
 for(int y=0;y<SY;y++)for(int x=0;x<SX;x++){
  F u=(x-SX*.5f)/kx,v=(y-72)/ky;
  vault[y][x]=sampleCloud(u,v);
 }
}
void paint(){
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  V v=cam.ray(i,j); F inv=1/v.z,x=v.x*inv,y=v.y*inv;
  F a=clamp((x-.00252f*T*(.34f+.94f*y))*kx+SX*.5f,0.f,SX-1.01f);
  F b=clamp((y+.00027f*T)*ky+72,0.f,SY-1.01f);
  int k=a,l=b;
  C* p=vault[l]+k;
  C c=mix(mix(p[0],p[1],a-k),mix(p[SX],p[SX+1],a-k),b-l);
  F r=sq(x-sun.x)+sq(y-sun.y);
  c+=C(93,103,93)*(.11f/(1+22*r)+.58f/(1+109*r)+1.33f/(1+1400*r));
  c+=C(505,680,840)*ss(.000168f,.000116f,r);
  field[j*W+i]={c,510};
 }
}
} // skybank
} // fieldwork
