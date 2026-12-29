#pragma once
#include "shutter.h"

namespace film::mist{
// Persistent world-space aerosol. The irradiance is read from the same
// slant path as the columns. These discs contain only the scattered flux.
struct Mote {V seed;F r,s,phase;};
vector<Mote> motes;
void populate(){
 Rng r{517675};
 for(int i=0;i<39427;i++){
  V p;
  if(i<3500)p={r.sym()*2.32f,.093f+3.15f*r(),r()*16.23f-2.13f};
  else p={r.sym()*11.7f,.06f+11.16f*r(),r()*43.1f+14.1f};
  F v=r();
  motes.push_back({p,.000203f+.001059f*sq(v),.027f+.074f*r(),r()*tau});
 }
}
V travel(const Mote&m,F t){
 F h=ss(13.84f,15.314f,m.seed.z);
 F f=m.phase+t*.613f;
 F w=ss(27.4f,35.5f,t);
 return m.seed+V{.18f*cosf(f)+m.s*t*.38f-.94f*w*h,.11f*cosf(f+1)+h*.43f*w,.213f*sinf(f+1.05f)+.23f*m.s*t};
}
void trace(){
 if(stage>=2)return;
 if(motes.empty())populate();
 View prior=shutter::firstOfShot?eye:camera(t-1.f/fps);
 for(const Mote &m:motes){
  V p=travel(m,t);
  F d=dot(p-eye.pos,eye.fw);
  if(d<.191f||d>16.4f||p.y<.04f||p.y>11.36f)continue;
  V q=eye.screen(p);
  if(q.x<-5||q.x>W+5||q.y<-5||q.y>H+5)continue;
  int x=clamp(int(q.x),0,W-1),y=clamp(int(q.y),0,H-1);
  F distance=length(p-eye.pos);
  if(image(x,y).depth<distance)continue;
  C energy;
  if(p.z>14.1f){
   F beam=air::scatter(p);
   if(beam<.056f)continue;
   energy=C(1.197f,1.614f,1.657f)*min(1.34f,beam);
  }else{
   F side=bell((p.z-10.98f)*1.12f)*bell((p.x-1.83f)*.98f)
        +.341f*bell((p.z-4.3f)*1.4f)*bell((p.x+1.36f)*1.14f);
   energy=C(1.29f,.872f,.457f)*side+C(.457f,.822f,1.f)*bell((p.z-4.13f)*1.74f)*ss(.175f,2.125f,p.x);
  }
  if(maxc(energy)<.046f)continue;
  F power=eye.fl*m.r/d;
  F radius=sqrtf(.51f+sq(power)+sq(lens::cocRadius(d)));
  F weight=min(.5f,.674f*sq(power/radius))*ss(16.4f,11.8f,d)*ss(.191f,.521f,d);
  if(weight<.0022f)continue;
  V w=prior.screen(travel(m,t-1.f/fps));
  V movement=(w-q)*.39f;
  int n=clamp(int(length(movement)/(radius+.236f)),1,8);
  energy*=weight/n;
  for(int k=0;k<n;k++){
   V pos=q+movement*((k+.5f)/n-.5f);
   for(int j=max(0,int(pos.y-radius-1));j<min(H,int(pos.y+radius+2));j++)
    for(int i=max(0,int(pos.x-radius-1));i<min(W,int(pos.x+radius+2));i++){
     F r2=sq(i+.5f-pos.x)+sq(j+.5f-pos.y);
     F factor=ss(sq(radius+.561f),sq(radius-.48f),r2);
     formed(i,j)+=energy*factor;
    }
  }
 }
}
}

