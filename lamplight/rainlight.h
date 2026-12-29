#pragma once
#include "field.h"
namespace rainlight {
// Frustum grid with quadratic step size; each cell holds *integrated*
// in-scatter and transmission from the entrance pupil to that depth.
constexpr int step=9,nx=(W+step-1)/step+1,ny=(H+step-1)/step+1,nz=43;
constexpr F offset=4.f,coef=.0214f;
struct Light{C scatter;F tr;};
Light air[ny][nx][nz+1];
inline Light blend(Light a,Light b,F f){
 return {mix(a.scatter,b.scatter,f),mix(a.tr,b.tr,f)};
}
inline F dist(F k){return k*(k+2*offset)*coef;}
inline F plane(F d){return sqrtf(d/coef+offset*offset)-offset;}
inline V distorted(V p,F t){
 F k=plume(p*.47f+V{.63f,2,.27f*t})-.5f;
 return p+V{.54f*k,.83f*k,-.36f*k};
}
void veil(F pulse,F open,F end){
 F s=sweep(T);
 // Low stratus banks, a higher lid and the thin fast layer of blown
 // surface spray have different advection speeds and scale heights.
 F storm=ss(4.15f,5.67f,T)*ss(7.8f,6.3f,T);
 F shaft=.84f*bell((T-4.03f)*1.61f)+.38f*bell((T-12.27f)*1.33f);
 F gray=1.f-.117f*storm+.052f*shaft+.34f*end;
 F gloom=1.f-.09f*storm;
 V key=V{-.4f+.13f*T,.13f,1}.norm();
 for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){
  V r=cam.ray(i*step,j*step);
  V d=r.norm();
  F cloud=detail(d.x*2.14f-s*.044f,d.y*2.81f+d.z+.098f*T,5);
  F high=detail(d.x*4.1f+19.53f-s*.029f,d.y*8.45f+.17f*T+d.z+cloud*.55f,5);
  F breaklight=ss(.55f,1.f,key.dot(d))*(.29f+1.18f*cloud);
  F horizon=ss(.295f,-.066f,d.y+.062f*(high-.5f));
  F back=ss(.73f,.993f,V{-.237f,.141f,.962f}.dot(d));
  F lead=mix(61.f,92.f,horizon)+47.f*(cloud-.45f)+31.f*(high-.5f);
  F silver=lead+breaklight*27+back*open*23;
  C sky=C(.87f,1.f,1.042f)*silver*gray+C(13.8f,9.5f,9.f);
  C cold=C(.89f,.99f,1.045f)*(82.f+15.f*cloud+9.f*horizon);
  C mist=C(.923f,1.f,.982f)*(138.f+38.f*breaklight+19.f*back*open+14*shaft);
  Light f{{0,0,0},1};Light *grid=air[j][i];grid[0]=f;
  F rayLength=r.len();V p0=cam.pos;
  for(int k=1;k<=nz;k++){
   F l=dist(k),m=dist(k-1);
   V p=p0+r*((m+l)*.5f);
   F x=p.x-s+.37f*p.z,z=p.z+.7f*T+.27f*p.x;
   V v=distorted({.164f*x,.536f*p.y-.041f*T,.169f*z},T);
   F a=plume(v),b=plume(v*2.764f+V{.137f*T,.057f*T,4.5f});
   F mistiness=sat(.98f*a+.425f*(b-.5f));
   F elevation=p.y-.596f*ss(22.5f,36.5f,p.z);
   F base=ss(1.17f,-.23f,elevation-1.2f+.31f*(b-.5f));
   F spray=0,sheet=0;
   if(base>.001f){
    F thread=plume({.362f*x+.065f*z,4.36f*elevation-.61f*T+.73f*b,.68f*z});
    F filaments=plume({1.04f*x,10.22f*elevation+1.1f*thread,.93f*z});
    spray=base*ss(.415f,.932f,.64f*thread+.24f*filaments+.23f*b)*(.67f+.79f*pulse);
    // Wind strips water off the wet tips. Advect dense ribbons of spray
    // downhill from a crest. Their height follows the local stem response.
    if(l<23.6f&&elevation>.49f){
     auto wind=rush::tap(p.x-.51f,p.z+.186f);
     F canopy=1.42f-.614f*ss(.22f,1.03f,wind.bend)+ground(p.x,p.z);
     F roll=plume({x*.474f+z*.097f,2.34f*p.y+.476f*T,.71f*z});
     F height=p.y-canopy+.37f*(roll-.5f)+.096f*(filaments-.5f)-.083f;
     F launch=ss(.26f,.92f,wind.bend+.212f*wind.vel);
     F ridge=ss(.315f,.86f,.45f*thread+.55f*roll+.47f*filaments-.152f);
     F shape=bell(height*(6.858f-2.15f*pulse));
     sheet=shape*(.1f+.9f*launch)*(.18f+.92f*ridge)*ss(23.6f,12.f,l);
    }
   }
   F band=ss(.38f,.81f,mistiness);
   F low=.101f*base+.38f*spray+sheet*(.42f+.31f*pulse);
   F skyfog=(.045f+.104f*band+.069f*mistiness)*ss(.24f,5.f,l);
   F extinction=(skyfog*(1+.7f*pulse)+low)*mix(1.09f,.184f,open)+(.045f+.042f*pulse)*base;
   extinction+=end*(.69f+.58f*band);
   F od=(l-m)*rayLength*extinction;
   F tr=1.f/(1+od*(1+od*(.5f+od*.166667f)));
   F rim=(.49f+.51f*band)*(.47f+breaklight*.42f)+.65f*spray;
   F mixsky=ss(1.3f,5.8f,elevation);
   C tint=mix(mix(cold,mist,rim)*gloom,sky*(.81f+.38f*mistiness),mixsky);
   tint=mix(tint,C(167,185,187),sheet*.826f);
   f.scatter+=tint*(f.tr*(1-tr));
   f.tr*=tr;
   grid[k]=f;
  }
  grid[nz].scatter+=sky*f.tr;grid[nz].tr=0;
 }
 auto airAt=[](int x,int y,const Pixel& px){
  F r=min(nz-.0001f,plane(px.z));
  int i=x/step,j=y/step,k=r;
  F u=(x-i*step)*(1.f/step),v=(y-j*step)*(1.f/step);
  const Light *a=&air[j][i][k],*b=a+(nz+1),*c=&air[j+1][i][k],*d=c+(nz+1);
  Light q=blend(blend(blend(a[0],a[1],r-k),blend(b[0],b[1],r-k),u),
                blend(blend(c[0],c[1],r-k),blend(d[0],d[1],r-k),u),v);
  return px.col*q.tr+q.scatter;
 };
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int n=y*W+x;
  Pixel& p=field[n];
  C a=airAt(x,y,p);
  if(rush::border[n].z>0){
   C b=airAt(x,y,rush::border[n]);
   C m=(a*a+b*b)*.5f;
   a={sqrtf(m.x),sqrtf(m.y),sqrtf(m.z)};
  }
  p.col=a;
 }
}

