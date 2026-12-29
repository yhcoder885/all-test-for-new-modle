#pragma once
#include "boat.h"
#include "baths.h"
namespace film::mooring {
// A fixed landmark at the far end of the traverse. The life belt has a
// painted outer wall so that even a grazing view can distinguish its bands.
constexpr V site(1.544f,0,99.137f);
constexpr F yaw=.284f;
V pin,center,normal,across,along;
const Mat hawser{Kind::grip,{.392f,.321f,.214f},.82f};
const Mat stripe{Kind::rubber,{.783f,.712f,.536f},.443f};
const Mat shell{Kind::rubber,{.417f,.064f,.022f},.326f};
void cleat(){
 V a=turn(X,Y,yaw),z=turn(Z,Y,yaw);
 V base=site-a*.376f+Y*(highTide-.692f);
 pin=base-z*.101f;
 for(int i:{-1,1}){
  V u=base+Y*(i*.063f);
  pipe(u-Y*.042f,u+Y*.042f,.068f,copper,18);
  pipe(u,u-z*.108f,.021f,copper);
 }
 pipe(pin-Y*.117f,pin+Y*.117f,.0164f,copper);
 for(int i=-1;i<2;i++)ring(pin+Y*(.024f*i),X*.026f,Z*.027f,.0117f,hawser,13,6);
 // Worn enamel depth stripes sit on a small brass collar at the other end.
 V rail=site+a*.376f+Y*(highTide-.844f);
 pipe(rail-Y*.178f,rail+Y*.184f,.064f,copper,23);
 pipe(rail-Y*.151f,rail+Y*.151f,.067f,redPaint,23);
 for(int i:{-1,1}){
  V p=rail+Y*(.104f*i);
  pipe(p-Y*.026f,p+Y*.026f,.068f,whitePaint,24);
 }
}
inline F height(V v){return highTide-swell::sea(v,true).y;}
inline V rim(F f,F extra=0.f){
 V r=across*cosf(f)+along*sinf(f);
 return center+r*(.342f+extra)+normal*(.006f*sinf(3*f+.593f));
}
void swing(){
 F s=t-45;
 F sweep=.291f+.132f*sinf(.81f*s)+.041f*cosf(1.326f*s);
 F arm=1.087f+.063f*sinf(.791f*s);
 center=pin-(X*sinf(sweep)+Z*cosf(sweep))*arm;
 F near=height(center-Z*.321f),far=height(center+Z*.321f);
 F left=height(center-X*.321f),right=height(center+X*.321f);
 F tide=.25f*(near+far+left+right);
 center.y=tide-.048f+.007f*sinf(s*3.21f);
 normal=norm(V{(right-left)*1.456f-.047f,-1,(far-near)*1.41f+.062f+.051f*sinf(s*1.958f)});
 F spin=.317f+sweep*.672f+.114f*sinf(.479f*s);
 across=norm(cross(normal,circle(spin+pi*.5f)));
 along=cross(normal,across);
 for(int j=0;j<4;j++){
  F base=j*pi*.5f;
  auto panel=[&](F lo,F hi,Mat mat,int n){
   tube([&](F f){return rim(base+mix(lo,hi,f));},.0897f,mat,n,18);
  };
  panel(0,1.109f,shell,17);
  panel(1.109f,pi*.5f,stripe,9);
  for(F a:{1.109f,pi*.5f}){
   V r=norm(rim(base+a)-center);
   ring(rim(base+a),r*.0897f,normal*.0897f,.00223f,hawser,19,5);
  }
  F hand=base+1.311f;
  V out=norm(rim(hand)-center);
  ring(rim(hand),out*.093f,normal*.092f,.009f,hawser,24,8);
  tube([&](F f){
   F a=hand+f*.5f*pi;
   return rim(a,.101f+.032f*sinf(pi*f))-normal*(.025f*sinf(pi*f));
  },.0089f,hawser,19,7);
 }
 // Tension holds the loop above the surface. The belly of the wet line
 // curves toward the water on the ceiling. A short free end follows the chop.
 V q=pin-center;
 F a=atan2f(dot(q,along),dot(q,across));
 V end=rim(a,.097f)+normal*.011f;
 tube([&](F f){
  V v=mix(pin,end,f);
  F sag=.127f+.026f*sinf(1.351f*s);
  return v+Y*(sag*sinf(pi*f))-X*(.044f*sinf(f*pi));
 },.0126f,hawser,27,9);
 V out=norm(rim(a)-center);
 ring(rim(a),out*.092f,normal*.093f,.0127f,hawser,23,8);
}
// Capillary adhesion and short radiating ripples at each mooring shoe.
// Height slopes are specified in the local vertical frame of each sea.
inline V anchored(V p,V a,F angle,F time){
 if(abs(p.x-a.x)>1.31f||abs(p.z-a.z-.812f)>.946f)return {};
 V d=p-a-turn(Z,Y,angle)*.846f;
 V u=turn(X,Y,angle);
 V q=d-u*copysignf(.376f,dot(d,u));
 q.y=0;
 F r=sqrtf(q.x*q.x+q.z*q.z)+.0001f;
 if(r>.79f)return {};
 F u0=max(0.f,r-.047f);
 F A=.0081f*expf(-u0*49.f);
 F mag=.0036f*sq(ss(.783f,0,r));
 F chroma=sinf(37.f*r-9.412f*time+a.z);
 F slope=(-49.f*A+mag*(37.f*chroma))/r;
 return {q.x*slope,A-mag*cosf(37.f*r-9.412f*time+a.z),q.z*slope};
}
inline V wake(V p,bool high){
 if(p.z<91.f)return anchored(p,{2.12f,0,88.634f},-.211f,t);
 V w=anchored(p,site,yaw,t);
 if(!high||abs(center.x-p.x)>.98f||abs(center.z-p.z)>.97f)return w;
 V d=p-center;
 F radius=sqrtf(d.x*d.x+d.z*d.z)+.00001f;
 F gap=radius-.343f;
 F e=max(.0f,abs(gap)-.057f);
 F wet=.0047f*expf(-e*41.7f);
 F wash=.0029f*bell(e*3.73f);
 F wave=(e+.01f*noise(p.x*7.f,p.z*11.f))*48.f-8.73f*t;
 F slope=copysignf(1.f,gap)*(-41.7f*wet+48.f*wash*cosf(wave))/radius;
 return w+V{d.x*slope,wet+wash*sinf(wave),d.z*slope};
}
}

