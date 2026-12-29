#pragma once
#include "film.h"

namespace house {
// A timber croft on the shoulder of the field. World axes are independent
// of the travelling camera. Offsets here are in metres from the front wall.
constexpr V origin={-1.14f,.486f,36.65f},E={.90631f,0,-.42262f},D={.42262f,0,.90631f};
constexpr F wall=3.26f,rise=2.36f,sx=2.29f,depth=5.176f;
V world(F x,F y,F z=0){return origin+E*x+up*y+D*z;}
void beam(V p,V q,F r,C c){twig(p,q,r,r,c,c);}
void solid(V p,V a,V b,C c){
 face(p,p+a,p+a+b,p+b,c*.82f,c*.91f,c,c*.947f);
}
void bar(V p,V a,V b,V c,C color){
 solid(p,a,b,color);
 solid(p+a,c,b,color*.68f);
 solid(p+b,a,c,color*1.33f);
}
F warm(F x,F y){
 return .94f*bell((x+.975f)*.845f)*bell((y-1.82f)*1.2f)
        +.42f*bell((x-1.13f)*1.65f)*bell((y-1.96f)*2);
}
C patina(F x,F y,F z,bool side,F seed){
 F u=side?z:x;
 F d=noise(u*2.76f,seed+.54f*y);
 F resin=noise(u*9.f,y*1.24f+22.46f);
 F stain=detail(u*5.6f,y*.921f+10.33f,3);
 F area=ss(.045f,1.79f,y);
 F roof=ss(.01f,.77f,wall-y+(side?0:rise*max(0.f,1-abs(x)/sx)));
 F streak=ss(.53f,.82f,stain+.14f*resin);
 F grain=(.51f+.32f*d+.18f*resin+.22f*stain-.23f*streak)*(.51f+.49f*area)*(.39f+.61f*roof);
 C wood=side?C(39,44,45):C(57,48,41);
 F spill=side?.58f*bell((z-1.68f)*1.34f)*bell((y-1.79f)*1.12f):warm(x,y);
 return wood*grain+C(98,47,10)*spill*(.74f+.26f*grain);
}
void walls(){
 Rng r{983685};
 for(int side=0;side<2;side++){
  F height=side?wall:wall+rise;
  for(F y=0;y<height-.001f;){
   F h=min(height-y,.127f+.062f*r());
   F grain=.77f+.34f*r(),seed=r()*41;
   F left=side?0.f:-sx,right=side?depth:sx;
   V normal=side?E:-D;
   V prev0,prev1; C c0,c1;
   for(int j=0;j<=95;j++){
    F u=mix(left,right,j/95.f);
    F x=side?sx:u,z=side?u:0;
    F cut=side?wall:(wall+rise*(1.f-abs(x)/sx));
    F y1=min(cut,y+h+.008f);
    F y0=min(y,cut);
    V low=world(x,y0,z)+normal*(.017f+.008f*noise(u*7,seed));
    V high=world(x,y1,z)+normal*.004f;
    C dye=patina(x,y,z,side,seed)*grain;
    C a=dye*.92f,b=dye*.584f;
    if(j&&y0<cut){
     face(prev0,low,high,prev1,c0,a,b,c1);
     twig(prev0+normal*.012f,low+normal*.012f,.0085f,.0085f,c0*1.58f,a*1.48f);
    }
    prev0=low;prev1=high;c0=a;c1=b;
   }
   y+=h;
  }
 }
 for(int j:{-1,1}){
  V base=world(j*sx-.061f,.104f,-.082f);
  bar(base,E*.122f,up*(wall-.065f),D*.14f,C(53,44,36));
  beam(base+E*.037f,base+E*.037f+up*wall,.008f,{113,96,75});
 }
}
void roof(){
 Rng r{350742};
 for(int sign:{-1,1}){
  V toe=world((sx+.389f)*sign,wall-.397f,-.495f),peak=world(0,wall+rise,-.495f);
  V across=peak-toe;
  V along=D*(depth+.968f);
  V n=V(sign*E.x,.968f,sign*E.z).norm();
  solid(toe,along,across,C(19,24,24));
  // Overlap each course and introduce slight shifts in the wet slate.
  for(int i=0;i<23;i++){
   F v=i/23.f,w=(i+1)/23.f;
   F row=.81f+.24f*r();
   for(F a=0;a<1;){
    F b=min(1.f,a+.041f+.032f*r());
    V p=toe+along*a+across*v+n*(.024f+.014f*r());
    V q=toe+along*b+across*v+n*(.025f+.014f*r());
    V t=toe+along*b+across*w+n*.015f;
    V u=toe+along*a+across*w+n*.015f;
    F light=row*(.61f+.36f*r()+.38f*noise(6*a,2*v));
    C slate=C(42,51,57)*light;
    face(p,q,t,u,slate,slate*.92f,slate*.6f,slate*.72f);
    beam(p+n*.009f,q+n*.009f,.0126f,slate*1.42f);
    if(r()>.71f)beam(u+n*.009f,p+n*.009f,.009f,slate*1.61f);
    a=b;
   }
  }
  // Dark fascia, a projecting verge board and a bright wet cap.
  V f=toe-D*.046f,top=peak-D*.046f;
  beam(f-up*.072f,top-up*.072f,.123f,{18,22,21});
  bar(f-D*.044f-up*.066f,across,up*.135f,D*.069f,{59,46,39});
  beam(f-D*.063f+up*.071f,top-D*.063f+up*.071f,.022f,{104,108,103});
  V edge=toe+E*(sign*.044f);
  beam(edge-up*.093f,edge-up*.093f+along,.094f,{16,20,20});
  beam(edge+E*(sign*.068f),edge+E*(sign*.068f)+along,.052f,{38,43,45});
  beam(edge+E*(sign*.115f),edge+E*(sign*.115f)+along,.011f,{106,123,127});
  for(int i=0;i<13;i++){
   V t=edge+along*((i+.5f)/13);
   beam(t-E*(sign*.33f)+up*.092f,t-up*.145f,.043f,{32,26,22});
  }
 }
 V ridge=world(0,wall+rise+.064f,-.52f);
 beam(ridge,ridge+D*(depth+1.01f),.079f,{56,61,65});
 beam(ridge+up*.057f,ridge+up*.057f+D*(depth+1.01f),.018f,{135,146,146});
 // Flashing, bonded brick and a rain cap.
 V chimney=world(.99f,3.825f,3.23f);
 for(int i=0;i<17;i++){
  V p=chimney+up*(.101f*i);
  F a=.244f+r.s()*.05f;
  for(int j=0;j<2;j++){
   F x=j?a:0,b=j?.441f-a:a;
   solid(p+E*x,E*b,up*.104f,C(74,56,46)*(.54f+.36f*r()));
   solid(p+E*.44f+D*x,D*b,up*.105f,C(44,42,38)*(.73f+.36f*r()));
  }
  beam(p-D*.007f,p-D*.007f+E*.444f,.007f,{21,24,26});
 }
 V cap=chimney+up*1.744f-E*.073f-D*.058f;
 bar(cap,E*.586f,up*.134f,D*.555f,{53,55,55});
 beam(cap+up*.127f,cap+up*.127f+E*.583f,.015f,{117,125,121});
 for(F x:{.081f,.474f}){
  beam(cap+E*x+up*.109f,cap+E*x+up*.261f,.039f,{25,25,25});
  beam(cap+E*x+D*.48f+up*.112f,cap+E*x+D*.48f+up*.261f,.029f,{23,25,26});
 }
 bar(cap+up*.24f-D*.068f,E*.61f,up*.046f,D*.576f,{36,40,40});
 // Downpipe under the far eave.
 V pipe=world(sx+.123f,2.62f,4.77f);
 beam(pipe,pipe-up*2.581f,.049f,{26,28,26});
 beam(pipe,pipe+up*.21f+E*.225f,.053f,{24,25,25});
 beam(pipe+E*.047f,pipe+E*.047f-up*2.58f,.008f,{97,100,98});
}
// Window light is sampled on the actual glass. Behind it are two imperfect
// sheets of linen, a lamp and their own cast shadow down at the sill.
C insideWindow(F x,F y,int style){
 F thread=.61f+.29f*noise(x*48+16.3f,y*2.3f)+.2f*noise(x*12,y*1.12f);
 F lamp=.913f*bell((x-.17f)*2.f)*bell((y+.119f)*2.14f)+.56f*bell((x-.31f)*7.41f)*bell((y-.034f)*9.71f);
 F sway=.069f*sinf(y*4.3f+.39f)+.031f*noise(y*7,2);
 F linen=ss(-.41f,-.58f,x+.16f*y+sway)+ss(.54f,.728f,x-.21f*y-.48f*sway);
 F scatter=1.f-.64f*sat(linen)*thread;
 F grime=(.924f+.112f*noise(x*29.f,y*7.3f))*(.86f+.18f*noise(x*4.1f,y*4.1f));
 F sill=ss(-.968f,-.543f,y+.056f*noise(x*8,1));
 F lower=.6f+.4f*sill;
 if(style==0){
  C body=C(428,207,49)*(.8f+.31f*thread+.15f*y);
  C source=C(996,649,343)*lamp;
  return (body+source)*scatter*grime*lower;
 }
 if(style==1)return (C(245,119,42)+C(169,81,18)*lamp)*(thread*grime*lower);
 if(style==2)return C(38,37,32)*grime+C(53,47,38)*(ss(.12f,.94f,y)*thread);
 if(style==3)return (C(349,164,49)+C(265,137,44)*lamp)*scatter*grime*lower;
 return C(38,41,44)*(1+.28f*y)*grime;
}
void window(V o,V right,V normal,F w,F h,int style){
 V a=right*w,b=up*h;
 V f=o+normal*.022f;
 solid(f-a*1.086f-b*1.095f,a*2.172f,b*2.19f,{26,22,19});
 f+=normal*.041f;
 int nx=style==0?74:34,ny=style==0?66:34;
 Node prev[2][76];
 for(int j=0;j<=ny;j++)for(int i=0;i<=nx;i++){
  F u=2.f*i/nx-1,v=2.f*j/ny-1;
  Node *p=&prev[j&1][i],*q=&prev[1-(j&1)][i];
  *p=nd(f+a*u+b*v,insideWindow(u,v,style));
  if(i&&j)quad(q[-1],*q,*p,p[-1]);
 }
 f+=normal*.037f;
 C frame=style==0?C(71,43,25):C(47,37,27);
 for(F s:{-1.f,1.f}){
  beam(f+a*s-b,f+a*s+b,.049f,frame*.63f);
  beam(f+a*s-b+normal*.031f,f+a*s+b+normal*.031f,.024f,frame*1.38f);
  beam(f-b*s-a,f-b*s+a,.043f,frame);
 }
 beam(f-a+b+up*.041f,f+a+b+up*.041f,.038f,frame*.77f);
 beam(f-a-b-up*.03f,f+a-b-up*.03f,.046f,frame*.6f);
 beam(f-a*1.174f-b+normal*.034f,f+a*1.174f-b+normal*.034f,.048f,frame);
 beam(f-a*1.14f-b+normal*.071f+up*.029f,f+a*1.14f-b+normal*.071f+up*.029f,.016f,frame*2.6f);
 if(style!=1)beam(f-b,f+b,style==0?.037f:.024f,frame*.62f);
 if(style!=2&&style!=4)beam(f-a+b*.116f,f+a+b*.116f,.021f,frame*.8f);
 if(style==0)for(F k:{-.5f,.5f})beam(f+a*k-b,f+a*k+b,.012f,frame);
}
void entrance(){
 V door=world(.543f,.145f,-.11f);
 bar(door,E*1.094f,up*2.414f,D*.069f,{25,27,24});
 for(int j=0;j<8;j++){
  solid(door+E*(.136f*j)-D*.012f,E*.129f,up*2.383f,C(52,39,25)*(.55f+.36f*noise(j*3,8)));
 }
 window(door+E*.547f+up*1.81f-D*.048f,E,-D,.328f,.316f,1);
 for(F x:{-.064f,1.142f}){
  V frame=door+E*x-D*.09f;
  beam(frame,frame+up*2.512f,.068f,{53,42,29});
 }
 dot(cam.screen(door+E*.966f+up*1.103f-D*.121f),2.12f,{125,83,38});
 for(int j=0;j<3;j++){
  V p=door+D*(-.64f+.172f*j)-E*.194f+up*(-.296f+.122f*j);
  bar(p,E*1.492f,up*.11f,D*.228f,{39,34,28});
 }
 // A shallow lean-to offers a small dry patch above the threshold.
 V p=world(.264f,2.487f,-1.08f);
 bar(p,E*1.682f,up*.096f,D*.97f+up*.298f,{45,40,34});
 V cap=p+up*.113f;
 solid(cap,E*1.682f,D*1.136f+up*.347f,{49,57,58});
 beam(cap,cap+E*1.688f,.015f,{110,114,111});
 for(F x:{.101f,1.58f}){
  V q=p+E*x;
  beam(q,q+D*.941f-up*.447f,.039f,{37,33,28});
 }
}
void fence(){
 Rng r{344734};
 for(int side:{-1,1}){
  V prev;
  for(int j=0;j<10;j++){
   F x=(side<0?3.61f:3.9f)+j*2.146f+.18f*r.s();
   F z=-1.735f-.355f*x+r.s()*.28f;
   V p=world(side*x,-.123f,z);
   F base=ground(p.x,p.z);p.y=base-.035f;
   V top=p+V{.21f*r.s(),1.24f+.2f*r.s(),.19f*r.s()};
   C wood=C(51,46,37)*(.66f+.26f*r());
   twig(p,top,.082f,.051f,wood*.52f,wood);
   beam(p-D*.064f,top-D*.048f,.018f,wood*1.41f);
   beam(top-E*.04f,top+E*.04f,.024f,wood*1.63f);
   if(j){
    for(F h:{.217f,.644f}){
     V a=prev-up*h,b=top-up*h;
     if(j<4&&h<.5f&&(side<0||j>1)){
      beam(a,b,.036f,wood);
      beam(a+up*.026f,b+up*.026f,.014f,wood*1.74f);
     }else{
      V m=mix(a,b,.5f)-up*(.079f+.087f*r());
      beam(a,m,.012f,wood*.72f);beam(m,b,.013f,wood*.74f);
     }
    }
   }
   prev=top;
  }
 }
}
void geometry(){
 if(T<5.81f)return;
 walls();roof();entrance();
 window(world(-.924f,1.818f,-.061f),E,-D,.796f,.74f,0);
 window(world(.018f,4.03f,-.068f),E,-D,.333f,.382f,2);
 window(world(sx+.108f,1.837f,1.742f),D,E,.543f,.609f,3);
 window(world(sx+.108f,1.798f,3.954f),D,E,.445f,.548f,4);
 fence();
}
void glow(F opening){
 if(T<6.13f)return;
 // Water in the air just in front of the lights occludes the wall behind
 // but does not float over blades passing close to the camera.
 for(int n=0;n<3;n++){
  V p=cam.screen(n==0?world(-.826f,1.739f,-.277f):(n==1?world(1.09f,1.941f,-.252f):world(sx+.205f,1.841f,1.73f)));
  if(!inside(p,280.f))continue;
  F width=cam.focal/p.z*(n==0?.81f:.56f);
  F k=(n==0?.936f:(n==1?.31f:.48f))*ss(8.62f,10.43f,T)*(.17f+.83f*opening);
  F l=width*7.f;
  for(int j=max(0,int(p.y-l));j<min(H,int(p.y+l));j++)for(int i=max(0,int(p.x-l));i<min(W,int(p.x+l));i++){
   int idx=j*W+i;
   F depth=field[idx].z;
   F mask=.16f+.84f*ss(.38f,.862f,depth/p.z);
   F u=(i-p.x)/width,v=(j-p.y)/width;
   F s=sq(u)+sq(v);
   F falloff=.52f*expf(-s*.58f)+.164f*expf(-s*.122f)+.036f*expf(-s*.048f);
   F plume=.86f+.29f*noise(u*.713f-T*1.74f,v*1.23f+T*.71f);
   result[idx]+=C(89,42,8)*(k*mask*falloff*plume);
  }
 }
}
}
