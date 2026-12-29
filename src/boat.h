#pragma once
#include "walk.h"
#include "geo.h"
#include "swell.h"
namespace film{
const Knot voyage[]={
 {-1,{.224f,0,.11f}},{0,{.215f,0,.361f}},{2.55f,{.167f,0,1.073f}},{4.65f,{-.23f,0,2.18f}},
 {6.41f,{-.512f,0,3.152f}},{8.23f,{-.961f,0,3.877f}},{14.f,{-1.21f,0,7.86f}},
 {20,{1.192f,0,18.632f}},{24.6f,{.683f,0,27.59f}},{27.32f,{.255f,0,29.59f}},
 {30.25f,{.016f,0,31.384f}},{34.f,{-1.511f,0,32.87f}},{43,{-.69f,0,47.f}},
 {45,{1.325f,0,76.81f}},{49,{-.215f,0,78.62f}},{53,{-.46f,0,80.33f}},{55,{-.28f,.174f,81.83f}},{60,{.083f,2.52f,84.92f}}};
V vessel(F s){
 V p=spline(s,voyage);
 p.x+=.033f*sinf(s*1.15f)+.015f*sinf(s*2.72f);
 return p;
}
void paperShip(F s){
 V p=vessel(s);
 bool first=s<15;
 V wave=swell::lower(p,true);
 F lift=ss(53,56,s);
 p.y+=.004f+wave.y*(1-lift);
 F turnAngle=.44f+.46f*sinf(.9f*s+.37f)+.077f*sinf(2.34f*s);
 V up=norm(V{-wave.x*.64f+.055f*sinf(s*2.3f),1,-wave.z*.64f+.044f*cosf(2.8f*s)});
 V q=norm(cross(circle(turnAngle),up)),a=cross(up,q);
 F scale=s<23?1.f:1.31f;
 auto corner=[&](F x,F y,F z){return p+scale*(a*x+up*y+q*z);};
 Mat side(Kind::paper,C(.98f,.218f,.013f),.61f);
 Mat inner(Kind::paper,C(1.21f,.635f,.133f),.7f);
 V bow=corner(.186f,.087f,0),stern=corner(-.186f,.089f,0),tip=corner(.004f,.149f,.002f);
 for(int i:{-1,1}){
  V footL=corner(-.117f,-.013f,.031f*i),footR=corner(.117f,-.013f,.031f*i);
  V mid=corner(.0f,.053f,.065f*i);
  triangle(footL,mid,stern,side.tint(.86f));
  triangle(mid,footR,bow,side.tint(1.11f));
  triangle(footR,mid,footL,side);
  V va=corner(-.106f,.026f,.013f*i),vb=corner(.103f,.023f,.014f*i);
  triangle(va,tip,vb,i==1?inner:inner.tint(.91f));
  triangle(va,footL,vb,side);triangle(footL,footR,vb,side);
  triangle(footL,va,stern,inner);triangle(footR,bow,vb,inner);
  pipe(stern,mid,.00066f,inner,6);
  pipe(bow,mid,.00066f,inner,6);
  pipe(footR,bow,.00043f,side.tint(.56f),6);
 }
 for(int i:{-1,1}){
  V f=i>0?bow:stern;
  V l=corner(i*.105f,.023f,-.014f),r=corner(i*.105f,.026f,.014f);
  triangle(f,l,r,inner.tint(.636f));
  triangle(l,r,tip,side);
 }
 if(first||s>24)for(int i=0;i<8;i++){
  F age=i*.16f+.085f;auto q=vessel(s-age);
  swell::circles(q.x,q.z,t-age,.084f*(1-lift));
 }
}
void animate(){
 rt::detach();swell::rings.clear();
 if(t<11 || (t>23 && t<35.f) || t>44.9f)paperShip(t);
 swell::circles(-.122f,.859f,1.633f,1.05f);
 swell::circles(-.116f,.855f,1.772f,.291f);
 swell::circles(.693f,3.29f,4.94f,.871f);
 swell::circles(-.583f,30.82f,28.42f,.79f);
 rt::update();
}
}
