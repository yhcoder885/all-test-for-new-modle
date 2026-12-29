#pragma once
#include "baths.h"
namespace film {
void rail(V p,V along,F up=1){
 V bend=along*.29f;
 pipe(p-Y*.48f,p+Y*(up-.29f),.032f,metal,16);
 tube([&](F u){F a=pi*.5f*u;return p+Y*(up-.29f+.29f*sinf(a))+bend*(1-cosf(a));},.032f,metal,18);
 pipe(p+bend+Y*up,p+bend+Y*up+along*.17f,.032f,metal,16);
 tube([&](F u){F a=pi*.5f*u;return p+bend+Y*(up-.29f+.29f*cosf(a))+along*(.17f+.29f*sinf(a));},.032f,metal,18);
 pipe(p+along*.75f+Y*(up-.29f),p+along*.75f-Y*1.84f,.032f,metal,16);
}
void ladder(V p,V along){
 V a=cross(Y,along);
 for(int s:{1,-1})rail(p+a*(.316f*s),along,.81f);
 for(int j=0;j<6;j++)pipe(p+along*.75f-a*.312f-Y*(.103f+j*.28f),p+along*.75f+a*.312f-Y*(.103f+j*.28f),.024f,metal);
}
void lifeRing(V p,V right,F scale=1){
 V front=cross(right,Y);
 for(int i=0;i<4;i++){
  auto band=[&](F a,F w,Mat m){
   tube([&](F u){return p+scale*.33f*(right*cosf(a+u*w)+Y*sinf(a+u*w));},.087f*scale,m,13,14);
  };
  band(.5f*pi*i,1.214f,redPaint);band(.5f*pi*i+1.214f,.5f*pi-1.214f,whitePaint);
 }
 ring(p,right*(.457f*scale),Y*(.457f*scale),.0097f*scale,whitePaint);
 for(int j=0;j<4;j++){
  F a=j*pi*.5f-.19f;V r=right*cosf(a)+Y*sinf(a);
  pipe(p+r*(.457f*scale),p+r*(.273f*scale)+front*.074f,.012f,whitePaint);
 }
}
void startingBlock(V p,int i){
 box(p+Y*.22f,{.44f,.735f,.472f},ivoryTile);
 box(p+Y*.614f,{.579f,.091f,.592f},whitePaint);
 box(p+Y*.668f,{.562f,.029f,.586f},Mat(K::grip,{.073f,.238f,.34f}));
 number(i,1,p+Y*.183f-Z*.238f-X*.087f,X*.164f,Y*.276f,blackPaint);
 for(int sign:{1,-1}){
  V q=p+X*(.189f*sign)+Z*.224f+Y*.442f;
  pipe(q,q+Z*.168f,.019f,metal);
 }
 pipe(p+V(-.211f,.44f,.39f),p+V(.211f,.44f,.39f),.018f,metal);
}
void diving(V base,V along){
 V tangent=cross(Y,along);
 F h=4.5f;
 obox(base+Y*2.134f,tangent*.67f,Y*2.58f,along*.64f,ivoryTile);
 for(int i:{0,1}){
  F level=i?h:2.47f;V a=base+Y*level;
  obox(a+along*.733f,tangent*.814f,Y*.134f,along*1.79f,limestone);
  obox(a+along*1.82f+Y*.191f,tangent*.461f,Y*.064f,along*1.41f,lowerWall);
  for(int s:{1,-1}){
   V q=a+tangent*(s*.755f);
   for(float z:{-.944f,.13f,1.45f})
    pipe(q+along*z,q+along*z+Y*1.068f,.021f,metal,8);
   for(float y:{.532f,1.07f})pipe(q+Y*y-along*.95f,q+Y*y+along*1.49f,.019f,copper);
  }
 }
 for(int s:{-1,1})pipe(base-along*1.16f+tangent*(.36f*s)-Y*.6f,base-along*1.16f+tangent*(.36f*s)+Y*(h+1.09f),.032f,metal);
 for(int i=0;i<17;i++){
  V q=base-along*1.16f+Y*(i*.28f);
  pipe(q-tangent*.367f,q+tangent*.367f,.027f,metal);
 }
}
void pillar(F x,F z,int id){
 V p={x,0,z};
 auto face=[&](F h,F y,F w,Mat m,bool bake=true){box(p+Y*y,{w,h,w},m,bake);};
 face(7.758f,2.69f,1.038f,slab);
 face(3.41f,.24f,1.089f,ivoryTile);
 face(.212f,1.943f,1.131f,ink);
 face(.125f,2.102f,1.152f,ivoryTile,false);
 if(abs(x)<6){
  for(auto d:{X,Z,-X,-Z}){
   V side=cross(Y,d);
   ceramics(p+d*.568f-side*(.082f*6)+Y*1.952f,side,d,13);
   pipe(p+d*.566f+Y*1.857f-side*.556f,p+d*.566f+Y*1.857f+side*.556f,.013f,copper,6);
  }
 }
 face(.413f,6.29f,1.265f,limestone);
 face(.103f,6.559f,1.478f,slab,false);
 face(.243f,6.671f,1.703f,limestone);
 if(abs(x)<14.1f){
  number(id,2,p+V(-.317f,3.73f,-.523f),X*.281f,Y*.55f,ink.tint(.684f));
  for(int s:{-1,1}){
   V a=p+X*(.544f*s)-Z*.524f;
   pipe(a+Y*1.81f,a+Y*6.14f,.017f,metal,6);
  }
  if(int(abs(x))<6){
   F level=(id%3)?1.23f:.038f;
   wallBulb(p+V(0,2.61f,-.539f),-Z,level);
  }
 }
}
void depthLines(V a,F length){
 for(int j=0;j<11;j++){
  F x=(j-5)*2.65f;
  V p=a+X*x;
  plane(p+V(-.09f,.009f,length),X*.18f,-Z*length,ink);
  plane(p+V(-.74f,.012f,.83f),X*1.48f,-Z*.194f,ink);
 }
}
void oculus(){
 // Open up one bay. Four shafts from the old pin-jointed steel truss
 // sit on the existing springers around the perimeter of a large oculus.
 V p={0,10.836f,38.81f};
 F a=11.42f,b=7.939f;
 for(int n=0;n<3;n++){
  F radius=n==0?.172f:n==1?.052f:.103f;
  V o=p-Y*(n==0?.0f:n==1?.288f:.447f);
  ring(o,X*(a+.061f*n),Z*(b+.061f*n),radius,n==2?grayPaint.tint(.464f):copper.tint(.52f),137,10);
 }
 for(int j=0;j<72;j++){
  F th=j*tau/72;
  V q=p+V{a*cosf(th),0,b*sinf(th)};
  V dir=norm(V(cosf(th)/a,0,sinf(th)/b));
  V tangent=cross(dir,Y);
  F half=j%6?.036f:.116f;
  obox(q-Y*.226f,dir*.093f,Y*.313f,tangent*half,j%6?rusty:copper.tint(.45f));
  if(j%6==0)pipe(q-Y*.536f,q-Y*.578f,.071f,copper,8);
  if(j%2==0){
   V u=V{cosf(th)*a,0,sinf(th)*b};
   F edge=min(12.09f/(abs(u.x)+.001f),8.78f/(abs(u.z)+.001f));
   beam(q,p+u*edge,.108f,.289f,slab);
  }
 }
 for(auto sign:{-1,1}){
  V o={12.09f*sign,6.72f,38.81f};
  for(auto s:{-1,1}){
   V e={sign*8.074f,10.65f,38.81f+s*5.639f};
   beam(o,e,.331f,.55f,slab);
  }
 }
}
void pennants(V a,V b,int count,F sag){
 Rng random{key(int(a.x*100),int(b.z*30))};
 auto at=[&](F t){return mix(a,b,t)-Y*(sag*4*t*(1-t));};
 tube(at,.011f,copper.tint(.492f),42,6);
 Mat fabric[]={redPaint.tint(.57f),ink,whitePaint.tint(.773f)};
 for(int i=1;i<count;i++){
  if(random()<.127f)continue;
  F t=i/F(count),r=.143f/length(b-a);
  V w=at(t)-Y*(.275f+.021f*random())+X*(.072f*random())+Z*(.06f*random());
  Mat m=fabric[i%3];
  V c=at(t)+Z*.027f;
  triangle(at(t-r),c,w,m);triangle(at(t+r),c,w,m.tint(.91f));
 }
}
void bathingHall(){
 texel=.261f;
 // A joint between the low interior and the high, open nave.
 for(int s:{-1,1}){
  box({s*17.319f,5.f,13.634f},{29.102f,12,1.f},limestone);
  box({s*17.32f,1.041f,13.987f},{29.19f,3.87f,.45f},lowerWall);
 }
 box({0,6.98f,13.708f},{6.219f,6.848f,.67f},limestone);
 // Flooded perimeter and submerged pool basin
 plane({-35,-1.86f,92},X*70,-Z*79,ivoryTile);
 depthLines({0,-1.86f,18.7f},57);
 plane({-32,-.158f,17.29f},X*64,-Z*3.386f,ivoryTile);
 for(int i=0;i<7;i++){
  F z=17.29f+i*.271f,y=-.158f-i*.225f;
  plane({-32,y,z},X*64,-Y*.225f,lowerWall);
  plane({-32,y-.225f,z+.274f},X*64,-Z*.274f,ivoryTile);
  plane({-32,y-.218f,z+.274f},X*64,-Z*.037f,ink);
 }
 for(float x:{-1.364f,1.359f}){
  V p={x,0,16.09f};
  for(F z:{.0f,1.09f,2.41f,3.12f}){
   F h=.791f-.642f*max(0.f,z-1.09f);
   pipe(p+Z*z-Y*1.85f,p+Y*h+Z*z,.028f,metal);
  }
  pipe(p+Y*.79f-Z*.164f,p+Y*.79f+Z*1.09f,.031f,metal);
  pipe(p+Y*.79f+Z*1.09f,p-Y*.514f+Z*3.12f,.031f,metal);
 }
 for(int j=-5;j<=5;j++)if(abs(j)>0&&abs(j)!=2)startingBlock({j*2.65f,0,16.9f},j+6);
 for(int j:{-1,1}){
  ladder({j*5.334f,0,16.97f},Z);
  // Raised side docks and seating
  F side=j;
  box({17.241f*side,-.649f,43.f},{4.28f,1.79f,56.514f},poolTile);
  for(int i=0;i<8;i++)box({side*(20.f+1.49f*i),.031f+.259f*i,43.42f},{1.52f,.619f+.518f*i,57.f},limestone);
  for(int k=0;k<10;k++){
   V post={side*15.24f,.219f,16.f+5.41f*k};
   pipe(post,post+Y*1.114f,.029f,metal);
   if(k%2==0)pipe(post+Y*1.114f,post+Y*1.114f+Z*5.41f,.035f,metal);
   else ladder(post,-X*side);
  }
 }
 // The piers actually continue into the water. The arches cast direction-dependent shadows.
 texel=.352f;
 for(int j=0;j<7;j++){
  F z=21.25f+8.78f*j;
  for(int i=-4;i<4;i++){
   F x=8.06f*(i+.5f);
   if(j==2&&abs(x)<6.f)continue;
   pillar(x,z,j*8+i+5);
   if(i<3&&(j!=2||abs(x+4.03f)>8.5f))arch({x+4.03f,0,z},3.53f,6.61f,10.92f,.183f,1.064f,limestone,32);
   if(j<6&&(!(j==1||j==2)||abs(x)>6.f)){
    box({x,10.66f,z+4.39f},{.95f,1.22f,7.76f},slab);
    for(int s:{-1,1}){
     V p={x,6.73f,z+(s<0?8.24f:.55f)};
     beam(p,p+V{0,3.95f,s*2.56f},.466f,.47f,slab,X);
    }
   }
  }
  if(j==0||j==4){
   V p={-4.04f,1.087f,z-.677f};
   // A loop of coir, backed by a corroded two-prong hook.
   lifeRing(p,X,1.17f);
   for(int s:{1,-1}){
    V q=p+Y*.381f+X*(s*.277f);
    pipe(q+Z*.166f,q-Z*.091f,.018f,copper);
    pipe(q-Z*.089f,q-Z*.074f+Y*.093f,.018f,copper);
    pipe(q+Z*.126f,q+Z*.14f,.061f,rusty);
   }
   for(int k=0;k<4;k++){
    ring(p+V{.279f,.018f*k-.422f,.04f-.016f*k},V(.112f+.009f*k,.007f,.004f),V(.003f*k,.277f+.023f*k,.021f),.008f,whitePaint.tint(.65f+.041f*k),31,6);
   }
   tube([&](F f){return p+V{.365f+.076f*sinf(f*9.11f),.303f-1.591f*f,-.029f+.013f*sinf(f*14)};},
        .008f,whitePaint,28,6);
  }
 }
 oculus();
 for(int s:{-1,1}){
  pennants({4.03f*s,4.34f,21.25f},{15.12f*s,4.51f,21.34f},28,.41f);
  pennants({4.03f*s,4.27f,47.59f},{15.12f*s,4.26f,47.49f},31,.6f);
 }
 diving({7.71f,0,26.57f},-X);
 diving({-9.789f,0,48.77f},X);
 for(F x:{-12.1f,12.1f})for(F z:{24.f,35.f,41.f,54.f,61.f}){
  for(int i=-1;i<=1;i++)box({x+.25f*i,.01f,z},{.21f,.189f,3.91f},wood);
 }
 // Suspended maintenance conduit and hanging net cables
 for(F x:{-4.84f,4.84f}){
  ceilingPipe(x,7.35f,14.2f,30.13f,.102f,rusty);
  ceilingPipe(x,7.35f,47.32f,74.f,.102f,rusty);
 }
}
}
