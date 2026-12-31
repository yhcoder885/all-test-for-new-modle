#pragma once
#include "raster.hpp"

void terrain(){
 // The stream is rasterized first, dry hummocks cover it.
 float xs[]={-96,-32,-12,-4,0,4,12,32,96};
 for(int z=-12;z<128;z+=4){
  for(int j=0;j<8;j++){
   panel(V(xs[j],0,z),V(xs[j+1],0,z),V(xs[j+1],0,z+4),V(xs[j],0,z+4),V(.1f),WATER);
  }
 }
 A prev[1001];
 constexpr int nx=440;
 auto warp=[](float x)->float{return x*(.104f+.000005f*x*x);};
 for(int i=-60;i<=317;i++){
  float z=eye.o.z+warp(i);
  A a,b;
  for(int j=0;j<=nx;j++){
   float x=warp(j-nx/2);
   float y=ground(x,z);
   float g=fb(.85f*x,z*.85f)*.38f+1.f;
   V color=ler(V(.027f,.031f,.021f),V(.054f,.092f,.039f),sm(-.08f,.38f,y))*g;
   color*=.78f+.23f*nf(x*.29f,z*.32f);
   A c(V(x,y,z),color);
   if(i>-60&&j)face(a,b,prev[j],c,EARTH);
   a=c;b=prev[j];prev[j]=c;
  }
 }
}
void boardwalk(){
 const V wood(.074f,.065f,.046f),dark(.042f,.035f,.026f);
 for(int i=-50;i<274;i++){
  float z=i*.183f;
  R r(i+502);
  float x=pathX(z),y=deck(z)+r.s()*.004f;
  V d=unit(V(pathX(z+.1f)-pathX(z-.1f),deck(z+.1f)-deck(z-.1f),.2f));
  V side=norm(up,d);
  V o(x,y,z);
  float halfw=.508f+r.s()*.016f;
  float halfd=ler(.079f,.087f,r())*sqrtf(1.f+sq(d.x));
  float ty=r.f(-.012f,.012f);
  float off=r.s()*.011f;
  float mult=r.f(.73f,1.24f);
  V e=(side+up*ty)*halfw;
  V a=o+d*halfd+side*off;
  V b=o-d*halfd-side*off;
  V tint=wood*mult;
  panel(a-e,a+e,b+e,b-e,tint,TIMBER);
  panel(b-e,b+e,b+e-up*.055f,b-e-up*.055f,dark*.56f,POST);
  for(int sign:{-1,1}){
   V edge=e*sign;
   panel(a+edge,b+edge,b+edge-up*.055f,a+edge-up*.055f,tint*.7f,POST);
   V start=o+edge*.753f+up*.001f;
   V dir=side*.0064f;
   panel(start-dir-d*.006f,start-dir+d*.006f,start+dir+d*.006f,start+dir-d*.006f,V(.024f,.026f,.023f),NAIL);
   box(o+side*(sign*.34f)-up*.108f,side*.054f,up*.055f,d*.146f,dark,POST);
   if((i+40)%11==0){
    float h=.045f+.055f*r();
    if(sign==1&&((i+40)%44==0))h=.32f+r()*.21f;
    V c=o+side*(sign*.572f);
    V top=c+up*h+side*(sign*r.f(-.036f,.06f));
    roundBar(c-up*.88f,top,.061f,.056f,dark,POST,9);
    for(int k=0;k<9;k++){
     float t=k*TAU/9,u=(k+1)*TAU/9;
     V cap=top;
     tri({cap,dark},{cap+V(cosf(t),0,sinf(t))*.058f,wood},{cap+V(cosf(u),0,sinf(u))*.058f,wood},POST);
    }
   }
  }
 }
}
