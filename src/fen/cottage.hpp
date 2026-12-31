#pragma once
#include "raster.hpp"
// The Baltic timber cottage has a deep porch. Its windows are assembled in
// layers so the frame, unlit curtain, sill and light separate from an angle.
void cottage(){
 #include "../shared/house.inc"
 // Wind-bent service spur, two looping wires, ceramic stand-off insulators.
 V prev;
 for(int j=0;j<3;j++){
  V foot(-3.23f+j*4.34f,0,33.86f+j*10.24f);
  foot.y=ground(foot.x,foot.z);
  V top=foot+V(-.41f-.18f*sinf(j),5.53f+.26f*nf(j,103),.09f);
  if(j==2)top=facade-x*3.28f+up*3.08f;
  if(j<2){
   roundBar(foot-up*.19f,top,.124f,.069f,V(.026f,.028f,.023f),POST,9,.0f,.0f,.12f);
   box(top-up*.33f,x*.947f,up*.052f,z*.041f,sill,CLAP);
   for(int k:{-1,1})beam(top-up*.81f,top+x*(.524f*k)-up*.33f,.015f,dark);
   if(!j){
    box(top-up*1.18f-z*.163f,x*.089f,up*.146f,z*.072f,V(.119f,.134f,.137f),CLAP);
    beam(top-up*1.18f-z*.196f,top-up*.321f-z*.146f,.019f,tile);
   }
  }
  for(int sign:{-1,1}){
   V d=x*(.743f*sign)-up*.19f;
   roundBar(top+d-up*.079f,top+d+up*.062f,.054f,.038f,V(.169f,.177f,.163f),POST,5);
   if(j){
    V last;
    for(int k=0;k<=29;k++){
     float u=float(k)/29;
     V mid=ler(prev,top,u)+d+V(-.37f+.087f*sinf(T*2.2f),-.59f-.053f*sinf(T*3.1f+sign),0)*4.f*u*(1-u);
     if(k)roundBar(last,mid,.012f,.012f,V(.006f),LINE,3);
     last=mid;
    }
   }
  }
  prev=top;
 }
}
