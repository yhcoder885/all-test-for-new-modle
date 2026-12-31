#pragma once
#include "mesh.h"

constexpr V LBASE(19.f,0,110.f);
constexpr V LAMP=LBASE+V(0,28.06f,0);
float lampAngle(float g){return 3.325f+(g-4.66f)*(tau/9.22f);}
constexpr V PIERLEFT(-3.f,0,-5.f);

void tower(Mesh& m){
 // The octagonal keep, backing pier, seams and slivers of iron work.
 V o=LBASE;
 Rand r(260018);
 auto ring=[&](float y0,float y1,float r0,float r1,Mat mat,int seg=24,float sh=1){
  m.rod(o+U*y0,o+U*y1,r0,r1,mat,seg,sh,true,pi/seg);
 };
 auto rail=[&](float h,float ro,int n,float hh,float d,Mat mat){
  for(int i=0;i<n;i++){
   V a=o+yaw(tau*i/n)*ro+U*h,b=o+yaw(tau*(i+1)/n)*ro+U*h;
   m.seam(a,a+U*(hh+.02f),d,mat,5);
   m.seam(a+U*hh,b+U*hh,d*.86f,mat,5);
   m.seam(a+U*(hh*.51f),b+U*(hh*.51f),d*.62f,mat,5);
  }
 };
 ring(-10,5.79,8.3,7.55,PIER,16);
 ring(5.7,5.93,7.8,7.9,ROUGH,16);
 ring(5.92,6.18,7.89,7.88,WALL,16,.56);
 rail(6.18,7.38,25,1.05,.052,COPPER);
 ring(6.17,6.55,5.5,5.4,ROUGH,12,.47);
 ring(6.54,10.41,5.1,4.9,ROUGH,12,.72);
 ring(10.41,10.56,5.08,5.08,WALL,12,.61);
 ring(10.56,10.88,5.08,4.69,WALL,12,.9);
 ring(10.86,24.03,4.6,3.04,WALL,12);
 ring(24.02,24.29,3.04,3.58,METAL,12);
 ring(24.29,24.55,3.58,3.62,RED,12);
 ring(24.54,24.93,3.24,3.85,ROUGH,16);
 ring(24.9,25.08,3.94,4.08,WALL);
 ring(25.07,25.33,4.08,4.07,RED);
 rail(25.33,3.82,20,1.12,.043,METAL);
 ring(25.33,26.56,2.7,2.59,BLACK,32);
 ring(26.46,26.73,2.78,2.77,RED);
 ring(26.73,29.23,2.327,2.327,GLASS,40);
 ring(27.34,27.394,2.407,2.407,METAL,32);
 ring(28.72,28.765,2.407,2.407,METAL,32);
 ring(27.99,28.018,2.393,2.393,METAL,32);
 ring(29.22,29.43,2.72,2.72,BLACK);
 for(int i=0;i<12;i++){
  float a=tau*i/12;V radial=yaw(a),x=yaw(a+pi*.5f);
  V v=o+radial*2.42f+U*26.6f;
  m.seam(v,v+U*2.7f,.086f,METAL,7);
  m.seam(v,v+U*2.7f+(yaw(a+tau/12)-radial)*2.42f,.027f,METAL,5);
  V beam=o+U*23.41f+radial*2.97f;
  m.seam(beam,beam+U*1.596f+radial*.89f,.076f,METAL,6);
  if(i%4!=2&&i!=0)continue;
  for(int j=0;j<3;j++){
   float y=13.1f+j*4.6f;
   V center=o+U*y+radial*(4.7f-.119f*(y-10.8f));
   V up=U-radial*.119f;
   m.block(center-radial*.04f,x*.685f,up*1.082f,radial*.112f,ROUGH,.43f);
   for(int k=0;k<8;k++){
    float r=(k/7.f)*1.86f-.919f;
    for(int s:{-1,1})m.block(center+radial*.19f+x*(.557f*s)+up*r,x*.113f,up*.124f,radial*.152f,WALL,.61f+.17f*(k%3));
   }
   m.block(center+radial*.09f,x*.44f,up*.86,radial*.035f,(i==6&&j!=1)?FLAME:BLACK,.082f);
   for(int s:{-1,1}){
    m.block(center+radial*.172f+x*(.43f*s),x*.057f,up*.88f,radial*.038f,WOOD);
    m.block(center+radial*.217f+up*(.98f*s),x*.739f,up*.101f,radial*.201f,WALL,.63f);
   }
   m.block(center+radial*.173f,x*.035f,up*.91f,radial*.034f,WOOD,.68f);
   for(float y:{-.26f,.28f})m.block(center+radial*.172f+up*y,x*.46f,up*.036f,radial*.03f,WOOD,.53f);
  }
 }
 // Copper lightning conductor, a disused hoist, and a little maintenance stair.
 for(int k:{-1,1}){
  V a=o+yaw(pi+k*.708f)*4.544f+U*10.73f;
  V b=o+yaw(pi+k*.708f)*3.19f+U*24.08f;
  m.seam(a,b,.07f,COPPER,8,.5f);
  for(int i=0;i<=8;i++){
   V mid=mix(a,b,float(i)/8);
   m.seam(mid,mid+yaw(pi+k*.708f)*(-.8f),.067f,METAL,7);
  }
 }
 V base=o+V(-3.56f,6.22f,-5.34f),head=base+U*3.47f;
 m.rod(base,head,.118f,.103f,METAL);m.seam(head,head+V(-1.52f,.61f,-2.37f),.091f,METAL);
 m.seam(head-U*1.53f,head+V(-1.34f,.45f,-2.03f),.065f,METAL);
 m.seam(head+V(-1.52f,.61f,-2.37f),head+V(-1.52f,-1.08f,-2.37f),.03f,ROPE);
 V door=o+U*7.47f-Z*4.97f;
 m.box(door,V(.88f,1.33f,.22f),BLACK);
 m.box(door-Z*.24f,V(.71f,1.34f,.036f),WOOD);
 m.box(door+U*.81f-Z*.3f,V(.56f,.29f,.035f),FLAME,.076f);
 m.box(door+U*1.54f-Z*.35f,V(1.01f,.066f,.73f),METAL);
 for(int i=0;i<=6;i++){
  float y=i/6.f;
  ring(29.43f+1.57f*y,29.43f+1.57f*(y+1/6.f),2.64f*sqrtf(1-.8f*y*y),2.64f*sqrtf(1-.8f*sq(y+1/6.f)),RED,40);
  if(i==5)break;
 }
 ring(31,31.15,1.18,.81,METAL);ring(31.1,31.91,.76,.11,COPPER);
 ring(31.8,34.08,.07,.04,COPPER,8);
 for(float s:{-1.f,1.f}){
  V a=o+V(s*2.875f,25.3f,-1.3f);
  m.seam(a,a+U*(s>0?7.6f:4.3f),.052f,METAL,7);
  for(int n=0;n<4;n++)m.seam(a+U*(2.45f+.24f*n),a+U*(2.45f+.24f*n)+X*.37f,.028f,METAL,4);
 }
 // Exterior ladder embedded into the landing.
 for(float x:{-.43f,.43f}){
  V p=o+V(x,-.47f,-8.f);
  m.seam(p,p+U*7.6f,.062f,METAL);
  m.seam(p+U*7.6f,p+U*7.6f+Z*.87f,.062f,METAL);
  m.seam(p+U*7.6f+Z*.87f,p+U*6.5f+Z*.87f,.062f,METAL);
 }
 for(int n=0;n<18;n++){
  V p=o+V(0,.38f*n,-8.f);m.seam(p-X*.42f,p+X*.42f,.045f,METAL,5);
 }
 for(int i=0;i<5;i++){
  V a=o+yaw(i*1.32f)*5.76f+U*6.19f;
  m.rod(a,a+U*.47f,.19f,.18f,METAL);
  m.rod(a+U*.47f,a+U*.6f,.24f,.22f,METAL);
 }
}
struct Fracture {
 V axis,side,up;
 float r;
};
void basalt(Mesh& m,Rand& r,V p,V dims,float tilt,int sub,float shade=1,float rough=.15f,Mat mat=BASALT){
 // Cubed rough stones with skewed cleavage planes, sharp strata and chipped corners.
 float az=r.r(-.85f,.85f);
 V axis=yaw(az),side=yaw(az+.5f*pi);
 V seed=r.vec()*13.5f;
 float angle=r.r(-.32f,.32f),fac=r.r(1.1f,2.9f);
 V flash=r.vec()*.21f;
 auto point=[&](V v){
  V a=vabs(v);float u=max(max(a.x,a.y),a.z);
  float off=.39f*(len(v)/u-1);
  float ax=max(max(a.x+a.y,a.y+a.z),a.z+a.x)*.57f;
  float at=max(.67f*(a.x*.55f+a.y+.77f*a.z),ax);
  V w=v/(max(1.f,at)+off+dot(flash,v)*.22f);
  V s=w*V(2.77f,fac,2.44f)+seed;
  float f=fb3(s,4,.55f);
  float ridges=fabsf(n3(s*1.51f+V(5.7f)));
  float fault=n3(s*.68f+V(43.f));
  float j=fb3(s*V(.87f,7.7f,1.3f),2);
  float split=smooth(-.09f,.08f,fault);
  float bump=rough*(.50f*f+.4f*(split-.5f)-.28f*sq(ridges)+.17f*j);
  V q=w*dims*(1.f+bump);
  return p+side*(q.x+tilt*q.y)+axis*(q.z+angle*q.y)+U*(q.y+q.x*.18f*angle);
 };
 for(int i=0;i<6;i++){
  V axis=i<2?X:i<4?U:Z,h=(i<2?Z:X),w=i<4?(i<2?U:Z):U;
  V dir=(i&1)?axis:-axis;
  int start=m.v.size();
  m.grid(sub,sub,[&](int a,int b){
   V q=dir+h*(2.f*a/sub-1.f)+w*(2.f*b/sub-1.f);
   return Vertex{point(q),V(0),V(0)};
  },mat,shade);
  if(sub>=20)m.normals(start,sub,sub);
 }
}
void staircase(Mesh& m,int quality){
 Rand r(109395);
 for(int i=0;i<16;i++){
  float z=i*.585f-2.f;
  float y=7.07f+i*.116f;
  float shift=r.r(-.09f,.05f);
  int cnt=2+(i%3==0);
  float k=-1.67f+shift;
  for(int j=0;j<cnt;j++){
   float right=j+1==cnt?1.68f+shift:(j+1.f)/cnt*2.7f-1.35f+r.r(-.24f,.24f);
   float ny=y+r.r(-.022f,.016f);
   float depth=.307f+r.r(-.016f,.012f);
   int N=quality?68:33;
   float spread=(right-k-.015f)*.5f;
   V half(spread,.204f,depth),center=V((right+k)*.5f,ny-.20f,z);
   V offset=r.vec()*10;
   float c=r.r(.54f,1.25f);
   for(int i=0;i<6;i++){
    V axis=i<2?X:i<4?U:Z,h=(i<2?Z:X),w=i<4?(i<2?U:Z):U;
    V dir=(i&1)?axis:-axis;
    int nx=i<2?N/2:N,nz=i<2||i>3?N/3:N/2,start=m.v.size();
    auto point=[&](V q){
     V p=q*half;V a=vabs(p);
     float edge=max(max(a.x-half.x+a.y-half.y,a.y-half.y+a.z-half.z),a.z-half.z+a.x-half.x);
     float cleave=fb3((p+offset)*5.4f,3);
     float w0=max(0.f,edge+.029f+.026f*cleave);
     float b=.0065f*cleave+.0026f*n3(p*31.f+offset)-w0*.53f;
     return center+p+q*b;
    };
    m.grid(nx,nz,[&](int a,int b){return Vertex{point(dir+h*(2.f*a/nx-1)+w*(2.f*b/nz-1)),V(0),V(0)};},STAIR,c);
    m.normals(start,nx,nz);
   }
   k=right;
  }
  for(int side:{-1,1}){
   for(int j=0;j<6;j++){
    float s=r.r(.016f,.177f);
    basalt(m,r,V((1.2f+r.r(-.24f,.37f))*side,y-s*.61f,z+r.s()*.239f),V(s,r.r(.54f,1.43f)*s,s*.73f),.06f,3,r.r(.48f,.98f));
   }
  }
 }
 // Salt-pitted posts and a slack, stranded hawser trace the edge.
 for(int side:{-1,1}){
  V prev;
  for(int n=0;n<5;n++){
   float fi=3.67f*n+.7f;
   V p((1.058f+r.s()*.034f)*side,6.81f+fi*.116f,fi*.585f-2.f);
   V top=p+V(r.s()*.064f,1.24f,r.s()*.054f);
   m.rod(p,top,.049f,.043f,METAL,15,r.r(.52f,1.12f));
   m.rod(p+U*.214f,p+U*.389f,.081f,.068f,METAL);
   m.rod(p+U*.299f,p+U*.357f,.128f,.121f,METAL);
   for(int k=0;k<4;k++){V a=p+U*.35f+yaw(pi*.5f*k+pi*.25f)*.091f;m.rod(a,a+U*.035f,.015f,.016f,METAL,6);}
   m.rod(top-U*.1f,top,.065f,.072f,METAL);
   for(float hh:{.086f,.48f}){
    V start=top-U*hh;
    m.rod(start-U*.036f,start+U*.035f,.073f,.073f,COPPER,13);
    m.rod(start-U*.026f,start+U*.026f,.075f,.075f,METAL,15);
    V a=start+X*.061f;
    for(int k=1;k<=14;k++){
     V b=start+yaw(tau*k/14+pi*.5f)*.061f+U*(.008f*sinf(4.8f*k));
     m.seam(a,b,.012f,ROPE,6);a=b;
    }
   }
   if(n){
    for(float hh:{.086f,.48f}){
     V a=prev-U*hh;
     for(int j=1;j<=48;j++){
      float t=j/48.f;
      V b=mix(prev,top,t)-U*(t*(1-t)*.66f+hh);
      float rr=hh<.1f?.023f:.016f;
      m.seam(a,b,rr,ROPE,10,.76f);
      for(int strand=0;strand<3;strand++){
       float phase=strand*tau/3.f;
       float rotation=(n*48+j)*2.03f;
       V x0=(X*sinf(phase+rotation-2.03f)+U*cosf(phase+rotation-2.03f))*(rr*.86f);
       V x1=(X*sinf(phase+rotation)+U*cosf(phase+rotation))*(rr*.86f);
       V mid=(X*sinf(phase+rotation-1.015f)+U*cosf(phase+rotation-1.015f))*(rr*.86f);
       m.seam(a+x0,(a+b)*.5f+mid,rr*.43f,ROPE,5,1.07f);
       m.seam((a+b)*.5f+mid,b+x1,rr*.43f,ROPE,5,1.07f);
      }
      a=b;
     }
    }
   }
   prev=top;
  }
 }
}
void coast(Mesh& m,int shot,int q){
 Rand r(221456);
 if(shot==0||shot==1||shot==4){
  for(int side:{-1,1}){
   for(int i=0;i<30;i++){
    float z=r.r(-2.f,9.1f);
    float width=r.r(.46f,1.91f);
    float y=7.42f+(z+2)*.157f+r.r(-1.4f,.87f);
    if(z<4.7f)y+=r.r(.2f,3.36f);
    if(side<0&&z<7.2f)y+=r.r(.74f,2.7f);
    V c((1.42f+width)*side,y-2.14f,z);
    basalt(m,r,c,V(width,2.53f,r.r(.54f,1.93f)),side*.1f,(q?24:14),r.r(.43f,.98f),.21f);
   }
   for(int i=0;i<13;i++){
    V c(r.r(2.47f,6.3f)*side,1.4f,r.r(2.f,11.f));
    basalt(m,r,c,V(1.41f,r.r(3.4f,5.97f),r.r(1.44f,3.49f)),.13f,10);
   }
  }
  if(shot==0||shot==1)staircase(m,q&&shot==0);
 }
 if(shot==0)return;
 for(int i=0;i<42;i++){
  float a=r.r(0,tau),R=r.r(6.9f,18.47f),s=r.r(.58f,3.82f);
  V c=LBASE+yaw(a)*(V(1.42f,1,.75f)*R);
  float h=s*r.r(.95f,2.95f);
  c.y=3-h*(R/13.47f)-r.r(.57f,2.f);
  basalt(m,r,c,V(s*1.31f,h,s),.24f,shot==3?17:8,r.r(.67f,1.3f),.205f);
 }
 for(int side:{-1,1}){
  for(int i=0;i<26;i++){
   float s=r.r(.58f,5.8f);
   V p(side*r.r(12.7f,27.4f),-2,r.r(12.7f,29.38f));
   basalt(m,r,p,V(s*.83f,r.r(.8f,1.65f)*s,s),.22f,14,r.r(.72f,1.35f),.21f);
  }
  for(int i=0;i<42;i++){
   float r0=r.r(.8f,2.56f);
   float s=r.r(2.1f,9.f);
   V p(side*(r.r(1.f,23.f)+r0*41),-1,55+23.5f*r0+r.r(-5.f,24.f));
   float h=s+r.r(1.f,8.f)*r0;
   basalt(m,r,p,V(s,h*(side==1?.52f:1.f),s*1.46f),.24f,15,r.r(.7f,1.3f),.212f);
  }
 }
 tower(m);
}
