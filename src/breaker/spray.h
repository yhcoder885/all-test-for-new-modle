#pragma once
#include "shade.h"
#include "image.h"

// Anisotropic volume elements with a soft depth intersection, depth-ordered
// independently of the solid mesh. Puff envelopes are generated here using
// the same stationary noise field as the wave, never imported sprites.
constexpr int PS=80,PN=16;
float envelopes[PN][PS][PS];
void initSpray(){
 for(int i=0;i<PN;i++)for(int y=0;y<PS;y++)for(int x=0;x<PS;x++){
  float u=2.f*(x+.5f)/PS-1.f,v=2.f*(y+.5f)/PS-1.f;
  float f=fb(u*2.24f+i*7.18f,v*2.29f+i*.87f,4,.61f);
  float q=fb(u*5.7f+i*36.1f+.63f*f,v*5.7f-i*4.78f-.21f*f,3,.69f);
  float a=max(0.f,1.f-u*u-v*v);
  float steps=smooth(.0f,.46f,a-.217f+.37f*f+.159f*q);
  envelopes[i][y][x]=a*steps*max(.074f,.93f+.31f*f+.16f*q);
 }
}
struct Spray {
 struct Element {
  float x,y,depth,invZ;
  float ax,ay,bx,by;
  float r1,r2;
  float alpha;
  V color;
  int cloud;
  int xmin,xmax,ymin,ymax;
 };
 const Paint& paint;
 const Film& f;
 const Surge& wave;
 const Camera& camera;
 float g;
 vector<Element> particles;
 uint key=123;
 Spray(const Paint& world):paint(world),f(world.f),wave(world.surge),camera(world.cam),g(f.g){}
 inline void emit(V pos,V velocity,float radius,V c,float alpha,float shutter=.0166f,int cloud=-1,float stretch=1.f){
  V p=camera.project(pos);
  if(p.z<.042f||alpha<.002f)return;
  float s=camera.f/p.z;
  float x=p.x,y=p.y,r=radius*s;
  float vz=dot(velocity,camera.front);
  float dx=(dot(velocity,camera.right)-(x-.5f*f.w)*vz/camera.f)*s*shutter*.5f;
  float dy=(-dot(velocity,camera.up)-(y-.5f*f.h)*vz/camera.f)*s*shutter*.5f;
  float spread=sqrtf(dx*dx+dy*dy+1e-7f);
  float width=sqrtf(.58f+r*r),height=sqrtf(.59f+sq(stretch*r)+sq(spread));
  float cost=spread<.012f?1.f:dx/spread,sint=spread<.012f?0.f:dy/spread;
  float cx=sqrtf(sq(cost*height)+sq(sint*width));
  float cy=sqrtf(sq(sint*height)+sq(cost*width));
  if(x+cx<0||y+cy<0||x-cx>f.w||y-cy>f.h)return;
  alpha*=sq(r)*stretch/(width*height);
  if(alpha<.008f)return;
  if(width<3.f)cloud=-1;
  float ia=1.f/height,ib=1.f/width;
  Element e={x,y,p.z,1.f/max(.025f,radius),cost*ia,sint*ia,-sint*ib,cost*ib,radius,radius*stretch,alpha,c,cloud,
   max(0,int(x-cx)),min(f.w,int(x+cx)+1),max(0,int(y-cy)),min(f.h,int(y+cy)+1)};
  particles.push_back(e);
 }
 void composite(Image& im){
  const int bh=42,ny=(im.h+bh-1)/bh;
  vector<vector<int>> bins(ny);
  for(int j=0;j<int(particles.size());j++){
   auto& p=particles[j];
   for(int k=p.ymin/bh;k*bh<p.ymax;k++)bins[k].push_back(j);
  }
  #pragma omp parallel for schedule(dynamic,1)
  for(int j=0;j<ny;j++){
   auto& buf=bins[j];
   std::sort(buf.begin(),buf.end(),[&](int a,int b){return particles[a].depth>particles[b].depth;});
   for(int ix:buf){
    auto& p=particles[ix];
    int y0=max(p.ymin,j*bh),y1=min(p.ymax,(j+1)*bh);
    bool cloud=p.cloud>=0;
    int k=p.cloud&(PN-1);
    for(int y=y0;y<y1;y++){
     float v=y+.5f-p.y;
     float u0=(.5f-p.x)*p.ax+v*p.ay,u1=(.5f-p.x)*p.bx+v*p.by;
     int offset=y*im.w;
     for(int x=p.xmin;x<p.xmax;x++){
      int i=offset+x;
      float u=u0+x*p.ax,w=u1+x*p.bx;
      float a=1.f-u*u-w*w;
      if(a<=0)continue;
      float eth=sat(.46f+.59f*(im.depth[i]-p.depth)*p.invZ);
      if(eth<=0)continue;
      if(cloud){
       float tx= (u+1)*(.5f*(PS-2))+.5f,ty=(w+1)*(.5f*(PS-2))+.5f;
       int ix=int(tx),iy=int(ty);
       float dx=tx-ix,dy=ty-iy;
       a=mix(mix(envelopes[k][iy][ix],envelopes[k][iy][ix+1],dx),mix(envelopes[k][iy+1][ix],envelopes[k][iy+1][ix+1],dx),dy);
      }else a*=a;
      a=sat(a*eth*p.alpha);
      im.pix[i]=mix(im.pix[i],p.color,a);
     }
    }
   }
  }
 }
 void plume(Rand& r,V origin,V vel,float size,float opacity,V c,int children,float inherited){
  V p=camera.project(origin);
  if(p.z<.1f)return;
  float pad=3.1f*size*camera.f/p.z+1.f;
  if(p.x<-pad||p.x>f.w+pad||p.y<-pad||p.y>f.h+pad)return;
  float shade=r.r(.86f,1.13f);
  emit(origin,vel,size*1.32f,c*shade,.86f*opacity,.016f,int(r.state*1337u)&15,1.19f);
  for(int i=0;i<children;i++){
   V offset=r.vec();
   float m=1.f+.31f*offset.y-.16f*offset.x;
   V v=vel+offset*(size*.62f);
   float distFactor=r.r(.4f,1.19f);
   V child=origin+offset*(size*distFactor)+v*inherited;
   float s=r.r(.25f,.69f);
   emit(child,v,size*s,c*(m*r.r(.81f,1.17f)),opacity*r.r(.45f,.91f),.016f,int(r.state*668265u)&15,1.34f);
  }
 }
#include "shoals.inl"
#include "impact.inl"
 void runup(){
  // Surface production follows the travelling bore and broken stone edges.
  int start=int(floorf(g*127.f));
  for(int i=start-71;i<=start;i++)for(int j=0;j<24;j++){
   Rand r(i*1174831u+j*660361u);
   float born=(i+r.r())/127.f;
   float age=g-born;
   if(age<0||age>.541f)continue;
   float z=7.8f*r.r()-.34f;
   float cx=(.72f-born)*4.37f+(z-3.06f)*.69f+.24f*fb(z*1.89f-born,born*.64f);
   float x=cx+r.r(-.23f,.31f);
   if(fabsf(x)>1.63f)continue;
   float ground=7.07f+(.5f+(z+2.f)/.585f)*.116f;
   V root(x,ground+.061f,z);
   float near=smooth(.63f,1.41f,fabsf(x));
   float energy=(.91f+near*.38f)*(.82f+.48f*noise(z*3.54f,born*6.1f));
   V v=V(-r.r(.96f,4.6f),r.r(.43f,1.81f),r.r(-1.66f,.48f))*energy;
   V point=root+v*age-U*(4.915f*age*age);
   float envelope=smooth(0.f,.046f,age)*smooth(.51f,.22f,age);
   V col=V(.37f,.547f,.604f)*r.r(.56f,1.53f);
   float sz=.026f+.044f*r.r();
   emit(point,v-U*(9.8f*age),sz,col,.32f*envelope,.017f,int(r.state)&15,1.26f);
   for(int k=0;k<15;k++){
    V vel=v+r.vec()*.69f;
    V pt=root+vel*age-U*(5.1f*age*age);
    V shade=V(.44f,.562f,.63f)*r.r(.36f,2.28f);
    float size=r.r(.001f,.0064f);
    emit(pt,vel-U*(10.2f*age),size,shade,.97f*envelope,.013f,-1,1.11f);
   }
  }
 }
 void lip(){
  // Tracers leave the folded surface along the direction of breaking.
  // World-space time of birth, not the frame number, indexes every jet.
  int k0=int(floorf(g*4.2f));
  for(int i=-194;i<=181;i++){
   float anchor=4.1f*i+1.5f*noise(i*13.47f,12.1f);
   if(f.shot==3&&fabsf(anchor)>145.f)continue;
   for(int k=k0-24;k<=k0;k++){
    uint tag=k*73123u+i*189738411u+587;
    Rand r(tag);
    float born=(k+r.r())/4.2f,age=g-born;
    if(age<=0||age>5.56f)continue;
    float x=anchor+r.s()*2.11f;
    float cluster=fb(x*.012f-.13f*born,41.2f+born*.31f,3);
    float veil=smooth(-.53f,.29f,cluster+.34f*r.s());
    float energy=max(.28f,1.08f+.38f*cluster+.21f*r.s());
    float lift=r.r(6.7f,15.4f)*energy;
    float fall=r.r(1.94f,5.68f);
    float blow=r.r(5.6f,15.73f)*energy;
    float wind=r.r(-12.3f,-3.6f)+cluster*4;
    Surge old{born,paint.sp};
    auto col=old.section(x);
    float crest=r.r(.911f,1.005f);
    V start=old.large(col,crest);
    float life=1.97f+2.31f*veil+.33f*r.s();
    V velocity(wind,lift,-43.5f-blow);
    V accel(-2.6f,-2*fall,1.4f);
    V path=start+velocity*age+accel*(age*age*.5f);
    V v=velocity+accel*age;
    float billow=1.f+.33f*age;
    float scale=(3.02f+r.r()*5.14f)*billow*energy;
    float shade=.41f+.54f*smooth(-31.f,33.f,path.y-col.h);
    float occult=.66f+.43f*veil+.26f*noise(x*.035f,17.94f+born*.68f);
    V color=mix(V(.134f,.218f,.232f),V(.67f,.785f,.757f),sat(shade*.91f+.12f*cluster))*occult;
    if(age<life){
     float envelope=smooth(0.f,.46f,age)*smooth(life,life*.38f,age);
     float alpha=envelope*(.083f+.16f*veil);
     plume(r,path,v,scale,alpha,color,5,0);
     // Wind shears water from the cap into a much thinner translucent veil.
     V cloud=path+V(-age*8.23f,age*(2.f+.51f*age),age*4.1f);
     emit(cloud,v,scale*1.74f,color*1.1f,alpha*.29f,.016f,int(tag)&15,1.42f);
    }
    r=Rand(tag+29191);if(veil<.14f)continue;
    // Coherent falling water follows an accelerating trajectory in front
    // of each advancing shoulder, surrounded by a fine aquamarine spray.
    float coverage=smooth(-.52f,.34f,fb(.024f*x+.043f*born,13.92f+.11f*born,3)+.32f*noise(.071f*x-.11f*born,9.f));
    float cover=smooth(.02f,.21f,age)*smooth(5.56f,1.98f,age)*veil*(.114f+.23f*coverage)*smooth(21.f,67.f,col.z0-43.5f*age);
    float xs=-5.61f+4.73f*cluster;
    V dropV(xs,5.23f+3.7f*cluster,-48.2f-2.3f*energy);
    V droop=start+dropV*age-U*(5.83f*age*age);
    dropV.y-=11.66f*age;
    V pig=mix(V(.048f,.094f,.107f),V(.34f,.468f,.47f),smooth(.29f,1.f,droop.y/(col.h+.1f)));
    pig*=.76f+.36f*energy;
    float r0=1.31f+1.03f*age;
    emit(droop,dropV,r0*1.24f,pig,cover*.14f,.022f,int(tag*7)&15,2.71f);
    if(age>.09f&&cover>.019f){
     // Several neighbouring threads are released from one rip in the lip.
     // The branching stays coherent as wind accelerates their fall.
     Rand filament(tag+27545);
     float q=filament.r(-.35f,.73f);
     float bend=(.27f+age*.095f)*filament.s();
     V trace=unit(V(xs*(.97f+age*.11f)+bend*4.1f,dropV.y-7.61f,dropV.z+40.3f));
     float radius=.19f+age*.136f;
     for(int n=0;n<2;n++){
      V a=droop+filament.vec()*radius*2.16f;
      float curl=filament.s();float length=filament.r(3.28f,11.91f)*(.51f+.33f*age);
      float brightness=filament.r(.37f,1.23f);
      V jet=trace+V(curl*.093f,0,q*.17f);
      float waviness=.39f*radius;
      for(int b=0;b<15;b++){
       float st=(b+filament.r())/15.f;
       V fray=filament.vec()*(radius*(st*.74f+.23f));
       fray.x+=cosf(6.97f*st+q*4.32f)*waviness;
       V pt=a+jet*((st-.5f)*length)+fray;
       float mask=4.f*st*(1-st);
       emit(pt,jet*34.f,radius*filament.r(.61f,1.41f),pig*(brightness*filament.r(.71f,1.83f)),
            mask*cover*filament.r(.48f,1.16f),.025f,-1,filament.r(1.66f,3.72f));
      }
     }
    }
    for(int j=0;j<12;j++){
     V shift=r.vec();
     V a=droop+V(shift.x*.61f,shift.y*1.01f,shift.z*.73f)*r0;
     float ss=r.r(.067f,.39f)*r0;
     float flash=r.r(.33f,.97f);
     emit(a,dropV,ss,pig*r.r(.62f,1.36f),cover*flash,.018f,int(r.state)&15,2.49f);
    }
    if(f.quality||age<1.32f){
     for(int n=0;n<(f.quality?33:19);n++){
      V dir=r.vec(),vel=dropV+dir*4.6f;
      V l=droop+dir*(r0*1.3f+age*.83f);
      emit(l,vel,r.r(.071f,.41f)*(.6f+age*.28f),pig*r.r(.97f,3.42f),cover*r.r(.68f,1.64f),.0167f,-1,2.14f);
     }
    }
   }
  }
 }
};
