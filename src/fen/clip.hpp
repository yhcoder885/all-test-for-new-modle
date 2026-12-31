#pragma once
#include "scar.hpp"
// Clip a hierarchy of rock microfacets against both the direct and reflected
// frusta. There is deliberately no small-triangle culling. Even a hairline gap
// in the rock can catch a line of daylight at the final upward camera angle.
struct Bounds{
 V lo=V(1e9f),hi=V(-1e9f);
 void grow(V p){
  lo.x=min(lo.x,p.x);lo.y=min(lo.y,p.y);lo.z=min(lo.z,p.z);
  hi.x=max(hi.x,p.x);hi.y=max(hi.y,p.y);hi.z=max(hi.z,p.z);
 }
 bool visible(bool reflect)const{
  V c=(lo+hi)*.5f,e=(hi-lo)*.5f;
  if(reflect)c.y=-c.y;
  V d=c-eye.o;
  auto plane=[&](V n){return dot(d,n)+abs(n.x)*e.x+abs(n.y)*e.y+abs(n.z)*e.z>=-.001f;};
  float h=(.5f*W+1.f)/eye.focal,k=(.5f*H+1.f)/eye.focal;
  return plane(eye.f)&&plane(eye.f*h+eye.r)&&plane(eye.f*h-eye.r)&&plane(eye.f*k+eye.u)&&plane(eye.f*k-eye.u);
 }
};
struct Pack {
 int first,end;
 Bounds area;
};
vector<Pack> patches;
void compileScar(){
 savingCliffs=true;
 cliffs.reserve(shot==4?2600000:1700000);
 carve();
 savingCliffs=false;
 int n=cliffs.size();
 for(int left=0;left<n;){
  int end=min(left+14,n);
  Pack q{left,end,{}};
  for(int i=left;i<end;i++){
   auto &v=cliffs[i];
   q.area.grow(v.p);q.area.grow(v.q);q.area.grow(v.r);
  }
  patches.push_back(q);
  left=end;
 }
}
void showScar(){
 if(cliffs.empty())compileScar();
 for(const auto &a:patches){
  bool direct=a.area.visible(false),water=reflections&&a.area.visible(true);
  if(!direct&&!water)continue;
  for(int i=a.first;i<a.end;i++){
   const auto& v=cliffs[i];
   if(direct)mainview.push({v.p,v.c},{v.q,v.c},{v.r,v.c},v.mat);
   if(water)mirror.push({v.p,v.c},{v.q,v.c},{v.r,v.c},v.mat);
  }
 }
}

