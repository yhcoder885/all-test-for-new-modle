#pragma once
#include "mist.h"
#include "ebb.h"
namespace film::coverage {
// Adaptive three-point aperture for wires, hot reflected highlights and
// silhouettes at different depths. The base ray and the two additional
// lens rays describe a triangle with its centroid near the pixel centre.
Img<F> levels,weight;
struct Tap{
 F low,high,near,deep;
 void include(F v,F z){
  low=min(low,v);high=max(high,v);
  near=min(near,z);deep=max(deep,z);
 }
};
void refine(){
 F strength=stage==0?ss(6.31f,7.71f,t):stage==1?ss(28.37f,29.79f,t):1.f;
 if(strength<.001f||getenv("SINGLE_RAY"))return;
 levels.resize(W,H);weight.resize(W,H);
 for(int k=0;k<W*H;k++)levels[k]=luma(exposed[k]);
 int count=0;
 for(int j=1;j<H-1;j++)for(int i=1;i<W-1;i++){
  int k=j*W+i;
  F a=levels[k],z=image[k].depth;
  Tap cell={a,a,z,z};
  for(int offset:{-W,W,-1,1})cell.include(levels[k+offset],image[k+offset].depth);
  F interval=(cell.high-cell.low)/(.024f+cell.high);
  F split=ss(.018f,.171f,(cell.deep-cell.near)/(.041f+cell.near));
  F sample=max(ss(.341f,.814f,interval),split*ss(.107f,.44f,interval));
  if(sample<.036f){weight[k]=0;continue;}
  F inv=1.f/sqrtf(1+(sq(i+.5f-W*.5f)+sq(j+.5f-H*.5f))/sq(eye.fl));
  F radius=abs(lens::cocRadius(z*inv));
  F focus=ss(.0037f*W,.00091f*W,radius);
  weight[k]=strength*focus*ss(.036f,.98f,sample);
 }
 V seed=shutter::jitter;
 V one={-.5f*seed.x-.8660254f*seed.y,-.5f*seed.y+.8660254f*seed.x,0};
 V two=-seed-one;
 if(length2(seed)<.002f){one={-.266f,.293f,0};two=-one;}
 F r=.371f/(.0001f+length(one));
 one*=r;two*=r;
 for(int j=1;j<H-1;j++)for(int i=1;i<W-1;i++){
  int k=i+j*W;
  F w=weight[k];
  if(w<.002f)continue;
  count++;
  C sum;
  for(V v:{one,two}){
   V ray=eye.ray(i+.5f+v.x,j+.5f+v.y);
   Sample tap=stage==2?strait::shore(eye.pos,ray,1/eye.fl):shade(eye.pos,ray,1/eye.fl);
   auto a=stage==2?air::Medium{{},1.f}:air::read(i,j,tap.depth);
   sum+=clip(tap.c*a.T+a.color,0.f,18.f);
  }
  exposed[k]=mix(exposed[k],sum*.5f,.66666f*w);
 }
 if(profile)fprintf(stderr,"  multisampling %.2f%%\n",100.*count/(W*H));
}
}

