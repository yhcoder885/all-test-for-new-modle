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
// The dry rim is 0.5 mm thick. As the hull approaches at water level
// its outline can fall between samples. Integrate the moving silhouette
// and drops before temporal reprojection. Keep one extra pixel of coverage
// on the near plane so the defocused tiles cannot eat into the rim.
struct RimPixel{int k; C c; Sample center;};
void foldedEdge(){
 F active=stage==0?ss(2.052f,2.496f,t)*ss(5.824f,5.43f,t):
          stage==1?ss(27.72f,27.41f,t):ss(49.11f,50.4f,t);
 if(active<.001f||getenv("SINGLE_RAY"))return;
 vector<RimPixel> fine;
 V projected=eye.screen(ship.p+ship.b*.073f);
 if(projected.z<=.1f)return;
 F span=.299f*eye.fl/max(.25f,projected.z-.211f);
 int x0=max(1,int(projected.x-span)),x1=min(W-1,int(projected.x+span));
 int y0=max(1,int(projected.y-span)),y1=min(H-1,int(projected.y+span));
 for(int j=y0;j<y1;j++)for(int i=x0;i<x1;i++){
  int k=j*W+i;
  bool object=false,bg=false;
  F contrast=0.f,z=far;
  int layer=image[k].layer;
  F a=luma(exposed[k]);
  for(int off:{0,-1,1,-W,W,-1+W,1+W,-1-W,1-W}){
   auto &p=image[k+off];
   bool marked=p.layer>=3;
   if(marked){object=true;z=min(z,p.depth);}
   else bg=true;
   if(p.layer!=layer||p.layer==4)contrast=1.f;
   else contrast=max(contrast,abs(luma(exposed[k+off])-a)/(.02f+a));
  }
  if(!object||contrast<.127f)continue;
  F inv=1.f/sqrtf(1+(sq(i+.5f-W*.5f)+sq(j+.5f-H*.5f))/sq(eye.fl));
  F weight=active*ss(.0023f*W,.00051f*W,abs(lens::cocRadius(z*inv)));
  if(weight<.001f)continue;
  int hits=0;
  C sum;
  Sample center=image[k];
  for(int s=0;s<16;s++){
   F ox=(s+.5f)/16,oy=(((s*7+3)&15)+.5f)/16;
   V ray=eye.ray(i+ox+.103f*shutter::jitter.x,j+oy+.103f*shutter::jitter.y);
   Sample tap=stage==2?strait::shore(eye.pos,ray,1.f/eye.fl):shade(eye.pos,ray,1.f/eye.fl);
   auto mist=stage==2?air::Medium{{},1.f}:air::read(i,j,tap.depth);
   sum+=clip(tap.c*mist.T+mist.color,0.f,18.f);
   if(tap.layer>=3){hits++; if(center.layer<3)center=tap;}
  }
  if(hits==0&&layer<3)continue;
  if(!bg||hits<3||weight<.5f)center=image[k];
  fine.push_back({k,mix(exposed[k],sum*(1.f/16.f),weight),center});
 }
 for(auto& x:fine){exposed[x.k]=x.c;image[x.k]=x.center;}
 if(profile)fprintf(stderr,"  fine fold %zu\n",fine.size());
}
void refine(){
 if(stage!=2)foldedEdge();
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
 if(stage==2)foldedEdge();
 if(profile)fprintf(stderr,"  multisampling %.2f%%\n",100.*count/(W*H));
}
}

