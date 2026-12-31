#pragma once
#include "aerosol.h"

inline V sampleImage(const vector<V>& src,int w,int h,float x,float y){
 float sx=std::clamp(x-.5f,0.f,w-1.001f);
 float sy=std::clamp(y-.5f,0.f,h-1.001f);
 int i=int(sy)*w+int(sx);
 return mix(mix(src[i],src[i+1],fract(sx)),mix(src[i+w],src[i+w+1],fract(sx)),fract(sy));
}

// The sampling segment is computed using actual depth to the rendered
// geometry, and the full camera basis at the open/close of the shutter.
void shutter(const Film& f,Image& im,float fps){
 int w=f.w,h=f.h;
 vector<V> raw=im.pix;
 float delta=(f.shot==4?.285f:f.shot==0?.176f:.221f)/max(29.f,fps);
 Camera a=take(f,-delta),b=take(f,delta);
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
  int j=y*w+x;
  float sx=x+.5f,sy=y+.5f;
  float z=im.depth[j];
  V p=f.cam.p+f.cam.dirZ(sx,sy)*z;
  V velocity(0.f);
  if(f.shot>=1&&z>42.f&&z<1041.f&&((p.y>35.f&&p.z>109.f)||(f.shot==4&&p.y>10.f))){
   float fall=smooth(33.f,164.f,p.y);
   velocity=V(-2.3f,6.21f-8.9f*fall,-42.3f);
  }else if(f.shot==0&&p.y<11.f)velocity=V(-.4f,0,-.12f);
  V begin=a.project(p-velocity*delta),end=b.project(p+velocity*delta);
  float dx=end.x-begin.x,dy=end.y-begin.y;
  float travel=sqrtf(dx*dx+dy*dy);
  float scale=min(1.f,(f.shot==4?51.f:27.f)/max(.001f,travel));
  dx*=scale;dy*=scale;
  int taps=min(f.quality?13:7,2+int(travel*.67f));
  V sum=raw[j]*1.3f;
  float count=1.3f;
  for(int i=0;i<taps;i++){
   float t=(i+.5f)/taps-.5f;
   float tx=sx+dx*t,ty=sy+dy*t;
   float dz=im.depth[std::clamp(int(ty),0,h-1)*w+std::clamp(int(tx),0,w-1)];
   float weight=(1-.56f*t*t)*(dz<z*.67f?.12f:1.f);
   sum+=sampleImage(raw,w,h,tx,ty)*weight;count+=weight;
  }
  V c=sum/count;
  // A half-pixel optical envelope takes hard emissive and specular edges
  // out of the digital domain without softening the overall composition.
  if(x>0&&x<w-1&&y>0&&y<h-1){
   V avg=(raw[j-1]+raw[j+1]+raw[j-w]+raw[j+w])*.25f;
   float softness=.14f+.24f*smooth(.03f,.31f,fabsf(luma(raw[j]-avg)));
   c=mix(c,avg,softness*max(.23f,1.f-travel*.071f));
  }
  im.pix[j]=c;
 }
}

