#pragma once
#include "raster.hpp"
// The rift is an eroded section through an overhead buttress, not a series of
// identical tubes. A common center line keeps its broken sidewalls continuous.
float crest(float z){
 return 3.6f+7.45f*sinf(z*.0361f-.91f)+4.3f*nf(z*.018f,97.42f)+3.39f*nf(z*.057f,37.03f);
}
float spanAt(float z,int sign){
 float a=10.4f+4.3f*sinf(z*.057f+sign*1.2f)+5.8f*nf(z*.027f,sign*17.38f);
 return max(3.3f,a+3.3f*nf(z*.097f,sign*139.71f));
}
struct Section {
 float x0,sill,width,north,drop,salt,scar;
 int sign;
 Section(float z,int side):sign(side){
  salt=side>0?115.4f:44.3f;
  x0=crest(z);
  sill=spanAt(z,side);
  width=45.f+6.42f*sinf(z*.027f+side*.95f)+6.4f*nf(z*.019f,salt);
  north=68.f+side*4.3f+9.2f*sinf(z*.028f+side*1.77f)+4.8f*nf(z*.05f,39.29f+salt);
  drop=13.4f+8.91f*nf(z*.024f,172.4f+salt);
  scar=2.f*nf(z*.086f,12.1f+salt)+1.63f*nf(z*.163f,82.4f+salt);
 }
 V point(float z,float u,float offset=0.f)const{
  float v=sat((u-.12f)/.88f),h=max(-.18f,u);
  float angle=.5f*PI*v;
  float bx=cosf(angle),by=sinf(angle);
  float lip=1.f-bx;
  float strata=sm(.43f,.97f,u);
  float layer=nf(z*.038f+salt,by*4.1f)+.47f*nf(z*.091f,by*8.51f+salt);
  float cliff=6.9f*layer+scar*.48f+1.1f*nf(z*.38f,by*21.f+salt);
  float floor=width+3.38f*nf(by*8.47f,z*.071f+salt);
  float y=ler(-4.f,north,by)+min(h-.12f,0.f)*61.f;
  y+=1.61f*nf(z*.084f+salt,bx*7.41f)+.58f*nf(z*.37f,bx*14.33f+salt);
  float x=ler(floor,sill,lip);
  x+=cliff*(1.f-.6f*strata)+offset;
  float s=bx*62.f+by*48.f;
  float flint=.56f*nf(z*.63f,s*.51f+salt)+.29f*nf(z*1.39f,s*1.17f)+.144f*nf(z*3.34f,s*2.47f);
  float scarp=.98f*nf(z*.39f,y*.32f+salt)+.54f*nf(z*1.22f,y*.67f)+.25f*nf(z*2.64f,y*1.31f);
  return V(x0+sign*(x+flint*1.48f),y+scarp,z);
 }
 V rim(float z,float u)const{
  V a=point(z,1.f);
  float wall=1.35f*nf(z*.31f+u*.53f,salt+u*2.3f)+1.14f*nf(z*.74f+salt,u*7.42f);
  float scale=.25f+.9f*sm(0,.4f,u);
  wall+=.46f*nf(z*1.89f+u*.53f,salt+u*7.3f)+.21f*nf(z*3.74f+salt,u*12.42f);
  V b=a+V(sign*(u*2.45f+wall*scale),u*(drop+2.f*scar+.91f*wall),.26f*u*wall);
  return b;
 }
};
inline V cliffNormal(V a,V b,V c,int sign){
 V n=norm(b-a,c-a);
 return dot(n,V(-sign,-.72f,0))<0?-n:n;
}
V rockTint(V a,V b,V c,int side,float light,float seam){
 V n=cliffNormal(a,b,c,side);
 V l=unit(V(-side*.66f,.96f,.44f));
 float lambert=sat(dot(n,l));
 float lobe=max(0.f,-n.y);
 float wet=pow4(sat(dot(n,unit(l+unit(V(0.f,2.f,23.f)-a)))));
 V base=V(.093f,.103f,.097f);
 float k=(.067f+lambert*light*.42f+.041f*(1-lobe))*(1-seam*.32f);
 return base*k+V(.11f,.138f,.129f)*(sq(wet)*light);
}
void trunc(V top,V end,float w,float depth,int m,uint seed){
 R r(seed);
 float n=r.f(.117f,.56f);
 V prev[9]={};
 int side=m==STNR?1:-1;
 for(int j=0;j<=11;j++){
  float k=j/11.f;
  V o=ler(top,end,k)+V(.31f*w*sinf(k*4.51f),0,depth*.23f*cosf(k*7.1f));
  float radius=.22f+powf(1-k,n);
  V a;
  for(int i=0;i<=8;i++){
   float t=TAU*i/8.f;
   float q=radius*(1+.59f*nf(o.y*.46f,3.19f*i)+.24f*nf(o.y*1.37f,i*2.31f));
   V b=o+V(w*q*cosf(t),0,depth*q*sinf(t));
   if(i&&j){
    V tint=rockTint(prev[i-1],prev[i],b,side,.42f,.83f);
    panel(prev[i-1],prev[i],b,a,tint*.67f,m);
   }
   if(i)prev[i-1]=a;
   a=b;
  }
  prev[8]=a;
 }
}
void carve(){
 for(int side:{-1,1}){
  int m=side>0?STNR:STNL;
  int rows=shot==4?226:109;
  int cap=shot==4?61:28;
  V prev[380];
  int last=shot==4?1440:962;
  for(int i=0;i<=last;i++){
   float v=i/float(last);
   float z=21.f+v*146.f+231.f*pow4(v);
   Section shell(z,side);
   V a;
   for(int j=0;j<=rows+cap;j++){
    float u=j<=rows?1.f-powf(1.f-j/float(rows),1.42f):1.f+.16f*(j-rows)/cap;
    V b=j<=rows?shell.point(z,u):shell.rim(z,(j-rows)/float(cap));
    if(j&&i>0){
     float sun=sm(.62f,1.11f,u);
     float l=.17f+sun*1.27f;
     float seam=.34f+.27f*nf(z*.176f,u*9.8f)+(j==rows?1:0);
     V tint=rockTint(prev[j-1],prev[j],b,side,l,seam);
     V mid=rockTint(a,b,prev[j-1],side,l,seam);
     tri({prev[j-1],tint},{prev[j],tint},{b,tint},m);
     tri({a,mid},{b,mid},{prev[j-1],mid},m);
    }
    if(j)prev[j-1]=a;
    a=b;
   }
   prev[rows+cap]=a;
     }
  for(int j=0;j<481;j++){
   R r(j+side*138127);
   float z=r.f(28.f,293.f);
   float p=r();
   Section shell(z,side);
   float u=r.f(.53f,.99f);
   if(j%3==0)u=r.f(.934f,1.f);
   V a=shell.point(z,u)+up*.85f;
   float h=p>.92f?r.f(4.f,11.f):r.f(.4f,4.9f);
   V end=a-up*h+V(-.061f*h*side,0,-.018f*h);
   float w=r.f(.77f,2.14f);
   trunc(a,end,w,r.f(.91f,2.54f),m,j*73893u);
   for(int k=0;k<6;k++){
    V st=a+V(r.s()*w,-r()*h*.34f,r.s()*.85f);
    V to=st-up*(h*r.f(.54f,1.58f));
    trunc(st,to,r.f(.13f,.661f),r.f(.29f,.67f),m,j*97119u+k);
   }
  }
  // Broken corrosion along two mineral seams. These steer the eye toward the
  // opening without giving the roof a regular or familiar scale.
  for(int j=0;j<2;j++){
   V prevA,prevB;
   for(int i=-25;i<455;i++){
    float z=i*.86f;
    Section s(z,side);
    float u=.54f+.26f*j+.021f*nf(z*.022f,93.2f+j*127.3f);
    V p=s.point(z,u)-V(1.24f*side,.82f,0);
    V q=s.point(z,u+.009f)+up*.163f;
    if(i>-25)panel(prevA,prevB,q,p,V(.021f,.026f,.025f),m);
    prevA=p;prevB=q;
   }
  }
 }
}

