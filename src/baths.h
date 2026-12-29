#pragma once
#include "illumination.h"
namespace film {
using K=Kind;
const Mat
 limestone(K::plaster,{.54f,.529f,.471f},.69f),
 lowerWall(K::ceramic,{.206f,.433f,.394f},.307f),
 ivoryTile(K::ceramic,{.567f,.591f,.52f},.239f),
 poolTile(K::ceramic,{.213f,.468f,.553f},.196f),
 ink(K::ceramic,{.023f,.109f,.131f},.188f),
 slab(K::concrete,{.33f,.324f,.294f},.66f),
 metal(K::chrome,{.69f,.72f,.716f},.151f),
 copper(K::bronze,{.436f,.224f,.086f},.37f),
 redPaint(K::enamel,{.519f,.066f,.021f},.29f),
 whitePaint(K::enamel,{.641f,.645f,.535f},.238f),
 blackGrip(K::rubber,{.014f,.019f,.018f},.867f),
 rusty(K::iron,{.135f,.098f,.075f},.54f),
 wood(K::wood,{.34f,.194f,.089f},.54f),
 grayPaint(K::enamel,{.184f,.305f,.288f},.42f),
 gold(K::brass,{.641f,.447f,.244f},.269f),
 blackPaint(K::enamel,{.018f,.021f,.022f},.47f);
inline Mat glow(C c){return {K::light,c,.17f};}
void digit(int d,V p,V w,V h,Mat mat){
 static const unsigned char lit[]={0x3f,0x06,0x5b,0x4f,0x66,0x6d,0x7d,0x07,0x7f,0x6f};
 auto set=[&](int i){return (lit[d%10]>>i)&1;};
 auto s=[&](F x,F y,F a,F b){plane(p+w*x+h*y,w*a,h*b,mat,false);};
 if(set(0))s(.084f,.892f,.832f,.107f);
 if(set(6))s(.084f,.444f,.832f,.114f);
 if(set(3))s(.084f,0,.832f,.107f);
 if(set(5))s(0,.489f,.178f,.465f);
 if(set(4))s(0,.048f,.178f,.465f);
 if(set(1))s(.822f,.489f,.178f,.465f);
 if(set(2))s(.822f,.048f,.178f,.465f);
}
void number(int n,int count,V p,V w,V h,Mat m){
 for(int i=0,k=1;i<count;i++,k*=10)digit(n/k,p+w*(1.28f*(count-i-1)),w,h,m);
}
void fluorescent(V p,V along,F len,F power,C col){
 V side=cross(along,Y);
 obox(p+Y*.043f,side*.105f,Y*.036f,along*(len*.56f),rusty,false);
 for(int i:{-1,1}){
  V a=p+side*(i*.05f);
  pipe(a-along*(.5f*len),a+along*(.5f*len),.021f,power>.01f?glow(col*(6.67f*power)):whitePaint.tint(.72f),10);
  obox(p+along*(i*.52f*len),side*.096f,Y*.049f,along*.038f,whitePaint.tint(.59f),false);
 }
 if(power>.01f)lamp(p-Y*.078f,along*(.465f*len),col*(power*.8f),.18f);
}
void wallBulb(V p,V front,F strength){
 pipe(p,p+front*.046f,.132f,rusty);
 pipe(p+front*.045f,p+front*.067f,.116f,copper);
 V q=p+front*.074f;V a=norm(cross(Y,front));
 oval(q,a*.097f,Y*.097f,front*.073f,glow(C(11.8f,5.57f,1.17f)*strength),20,12);
 for(int j=-1;j<=1;j++){
  F y=j*.048f;F s=sqrtf(1-sq(y/.112f));
  tube([&](F t){return q+a*(s*.117f*cosf(t*pi))+Y*y+front*(s*.09f*sinf(t*pi));},.0039f,rusty,12,5);
 }
 ring(q,a*.118f,Y*.118f,.006f,copper);
 lamp(p+front*.169f,Y*.047f,C(1,.423f,.127f)*strength,.192f,6.85f,false);
}
void clockFace(V p,V axis,F radius,F hour=5.8f){
 V a=cross(axis,Y);
 pipe(p-axis*.071f,p,radius,blackGrip,65);
 pipe(p,p+axis*.015f,.95f*radius,whitePaint,60);
 ring(p+axis*.016f,a*(.96f*radius),Y*(.96f*radius),.024f,metal);
 p+=axis*.02f;
 auto at=[&](F angle){return a*sinf(angle)+Y*cosf(angle);};
 for(int i=0;i<60;i++)beam(p+at(i*tau/60)*(radius*.864f),p+at(i*tau/60)*(radius*(i%5?.833f:.726f)),
   (i%5?.01f:.046f)*radius,.003f,blackPaint,axis);
 beam(p,p+at(tau*hour/12)*(.565f*radius),.036f,.003f,blackPaint,axis);
 beam(p+axis*.003f,p+at(tau*frac(hour))*(.831f*radius)+axis*.003f,.023f,.003f,blackPaint,axis);
 pipe(p,p+axis*.022f,radius*.088f,copper);
}
void vents(V p,V along,V inward,V up,F w,Mat m){
 for(int j=0;j<5;j++){
  V a=p+up*(.022f*j);
  obox(a,along*w,up*.0061f,inward*.002f,blackGrip,false);
  obox(a+up*.0067f+inward*.0046f,along*(w+.003f),up*.0039f+inward*(-.0017f),inward*.004f,m,false);
 }
}
void locker(int side,F z,int num,F angle,F value){
 V front=-side*X,along=cross(Y,front);
 V wall={side*2.75f,0,z};V outside=wall+front*.579f;
 Mat m=grayPaint.tint(value);
 V lo=outside-along*.21f+Y*.153f;
 plane(lo-front*.445f,along*.42f,Y*1.96f,blackGrip);
 for(int i:{0,1}){
  V p=lo+along*(i*.426f);
  obox(p+Y*.969f-front*.233f,along*.011f,front*.243f,Y*.98f,m.tint(.67f),false);
 }
 for(F height:{.02f,1.57f,1.934f})obox(outside+Y*(height+.18f)-front*.237f,along*.208f,front*.227f,Y*.011f,m.tint(.69f),false);
 V a=along*cosf(angle)+front*sinf(angle),b=front*cosf(angle)-along*sinf(angle);
 V center=lo+front*.019f+a*.214f+Y*.99f;
 obox(center,a*.203f,b*.014f,Y*.958f,m);
 V base=center+b*.019f;
 for(F y:{-.787f,.58f})vents(base+Y*y,a,b,Y,.133f,m);
 for(F y:{-.744f,.764f}){
  V h=base-a*.197f+Y*y;
  pipe(h-Y*.038f,h+Y*.038f,.011f,copper,7);
 }
 // A pressed rim, label, latch and key cylinder on each door.
 V label=base+Y*.796f;
 obox(label,a*.066f,b*.003f,Y*.035f,copper,false);
 plane(label-a*.057f-Y*.025f+b*.0036f,a*.114f,Y*.05f,whitePaint,false);
 number(num,3,label-a*.037f-Y*.017f+b*.0057f,a*.02f,Y*.034f,blackPaint);
 V h=base+a*.145f+Y*.117f;
 obox(h,a*.03f,b*.004f,Y*.074f,m.tint(.4f),false);
 pipe(h,h+b*.018f,.017f,gold,12);
 obox(h+b*.0192f,a*.0022f,b*.0017f,Y*.009f,blackGrip,false);
 pipe(h-Y*.094f+b*.03f,h-Y*.034f+b*.03f,.009f,metal,10);
 for(F f:{-.094f,-.034f})pipe(h+Y*f,h+Y*f+b*.031f,.009f,metal,10);
}
void bench(F x,F z,F len,F level=.29f){
 for(int i=-1;i<=1;i++){
  V p={x+.14f*i,level,z};
  box(p,{.129f,.043f,len},wood.tint(1.f+.096f*i));
  for(int j:{1,-1}){
   V q=p+Z*(j*(len*.5f-.19f));pipe(q+Y*.02f,q+Y*.024f,.0077f,blackGrip,6);
  }
 }
 for(int j:{1,-1}){
  V p={x,level-.054f,z+j*(len*.5f-.19f)};
  box(p,{.46f,.04f,.074f},rusty,false);
  for(F w:{.182f,-.182f})pipe(p+X*w,p+X*w-Y*.52f,.018f,rusty,9);
 }
}
void ceilingPipe(F x,F y,F start,F end,F r,Mat m){
 V p={x,y,0};
 pipe(p+Z*start,p+Z*end,r,m,21);
 int k=0;
 for(F z=start+.75f;z<end-.12f;z+=2.16f,++k){
  V q=p+Z*z;
  pipe(q-Z*.038f,q+Z*.038f,r*1.22f,rusty,15);
  if(k%2==1){
   box(q+Y*.25f,{.022f,.56f,.042f},rusty,false);
   pipe(q-Z*.058f,q+Z*.058f,r*1.135f,copper,14);
  }
 }
}
void arch(V o,F radius,F spring,F height,F band,F depth,Mat m,int seg=32){
 // Clear opening centered on X. The extrados is buried in the spandrel.
 for(int j=0;j<seg;j++){
  F th=pi*j/seg,nh=pi*(j+1)/seg;
  V a={radius*cosf(th),spring+radius*sinf(th),0};
  V b={radius*cosf(nh),spring+radius*sinf(nh),0};
  V f=o-Z*(depth*.5f);
  V g=o+Z*(depth*.5f);
  V u=a+Y*(height-a.y),v=b+Y*(height-b.y);
  panel(f+a,f+b,f+v,f+u,m);
  panel(g+b,g+a,g+u,g+v,m);
  plane(f+a,Z*depth,b-a,m);
  if(band>0){
   Mat frame=m.type==K::ceramic?ink.tint(1.24f):limestone.tint(.88f);
   V l=a+(a-Y*spring)*(band/radius);
   V r=b+(b-Y*spring)*(band/radius);
   V p=f-Z*.008f;
   panel(p+a,p+b,p+r,p+l,frame);
  }
 }
}
void ceramics(V o,V across,V out,int steps){
 // A narrow frieze of individually cut tesserae, laid into the upper
 // border of the glazed tiles. Sparse chipped pieces expose the old bed.
 Rng r{key(int(o.x*157),int(o.z*197))};
 for(int k=0;k<steps;k++){
  F slit=.004f+.003f*sq(r());
  V p=o+across*(k*.082f);
  V center=p+out*(.0011f+r()*.0011f);
  Mat m=(k%4==2?ivoryTile:grayPaint).tint(.76f+.28f*r());
  if(r()<.016f)continue;
  V a=across*(.037f-slit),b=Y*(.038f-slit);
  surface(center+a,center+b,center-a,center-b,m);
 }
}
void fusebox(V p,V n){
 V a=cross(n,Y);
 obox(p,n*.037f,a*.147f,Y*.212f,grayPaint);
 obox(p+n*.043f,n*.009f,a*.151f,Y*.201f,rusty);
 obox(p+n*.061f,n*.011f,a*.144f,Y*.191f,grayPaint);
 V dot=p+n*.081f+Y*.098f;
 for(int i:{-1,1}){
  V q=dot+a*(i*.047f);
  pipe(q,q+n*.014f,.026f,blackGrip,14);
  pipe(q+n*.012f,q+n*.021f,.019f,i>0?glow(C(1.51f,.119f,.028f)):lowerWall,14);
  obox(q-Y*.104f,n*.009f,a*.034f,Y*.042f,blackGrip);
  obox(q-Y*.132f+n*.019f,n*.029f,a*.023f,Y*.041f,whitePaint.tint(.72f));
  pipe(p+a*(i*.086f)+Y*.208f,p+a*(i*.086f)+Y*1.04f,.015f,rusty,9);
 }
}
void lockers(){
 texel=.117f;
 // The entrance passage and the tiled step down to the open baths.
 plane({-2.82f,-.158f,13.91f},X*5.64f,-Z*20.f,ivoryTile);
 plane({-2.82f,3.56f,-6.09f},X*5.64f,Z*19.98f,limestone);
 plane({-2.82f,-.16f,-6.09f},X*5.64f,Y*3.72f,lowerWall);
 for(int side:{-1,1}){
  V n=-side*X;
  V o=V{2.81f*side,-.19f,3.94f};
  auto wall=[&](F y,F h,F x,Mat mat){plane(o+Y*y+n*x+Z*(10.f*side),Y*h,Z*(-20.f*side),mat);};
  wall(0,1.82f,.0f,lowerWall);wall(1.82f,.154f,.015f,ink);wall(1.974f,1.84f,0,limestone);
  // Low curb below the lockers
  for(auto [a,b]:array<pair<F,F>,2>{{{-4.19f,3.44f},{4.78f,10.76f}}}){
   box({side*2.477f,-.005f,(a+b)*.5f},{.65f,.344f,b-a},lowerWall);
   box({side*2.463f,2.134f,(a+b)*.5f},{.631f,.057f,b-a},grayPaint);
   int k=0;
   for(F z=a+.221f;z<b-.109f;z+=.426f,k++){
    U id=key(side*13,k+int(a*100));
    F u=uniform(id);
    F angle=u>.938f?.27f+.97f*uniform(hash32(id)):max(0.f,(u-.69f)*.218f);
    locker(side,z,int(101+(side>0?50:0)+(a>0?18:0)+k),angle,.76f+.33f*u);
   }
  }
  for(F z:{-4.23f,3.6f,4.64f,10.99f,13.26f}){
   V p={side*2.396f,1.675f,z};
   box(p,{.858f,3.714f,.32f},limestone);
   box(p-Y*.95f,{.88f,1.822f,.351f},lowerWall);
   box(p+Y*.023f,{.891f,.131f,.352f},ink);
  }
  if(side==1){
   plane({2.72f,1.79f,3.773f},Y*1.29f,Z*.7f,glow(vapor*2.1f),false);
   for(int i=0;i<5;i++)box({2.69f,1.8f+.311f*i,4.123f},{.076f,.032f,.772f},rusty,false);
   lamp({2.443f,2.54f,4.12f},Y*.393f,vapor*1.48f,.29f,7,false);
  }else{
   wallBulb({-1.955f,2.294f,4.64f},X,1.29f);
   clockFace({-2.672f,2.163f,4.11f},X,.28f,4.315f);
  }
  for(int k=0;k<3;k++)ceilingPipe(side*(2.36f-.295f*k),2.672f+.169f*k,-5,13.62f,.102f-.018f*k,k==1?redPaint.tint(.68f):grayPaint.tint(.48f));
  wallBulb({side*1.948f,2.12f,10.98f},n,.18f+1.27f*(side==1));
  ceramics({side*2.79f,1.705f,11.14f},Z,n,28);
 }
 for(F z:{-4.18f,-.43f,3.6f,7.46f,11.03f,13.47f}){
  box({0,3.382f,z},{5.53f,.351f,.282f},limestone.tint(.76f));
  for(int s:{1,-1})box({1.34f*s,3.1f,z},{.089f,.13f,.303f},rusty,false);
 }
 for(int j=0;j<2;j++)ceilingPipe((j?1:-1)*1.312f,3.04f,-5,13.48f,.047f,rusty);
 for(F z:{-2.31f,1.654f,5.62f,9.34f}){
  for(int s:{-1,1})pipe({0,2.99f,z+.593f*s},{0,3.57f,z+.593f*s},.009f,blackGrip,6);
  fluorescent({0,2.961f,z},Z,1.344f,z<0?1.31f:z<2?1.89f:z<7?.0f:z<10?1.29f:0,z<2?C(1,.635f,.357f):C(.54f,.87f,.836f));
 }
 bench(-1.431f,1.894f,3.32f);bench(1.546f,6.329f,2.444f);
 bench(-1.463f,9.123f,2.052f);
 // Circular tiled opening, clock and inspection lamp.
 for(int s:{1,-1}){
  box({2.015f*s,1.727f,13.63f},{1.58f,3.84f,.556f},ivoryTile);
  box({1.291f*s,.706f,13.63f},{.14f,1.791f,.585f},ink);
  pipe({1.661f*s,-.13f,13.19f},{1.661f*s,3.46f,13.19f},.024f,metal);
 }
 arch({0,0,13.63f},1.226f,1.61f,3.66f,.136f,.556f,ivoryTile);
 clockFace({.0f,3.162f,13.315f},-Z,.279f,4.112f);
 fusebox({1.982f,1.226f,13.272f},-Z);
 lamp({-.25f,3.065f,12.844f},X*.081f,C(.226f,.188f,.127f),.193f,1.835f,false);
}
}