// Integrate a near-circular pupil and the shutter separately. The projected
// motion of each leaf is added to camera motion evaluated at surface depth.
void expose(F focus,F fstop,F shutter){
 constexpr F dx[]={.137f,-.732f,.28f,.673f,-.43f,.008f,-.503f,.76f,.093f,-.88f,.409f,-.323f,.895f,-.207f,-.56f,.34f,.51f,-.137f};
 constexpr F dy[]={-.85f,.125f,.535f,-.35f,-.56f,.94f,.52f,.354f,-.287f,-.341f,.757f,.157f,-.084f,.643f,-.797f,-.238f,.054f,-.427f};
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int n=y*W+x;Pixel &p=field[n];
  F z=max(.15f,p.z);
  V shift=nextCam.screen(cam.pos+cam.ray(x,y)*z);
  auto moving=rush::motion[n];
  F vx=clamp((moving.dx+shift.x-x)*shutter,-34.f,34.f);
  F vy=clamp((moving.dy+shift.y-y)*shutter,-34.f,34.f);
  F speed=abs(vx)+abs(vy);
  F r=min(25.f,.66f+fstop*abs(1/z-1/focus));
  C c=p.col;
  if(z>78.f||r+.25f*speed<.8f){result[n]=c;continue;}
  int count=(r+speed*.46f<2)?7:(r+speed*.46f<5?11:18);
  F jitter=unit(key(x,y))-.5f;
  F w=1;
  c=c*c;
  for(int k=0;k<count;k++){
   F t=(k+.5f+.65f*jitter)/count-.5f;
   F u=clamp(x+r*(dx[k]+.13f*jitter)+vx*t,0.f,W-1.002f);
   F v=clamp(y+r*(dy[k]-.18f*jitter)+vy*t,0.f,H-1.002f);
   int i=u,j=v;Pixel*q=&field[j*W+i];
   F a=q->z<.56f*z?.36f:1.f;
   C color=mix(mix(q[0].col,q[1].col,u-i),mix(q[W].col,q[W+1].col,u-i),v-j);
   c+=color*color*a;
   w+=a;
  }
  c=c/w;
  result[n]=C(sqrtf(c.x),sqrtf(c.y),sqrtf(c.z));
 }
}
void grade(){
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int n=y*W+x;
  C a=result[n];
  F val=lum(a);
  F curve=ss(4,92,val);
  C lift={6.6f,9.1f,13.1f};
  C base=mix(C(val,val,val),a,.87f+.23f*ss(108.f,203.f,val));
  C c=base*(.72f+curve*.269f)+lift*(1-.62f*curve);
  F detail=1.f-.035f*bell((T-5.16f)*1.9f);
  c=c*detail;
  result[n]=c*C(.975f,1,1.006f);
 }
}
}