struct WetGlass{
 const Film& f;
 int w,h;
 struct Drop{float x,y,r,m;};
 vector<Drop> drops;
 WetGlass(const Film& film):f(film),w(f.w),h(f.h){}
 void add(float x,float y,float r,float mass){
  if(r<.42f||mass<=.001f)return;
  drops.push_back({x,y,r,mass});
 }
 void streaks(){
  float t=f.g;
  t+=.19f*smooth(2.91f,1.99f,t);
  int end=(int)floorf(t*4.65f);
  for(int k=end-21;k<=end;k++){
   int count=f.shot==4?10:3;
   for(int j=0;j<count;j++){
    Rand r(k*3668719u+j*783481u+3136u);
    float born=(k+r.r())/4.65f;
    float age=t-born;
    float x=r.r(-.032f,1.14f),y=r.r(-.29f,1.03f);
    float s=r.r();
    float radius=(.002f+.0091f*sq(s))*(f.shot==4?1.41f:.77f);
    float life=2.61f+.89f*r.r()+s*.57f;
    float pull=.5f+.5f*s,friction=.47f+.77f*r.r();
    float line=r.r(.42f,.91f);
    float seed=r.r()*88.f;
    if(age<0||age>life)continue;
    float opacity=smooth(0.f,.061f,age)*smooth(life,life*.69f,age);
    auto pos=[&](float a){
     float descent=.038f*a+.097f*a*a;
     float wake=f.shot==4?smooth(15.18f,16.32f,born+a):.0f;
     float gust=.23f*max(.0f,a-.1f)+.157f*sq(max(0.f,a-1.1f));
     float d=a*.034f*noise(a*1.27f,seed);
     float u=x-(d+(.15f*gust+.21f*wake))*friction;
     float v=y+descent*friction*pull+.019f*a*noise(seed,descent*2.14f);
     return V(u*w,v*h,0);
    };
    auto xy=pos(age);
    float spread=radius*w*(1+.46f*bell(age/.062f));
    float strength=opacity*line;
    if(f.shot==3&&fabsf(x-.49f)<.16f&&y<.63f)strength*=.37f;
    if(f.shot==4)strength*=1.f-smooth(1.03f,1.63f,f.t);
    add(xy.x,xy.y,spread,strength);
    for(int n=1;n<29;n++){
     float lag=n*.016f;
     if(lag>age)break;
     V q=pos(age-lag);
     float lane=1-lag/.47f;
     add(q.x,q.y,spread*(.28f+.31f*lane),line*opacity*.123f*lane);
    }
    if(age<.22f){
     for(int n=0;n<8;n++){
      V a=r.vec()*spread*(.89f+9.2f*age);
      add(xy.x+a.x,xy.y+a.y,spread*r.r(.086f,.31f),strength*.73f*smooth(.22f,.04f,age));
     }
    }
   }
  }
 }
 void apply(Image& im){
  streaks();
  vector<V> clean=im.pix;
  for(auto drop:drops){
   float r=drop.r,cy=drop.y,cx=drop.x,mixA=drop.m;
   int x0=max(0,int(cx-1.26f*r)),x1=min(w,int(cx+1.26f*r)+1);
   int y0=max(0,int(cy-1.36f*r)),y1=min(h,int(cy+1.36f*r)+1);
   for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){
    int i=y*w+x;
    float dx=(x+.5f-cx)/r,dy=(y+.5f-cy)/r;
    float u=dx+.06f*dy;
    float v=dy*.9f;
    float a=1.f-u*u-v*v;
    if(a<=-.37f)continue;
    float cover=smooth(-.34f,.27f,a);
    float deflect=r*(.74f+1.67f*sat(1-a));
    V c=sampleImage(clean,w,h,x+.5f-u*deflect,y+.5f-v*deflect);
    V c1=sampleImage(clean,w,h,x+.5f-u*deflect+r*.24f,y+.5f-v*deflect+r*.16f);
    V c2=sampleImage(clean,w,h,x+.5f-u*deflect-r*.23f,y+.5f-v*deflect-r*.31f);
    V through=c*.42f+c1*.29f+c2*.29f;
    float rim=bell((a-.27f)*3.12f);
    float bank=bell((u+.27f)*2.81f)*bell((v+.64f)*3.83f);
    V color=through*(.91f+.16f*sat(a)-.21f*rim)+V(.258f,.331f,.341f)*(bank*.38f+rim*.061f);
    im.pix[i]=mix(im.pix[i],color,mixA*cover);
   }
  }
 }
};

void submersion(const Film& f,Image& im){
 if(f.shot!=4||f.t<.87f)return;
 const int w=f.w,h=f.h;
 float t=f.t;
 vector<V> surf=im.pix;
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
  float sx=x+.5f,sy=y+.5f;
  float u=(sx-w*.53f)/h,v=(sy-h*.49f)/h;
  int i=y*w+x;
  float rot=.62f*(t-1.02f)+.21f*sq(t-1.19f);
  float a=cosf(rot)*u-sinf(rot)*v,b=cosf(rot)*v+sinf(rot)*u;
  float adv=1.11f+1.51f*smooth(1.17f,2.f,t);
  float xu=a/adv-.19f*t,yu=b/adv+.61f*t;
  float wide=fb(xu*3.1f,yu*3.6f,5);
  float field=fb((xu+.123f*wide)*8.41f+t*.31f,(yu+.086f*wide)*9.34f-t*.92f,4,.61f);
  float swirl=fb((xu+.067f*field)*14.41f,(yu+.081f*field)*17.11f+t*1.67f,4,.57f);
  float front=t+.071f*wide+.041f*field-.079f*v-.037f*u;
  float density=smooth(1.01f,1.44f,front);
  float flood=smooth(1.23f,1.48f,t);
  float under=smooth(1.49f,1.96f,t);
  float scatter=.67f+.17f*wide+.17f*field+.11f*swirl;
  float turbidity=sat(scatter*.83f+.34f*density);
  float cap=smooth(1.55f,1.31f,front)*smooth(1.14f,1.56f,front);
  float fine=fb(xu*78.1f+field*3.12f+swirl*.7f,yu*87.2f+wide*3.27f+swirl*.84f,3,.61f);
  float foamDetail=.84f+.21f*swirl+.16f*fine;
  float incident=sat(.63f-.37f*v+.08f*u);
  V haze=mix(V(.12f,.21f,.255f),V(.796f,.891f,.887f),sat((.67f*scatter+.31f*incident+.15f*cap)*foamDetail));
  V depths=mix(V(.012f,.041f,.067f),V(.24f,.46f,.573f),sat(.84f*incident+.19f*wide+.15f*field+.083f*swirl+.046f*fine));
  V liquid=mix(haze,depths,under*.93f);
  float scatterMask=sat(flood+density*(.69f+.37f*turbidity));
  if(flood>=1.f){im.pix[i]=liquid;continue;}
  float shift=w*.047f*sat(density+.34f*field)*smooth(.88f,1.33f,t);
  V refracted=sampleImage(surf,w,h,sx+shift*(field*.62f-.91f*wide),sy+shift*(.73f*swirl+.52f*field));
  V c=mix(refracted,liquid,scatterMask);
  im.pix[i]=mix(surf[i],c,smooth(.91f,1.22f,t));
 }
}
