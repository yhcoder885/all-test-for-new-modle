#pragma once
#include "base.h"

namespace film::dawn{
const V star=norm({-.203f,.0361f,1.f});
const C apricot{1,.468f,.189f};
const C azure{.095f,.181f,.284f};
Img<C> panorama;
// A shallow layer of tilted cumulus filaments. Horizontal distance units
// are kilometres. Curvature limits the distance to the base at the horizon.
F vapor(V p){
 F z=p.y;
 F extent=ss(-.24f,.29f,z)*ss(1.37f,.64f,z);
 F strata=vol(p*V(.42f,.212f,.639f));
 V a=p*V(1.19f,1.134f,2.483f)+V(39+z*.96f,43.f,17.f);
 F q=vol(a)*.591f+.25f*vol(a*2.34f)+.123f*vol(a*5.54f)+.067f*vol(a*12.48f);
 F body=.46f*strata+.66f*q;
 return extent*ss(.494f,.793f,body-.104f*sq(z-.37f));
}
C skyRay(V d,bool rough){
 F y=d.y;
 F mu=sat(dot(d,star));
 F distance=sqrtf(max(0.f,2-2*mu));
 F horizon=expf(-y*12.3f);
 F corona=expf(-distance*6.29f),fwd=expf(-distance*2.46f);
 F violet=bell((y-.17f)/.131f);
 C rim=mix(C(.374f,.318f,.32f),C(1.368f,.542f,.195f),.894f*fwd);
 C sky=mix(C(.041f,.129f,.241f),rim,horizon);
 sky+=C(.176f,.069f,.073f)*(violet*(.261f+.739f*fwd));
 sky+=C(.933f,.513f,.143f)*(.46f*fwd+.69f*corona);
 F high=fbm(1.79f*d.x/(y+.116f),4.363f*d.z/(y+.117f),5);
 sky+=C(.31f,.293f,.253f)*ss(.508f,.936f,high)*(.282f+.61f*mu);
 // Integrate extinctive opacity and forward scattering along the cloud ray.
 F cover=ss(.019f,.068f,y);
 if(cover>0.f){
  F dist=2.f/(y+sqrtf(y*y+.003f)),span=.496f/(y+.031f);
  F transmission=1.f;
  C sum;
  int n=rough?16:36;
  for(int i=0;i<n;i++){
   F u=(i+.36f)/n;
   V p=d*(dist+span*u);
   p.y=u;
   F amount=vapor(p);
   if(amount<.002f)continue;
   F light=.47f*vapor(p+V{-.026f,.022f,.116f});
   light+=.51f*vapor(p+V{-.067f,.081f,.354f})+.96f*vapor(p+V{-.193f,.173f,.913f});
   F forward=expf(-2.69f*light);
   C cloud=mix(C(.067f,.091f,.165f),C(.271f,.222f,.212f),ss(.02f,.86f,u));
   cloud+=C(1.213f,.515f,.216f)*((.291f+1.31f*fwd)*forward*(1.f-.67f*u));
   F abs=1-expf(-amount*span*3.693f/n);
   sum+=cloud*(abs*transmission);
   transmission*=1-abs;
   if(transmission<.017f)break;
  }
  C scatter=mix(rim,C(.337f,.254f,.298f),.68f);
  F haze=1-expf(-.042f*dist);
  C c=sky*transmission+sum;
  sky=mix(sky,mix(c,scatter,haze*(1.f-transmission)),cover);
 }
 return sky;
}
void light(){
 // Angular radiance cache. The distribution concentrates the samples at the horizon.
 int w=quick?1024:4096,h=quick?140:516;
 const char *file=quick?"out/test-dawn1.cache":"out/dawn1.cache";
 panorama.resize(w+1,h);
 size_t count=panorama.data.size();
 if(filesystem::exists(file)&&filesystem::file_size(file)==count*sizeof(C)){
  FILE *f=fopen(file,"rb");
  if(!f||fread(panorama.data.data(),sizeof(C),count,f)!=count)exit(6);
  fclose(f);return;
 }
 for(int j=0;j<h;j++)for(int i=0;i<=w;i++){
  F a=(i/F(w)-.5f)*tau;
  F y=sq(j/F(h-1)),l=sqrtf(1-y*y);
  V d={l*sinf(a),y,l*cosf(a)};
  panorama(i,j)=skyRay(d,quick);
 }
 string tmp=string(file)+".part";
 FILE* f=fopen(tmp.c_str(),"wb");
 if(!f||fwrite(panorama.data.data(),sizeof(C),count,f)!=count)exit(6);
 fclose(f);rename(tmp.c_str(),file);
}
inline C hemisphere(V d,F spread=.001f,bool glare=true){
 F u=.5f+atan2f(d.x,d.z)/tau+.000284f*(t-45);
 F v=sqrtf(sat(abs(d.y)));
 C base=panorama.sample(frac(u)*(panorama.w-1),v*(panorama.h-1));
 // Amber absorption is strongest along a grazing ray.
 F grazes=bell(d.y*8.91f);
 base*=C(.96f,.875f,.801f)-C(.038f,.104f,.116f)*grazes;
 F angle2=length2(d-star);
 F sep=sqrtf(angle2);
 F f=ss(.00934f+spread,.00878f-spread,sep);
 if(glare)base+=C(19.3f,10.36f,4.66f)*(f*.009f/(.009f+spread));
 base+=C(1.31f,.655f,.258f)*(bell(sep*26.f)+.412f*bell(sep*11.61f));
 return base;
}
}

