#pragma once
#include "nave.h"
#include "boat.h"
#include "dawn.h"
#include "mooring.h"

namespace film::strait{
void stair(V p,F phi,bool lamp0){
 V tangent=turn(X,Y,phi),away=turn(Z,Y,phi);
 V left=p-tangent*.376f,right=p+tangent*.376f;
 Mat nickel(Kind::chrome,{.651f,.598f,.51f},.189f);
 for(V q:{left,right}){
  pipe(q-Y*.223f,q+Y*(highTide+.223f),.047f,nickel,28);
  for(int i:{0,1}){
   V base=q+Y*(highTide*i);
   V axis=i?-Y:Y;
   pipe(base+axis*.024f,base-axis*.043f,.088f,copper,26);
   pipe(base+axis*.126f,base+axis*.184f,.056f,copper,21);
   tube([&](F f){
    F a=pi*f;
    return base+axis*(.153f+.419f*sinf(a))+away*(.423f-.423f*cosf(a));
   },.047f,nickel,36,14);
   pipe(base+away*.846f+axis*.153f,base+away*.846f-axis*.379f,.047f,nickel,22);
   pipe(base+away*.846f+axis*.039f,base+away*.846f-axis*.039f,.097f,copper,24);
  }
 }
 for(int j=0;j<17;j++){
  F y=(highTide-.798f)*(j+.5f)/17+.399f;
  V a=left+Y*y,b=right+Y*y;
  obox((a+b)*.5f,tangent*.371f,away*.093f,Y*.021f,nickel);
  for(int k=-2;k<3;k++){
   obox((a+b)*.5f+away*(k*.031f)+Y*.022f,tangent*.269f,away*.006f,Y*.003f,blackGrip,false);
  }
  for(V q:{a,b}){
   pipe(q-Y*.034f,q+Y*.035f,.061f,copper,18);
   pipe(q-away*.064f,q-away*.039f,.012f,nickel,8);
  }
 }
 if(lamp0){
  // A single caged maintenance lamp and its cable.
  V q=right+Y*2.543f;
  beam(q,q+tangent*.31f,.042f,.042f,rusty);
  tube([&](F f){return q+tangent*(f*.32f)-Y*(.11f*f+.174f*sinf(pi*f));},.011f,blackGrip,19,6);
  V o=q+tangent*.32f-Y*.267f;
  pipe(o+Y*.144f,o+Y*.223f,.082f,rusty,16);
  pipe2(o+Y*.129f,o+Y*.19f,.193f,.091f,copper,23);
  pipe(o-Y*.152f,o+Y*.142f,.094f,glow(C(8.714f,2.947f,.539f)),27);
  for(int k=0;k<8;k++){
   V a=o+circle(k*tau/8)*.118f;
   pipe(a-Y*.151f,a+Y*.143f,.0067f,blackGrip,6);
  }
  pipe(o-Y*.162f,o-Y*.138f,.129f,rusty,18);
  for(int i=-1;i<2;i++)ring(o+Y*(i*.08f),X*.122f,Z*.122f,.0044f,rusty,27,5);
  lamp(o,Y*.134f,C(1.661f,.592f,.129f),.143f,5.28f,false);
 }
}
void gate(){
 texel=0;
 // The pool's last depth marker stands in the strait like a tide gauge.
 F at=83.44f;
 for(int i:{-1,1}){
  V p={i*2.878f,0,at};
  box(p+Y*3.14f,{.811f,7.46f,.906f},ivoryTile);
  box(p+Y*.913f,{.892f,2.192f,.991f},lowerWall);
  box(p+Y*2.11f,{.914f,.208f,1.013f},ink);
  ceramics(p+V(-.367f,2.117f,-.511f),X,-Z,10);
  box(p+Y*2.548f,{1.044f,.226f,1.19f},limestone);
  box(p+Y*5.43f,{1.079f,.471f,1.172f},lowerWall);
  box(p+Y*5.716f,{1.113f,.103f,1.232f},limestone);
  for(int s:{-1,1}){
   V a=p+V(.432f*s,0,-.476f);
   pipe(a-Y*.61f,a+Y*7.313f,.027f,metal);
  }
  wallBulb(p+Y*2.923f-Z*.463f,-Z,i>0?.156f:1.292f);
  number(i<0?4:5,2,p+V(-.261f,1.277f,-.503f),X*.23f,Y*.39f,whitePaint);
 }
 arch({0,0,at},2.472f,2.441f,5.682f,.183f,.896f,ivoryTile,69);
 box({0,5.811f,at},{6.719f,.256f,1.112f},limestone);
 box({0,6.144f,at},{6.391f,.428f,.916f},lowerWall);
 box({0,6.448f,at},{6.641f,.38f,.951f},ink);
 pipe({0,5.354f,at-.67f},{0,5.354f,at-.413f},.412f,ink,58);
 clockFace({0,5.354f,at-.679f},-Z,.395f,4.112f);
 lifeRing({-2.871f,.58f,at-.636f},X,1.08f);
 // Two fragments at the edges mark the line of the baths we have left behind.
 for(int i:{-1,1}){
  box({i*3.418f,2.8f,76.653f},{.731f,7.8f,.841f},lowerWall);
  box({i*3.418f,4.73f,76.653f},{1.06f,.368f,1.17f},limestone);
 }
 stair({2.12f,0,88.634f},-.211f,true);
 stair(mooring::site,mooring::yaw,false);
 mooring::cleat();
 stair({1.294f,0,117.924f},-.237f,false);
 stair({.79f,0,142.21f},.172f,false);
 stair({.38f,0,173.22f},.131f,false);
 diving({-8.063f,0,99.197f},X);
 startingBlock({-3.715f,0,90.632f},4);
 startingBlock({-6.742f,0,90.632f},5);
 startingBlock({-9.787f,0,90.632f},6);
 mapLights();
}
namespace interface {
RTCScene scene=nullptr;
RTCGeometry geom=nullptr;
constexpr int nx=360,nz=406,stride=nx+1,count=stride*(nz+1);
V* vertices=nullptr;
F coordX(int x){
 F w=(x-nx/2)*.075f;
 F d=max(0.f,abs(w)-4.12f);
 return w+copysignf(.146f*d*d*d,w);
}
F coordZ(int j){
 F u=70.8f+j*.079f,d=max(0.f,u-95);
 return u+.225f*d*d*d;
}
void start(){
 if(scene)return;
 scene=rtcNewScene(rt::device);
 rtcSetSceneFlags(scene,RTC_SCENE_FLAG_DYNAMIC);
 rtcSetSceneBuildQuality(scene,RTC_BUILD_QUALITY_LOW);
 geom=rtcNewGeometry(rt::device,RTC_GEOMETRY_TYPE_TRIANGLE);
 rtcSetGeometryBuildQuality(geom,RTC_BUILD_QUALITY_REFIT);
 vertices=(V*)rtcSetNewGeometryBuffer(geom,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,sizeof(V),2*count);
 auto tri=(I3*)rtcSetNewGeometryBuffer(geom,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,sizeof(I3),4*nx*nz);
 for(int h=0;h<2;h++){
  for(int j=0;j<nz;j++)for(int i=0;i<nx;i++){
   U a=U(h*count+j*stride+i);
   *tri++=I3{a,a+stride,a+1};*tri++=I3{a+stride,a+stride+1,a+1};
  }
 }
 rtcAttachGeometry(scene,geom);
}
inline V gravityWave(V p,bool above){
 V wave=swell::sea(p,above);
 V d=p-ship.p;
 if(abs(d.x)<2.29f&&abs(d.z)<2.58f&&((above&&t>57.61f)||(!above&&t<55.2f))){
  // The short wakes travel on top of the long swell. Advect the front
  // and shear it by the local gradient so the crests do not turn into rings
  // drawn on a planar surface.
  V drift=swell::wide.sample(p);
  V q=p+V{.121f*drift.x+.54f*drift.y,0,.106f*drift.z-.43f*drift.y};
  q.z+=.0034f*noise(p.x*11.3f,p.z*15.7f);
  F gain=.63f+.49f*ss(.14f,.77f,noise(p.x*9.13f-t*.46f,p.z*7.65f));
  wave+=swell::disturbance(q)*gain;
 }
 if((p.z>88.3f&&p.z<90.5f)||(p.z>96.26f&&p.z<101.1f))wave+=mooring::wake(p,above);
 return wave;
}
void update(){
 start();
 for(int h=0;h<2;h++){
  for(int j=0;j<=nz;j++)for(int i=0;i<=nx;i++){
   V p={coordX(i),0,coordZ(j)};
   F y=gravityWave(p,h).y;
   p.y=h?highTide-y:y;
   vertices[h*count+j*stride+i]=p;
  }
 }
 rtcUpdateGeometryBuffer(geom,RTC_BUFFER_TYPE_VERTEX,0);
 rtcCommitGeometry(geom);
 rtcCommitScene(scene);
}
inline bool trace(V o,V d,F &dist,bool& high){
 RTCRayHit hit;
 hit.ray={o.x,o.y,o.z,.0011f,d.x,d.y,d.z,0,dist,0xffffffffu,0,0};
 hit.hit.geomID=RTC_INVALID_GEOMETRY_ID;
 rtcIntersect1(scene,&hit);
 if(hit.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;
 high=hit.hit.primID>=nx*nz*2;dist=hit.ray.tfar;
 return true;
}
}
}

