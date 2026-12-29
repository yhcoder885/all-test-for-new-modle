#pragma once
#include "boat.h"
namespace film::spray {
// Water clinging to the fold extrudes a neck. At pinch-off the broad base
// falls back, while the bead on the paper keeps the velocity of the crease.
const Mat salt{Kind::drop,C(.075f,.135f,.183f),.019f};
void globule(V p,F r,V dir,F squash,int seg=8){
 if(r<.00016f||p.y<-.137f||p.y>highTide+.137f)return;
 V v=norm(dir),u=perp(v),w=cross(v,u);
 F width=r/sqrtf(squash);
 oval(p,u*width,v*(r*squash),w*width,salt,seg,seg/2+1);
}
void release(){
 if(t<53.092f||t>54.713f)return;
 Rng rng{11673591};
 constexpr F beads[8]={.024f,.075f,.214f,.411f,.647f,.808f,.844f,.981f};
 for(int j=0;j<8;j++){
  F u=beads[j];
  F x=(u-.5f)*.227f;
  F z=(j%4?.032f:-.032f);
  F size=.0012f+.00386f*sq(rng())+.00127f*(j==6||j==1);
  F start=53.188f+.139f*rng();
  F when=j==6?53.676f:j==1?53.437f:start+.079f+.117f*rng();
  F age=t-when;
  F jitter=rng.sym()*17.f;
  F stretch=.69f+sq(rng())*.91f;
  V local={x,-.012f+.0051f*sinf(19.f*x+.71f),-z};
  V tip=ship.world(local);
  // Natural separation at the ends is earlier than on the broad, flat keel.
  if(t<start||age>.779f)continue;
  if(age<0){
   V base=tip;
   base.z-=min(.047f,(.347f+.014f*jitter)*tip.y);
   base.x+=.036f*tip.y*sinf(x*26.f);
   base.y=swell::sea(base,false).y-.003f;
   F gap=tip.y-base.y;
   if(gap<.001f)continue;
   F r=size*clamp(sqrtf(.008f/(.004f+gap)),.162f,1.66f);
   V prev=base;
   F prevR=r*2.96f;
   for(int k=1;k<=10;k++){
    F f=k*.1f;
    V p=mix(base,tip,f)-Z*(.072f*gap*sinf(f*pi))+X*(sinf(f*pi)*jitter*gap*.0034f);
    F bulb=bell((f-.9f)*9.f);
    F pinch=1.f-bell((f-.422f)*5.2f)*ss(-.097f,.001f,age);
    F radius=r*(.577f+1.819f*sq(sq(1-f))+1.341f*bulb)*pinch;
    pipe2(prev,p,prevR,radius,salt,7,false);
    prev=p;prevR=max(.00001f,radius);
   }
   globule(tip-Y*(size*.32f),size,Y,1.12f);
  }else{
   V birth=vesselAttitude(when).world(local);
   V speed=(vesselAttitude(when+.003f).world(local)-birth)/.003f;
   speed.y*=.76f;
   speed.z*=.88f;
   V pos=birth+speed*age-Y*(3.175f*age*age);
   V v=speed-Y*(6.35f*age);
   F r=size*(.75f+.25f*ss(.134f,0.f,age));
   if(pos.y>-.112f){
    globule(pos,r,v,1.41f+.36f*cosf(21*age+jitter),10);
    V chip=pos-Y*(size*(5.66f+23*age)*stretch)-Z*(.158f*age);
    globule(chip,r*.484f,v,1.27f);
   }
   F impact=when+(speed.y+sqrtf(max(0.f,sq(speed.y)+12.7f*birth.y)))/6.35f;
   V spot=birth+speed*(impact-when);
   if(j%4==2)swell::circles(spot.x,spot.z,impact,79*size);
  }
 }
}
void currents(){
 if(t<52.43f||t>58.69f)return;
 Rng r{73189};
 for(int k=0;k<3;k++){
  // Three heavy drops retain their identity as they cross through focus.
  constexpr F delay[3]={-.194f,-.348f,.216f};
  constexpr F x[3]={.627f,-.615f,-.36f};
  constexpr F z[3]={-.144f,.46f,.382f};
  constexpr F radii[3]={.0134f,.0183f,.0085f};
  F age=t-delay[k];
  F f=ss(53.18f,58.08f,age);
  V p=vessel(age)+V{x[k]+.171f*sinf(f*4.34f+k),.264f*sinf(f*pi)*cosf(3.23f*f+k),z[k]};
  F amount=ss(53.13f,53.544f,age)*ss(58.09f,57.69f,age);
  globule(p,radii[k]*amount,Y+X*(.42f*cosf(k+t*2.72f)),1.1f+.241f*cosf(14.87f*t+7.141f*k),17);
 }
 // The upper sea attracts a few buoyant, nearly weightless drops around the hull.
 // Their trajectories lead and trail the paper at different depths.
 for(int k=0;k<74;k++){
  F delay=.97f*r.sym()+.356f;
  F s=t-delay;
  F x=r.sym()*.681f,y=r.sym()*.267f,z=r.sym()*.747f;
  F a=t*.763f+tau*r();
  F size=.00071f+.00458f*sq(r());
  if(k%17==1)size*=2.27f;
  if(s<=53.071f||s>=58.147f)continue;
  F f=ss(53.11f,58.f,s),knot=sinf(f*pi);
  V p=vessel(s)+V{x+.273f*knot*sinf(a),y*knot,z-.127f*knot*cosf(a)};
  p.y+=.029f*(f-.5f);
  V d=Y+X*(.223f*cosf(a));
  F scale=ss(53.07f,53.52f,s)*ss(58.14f,57.79f,s);
  globule(p,size*scale,d,1+.23f*sinf(t*14.33f+a)+.73f*(1-knot),k%17==1?15:8);
 }
}
void landing(){
 if(t<57.76f||t>58.92f)return;
 Rng r{283573};
 for(int i=0;i<109;i++){
  F contact=57.964f+.181f*sq(r());
  F width=r.sym()*.128f;
  V at={width,0,(i%3?-1.f:1.f)*(.016f+.011f*r())};
  F angle=r()*tau;
  V v=circle(angle)*(.16f+.34f*r())-Y*(.481f+.624f*r())+Z*.266f;
  F size=.00084f+.00228f*sq(r());
  F dt=t-contact;
  if(dt<0||dt>.41f)continue;
  V src=vesselAttitude(contact).world(at);
  src.y=highTide-swell::sea(src,true).y+.002f;
  V p=src+v*dt+Y*(4.76f*sq(dt));
  V vel=v+Y*(9.52f*dt);
  globule(p,size,vel,1.037f+.51f*length(vel));
 }
}
void transfer(){
 release();
 currents();
 landing();
}
}

