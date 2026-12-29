#pragma once
#include "meadow_air.h"
namespace fieldwork {
namespace aperture {
// Project the full pupil (not a sparse sampling of it). A row of an
// out-of-focus disc contributes two signed endpoint differences, then
// the prefix integral recovers every covered sample in that row.
constexpr int MAXRAD=33, DIV=12, K=MAXRAD*DIV;
struct Strip{int radius;F edge;};
struct Kernel{Strip rows[MAXRAD+1];int lines;F norm;};
Kernel table[K+1];
struct alignas(16) Flux{C rgb;F w;
 inline void add(Flux a){rgb+=a.rgb;w+=a.w;}
 inline void sub(Flux a){rgb=rgb-a.rgb;w-=a.w;}
 inline Flux times(F s)const{return {rgb*s,w*s};}
};
constexpr int PITCH=W+2;
Flux back[H][PITCH],front[H][PITCH];
// Pull a little light from behind an opaque foreground silhouette when
// its out-of-focus disc uncovers background absent from the pinhole view.
// The levels retain both colour energy and its support, avoiding a sharp
// stalk etched into an otherwise defocused image.
constexpr int F4=(H+3)/4,G4=(W+3)/4,F16=(H+15)/16,G16=(W+15)/16;
Flux under4[F4][G4],under16[F16][G16];
template<int SIZE,int ROWS,int COLS>
inline Flux local(Flux (&a)[ROWS][COLS],int x,int y){
 F u=clamp((x+.5f)/SIZE-.5f,0.f,COLS-1.001f);
 F v=clamp((y+.5f)/SIZE-.5f,0.f,ROWS-1.001f);
 int i=u,j=v;u-=i;v-=j;
 Flux ret=a[j][i].times((1-u)*(1-v));
 ret.add(a[j][i+1].times(u*(1-v)));
 ret.add(a[j+1][i].times((1-u)*v));
 ret.add(a[j+1][i+1].times(u*v));
 return ret;
}
void init(){
 for(int i=1;i<=K;i++){
  F r=i/F(DIV),area=0;
  Kernel &k=table[i];
  k.lines=0;
  for(int j=0;j<=MAXRAD&&j<r+.5f;j++){
   F length=0;
   for(int s=0;s<8;s++)length+=sqrtf(max(0.f,r*r-sq(j+(s+.5f)/8-.5f)))/8;
   if(length<.006f)continue;
   int width=int(length+.5f);
   k.rows[j]={width,length+.5f-width};
   k.lines++;
   area+=2*length*(j?2:1);
  }
  k.norm=1.f/max(.001f,area);
 }
}
inline void row(Flux *line,int x,Strip strip,Flux color){
 int left=x-strip.radius,right=x+strip.radius;
 Flux e=color.times(strip.edge),f=color.times(1-strip.edge);
 line[max(0,left)].add(e);
 line[max(0,left+1)].add(f);
 line[min(W,right)].sub(f);
 line[min(W,right+1)].sub(e);
}
void resolve(F focus,F stop){
 static bool once=false;
 if(!once){init();once=true;}
 memset(front,0,sizeof front);
 memset(back,0,sizeof back);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  Pixel p=field[y*W+x];
  F circle=stop*(1.f/max(p.z,.085f)-1.f/focus);
  F r=sqrtf(.808f+sq(circle));
  Kernel &k=table[min(K,int(r*DIV+.5f))];
  auto dest=circle>.191f?front:back;
  C c=p.col;
  Flux e={(c*c)*k.norm,k.norm};
  row(dest[y],x,k.rows[0],e);
  for(int i=1;i<k.lines;i++){
   Strip strip=k.rows[i];
   if(y>=i)row(dest[y-i],x,strip,e);
   if(y+i<H)row(dest[y+i],x,strip,e);
  }
 }
 memset(under4,0,sizeof under4);
 memset(under16,0,sizeof under16);
 for(int y=0;y<H;y++){
  Flux b{};
  for(int x=0;x<W;x++){
   b.add(back[y][x]);back[y][x]=b;
   if(b.w>.001f)under4[y>>2][x>>2].add(b);
  }
 }
 for(int y=0;y<F4;y++)for(int x=0;x<G4;x++)under16[y>>2][x>>2].add(under4[y][x]);
 for(int y=0;y<H;y++){
  Flux a{};
  for(int x=0;x<W;x++){
   a.add(front[y][x]);Flux b=back[y][x];
   C c;
   if(a.w>=.998f)c=a.rgb/a.w;
   else if(a.w<.00025f&&b.w>.001f)c=b.rgb/b.w;
   else {
    F need=1-sat(a.w);
    if(b.w<.64f*need){
     auto local4=local<4>(under4,x,y);
     if(local4.w<.91f){
      auto local16=local<16>(under16,x,y);
      local4.add(local16.times(.137f));
     }
     if(local4.w>.037f)b.add(local4.times((need-b.w)/local4.w));
    }
    if(b.w<.001f)c=a.rgb/max(.00041f,a.w);
    else c=a.rgb+b.rgb*(need/b.w);
   }
   tmp[y*W+x]=rootC(c);
  }
 }
}
// Shutter integrates the next camera pose at the actual hit depth.
void shutter(F seconds){
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int i=y*W+x;
  F z=max(.17f,field[i].z);
  V q=nextCam.screen(cam.pos+cam.ray(x,y)*z);
  F vx=clamp((q.x-x)*seconds,-21.f,21.f);
  F vy=clamp((q.y-y)*seconds,-21.f,21.f);
  C color=tmp[i]*1.41f; F weight=1.41f;
  int taps=2+(int)min(4.f,.12f*(abs(vx)+abs(vy)));
  for(int k=1;k<=taps;k++){
   F u=k/(2.f*taps+.6f);
   F gain=1.27f-1.22f*u;
   color+=(sample(tmp,x+vx*u,y+vy*u)+sample(tmp,x-vx*u,y-vy*u))*gain;
   weight+=2*gain;
  }
  result[i]=color/weight;
 }
}
void exposure(){
 for(int i=0;i<N;i++){
  C c=result[i];
  tmp[i]=c*ss(147,289,lum(c));
 }
 blur(tmp,tmp,11);blur(tmp,tmp,16);
 for(int i=0;i<N;i++)result[i]+=tmp[i]*C(.093f,.081f,.061f);
 blur(tmp,tmp,48);
 for(int i=0;i<N;i++){
  C c=result[i]+tmp[i]*C(.051f,.031f,.019f);
  F y=lum(c);
  C color=mix(one*y,c,.88f+.066f*ss(52,134,y));
  color=color*C(1.032f,1.018f,.991f);
  F shadow=ss(122,18,y);
  color=color*C(1.0f-.166f*shadow,1.f-.087f*shadow,1.f-.041f*shadow)+C(2,2.5f,5.1f)*shadow;
  result[i]=color;
 }
}
}
} // namespace fieldwork
