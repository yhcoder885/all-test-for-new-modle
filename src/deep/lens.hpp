#pragma once
#include "breakwater.hpp"
static void wetGlass(vector<v>&img){
 float t=local;
 if(shot!=2)return;
 if(t<1.94f)return;
 auto src=img;
 float dt=t-2.578f;
 // Water initially hangs on the glass then drains, leaving a few pinned beads.
 float strength=step(1.86f,2.67f,t)*step(3.88f,2.87f,t);
 float meniscus=step(.39f,.18f,abs(lensClearance));
 float unitw=w/1920.f;
 #pragma omp parallel for schedule(static)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
  float u=float(x)/w,s=float(y)/h;
  float d=(waterline(x)-y)/h;
  float rise=step(-.058f,.047f,d);
  float band=bell(d/.049f);
  float run=dt+.109f*sinf(u*8.f+1.f)-.168f*s;
  float sheen=step(.02f,.26f,run)*step(.69f,.3f,run);
  float spread=step(.8f,.14f,dt);
  float val=step(.6f,.05f,dt);
  float thin=step(.43f,.14f,dt)*bell((d-.075f)/.37f);
  float yy=s-.55f*dt-.78f*max(0.f,sq(dt));
  float n=sn(u*8.96f+sn(yy*1.93f,.34f),yy*2.47f);
  float xx=u*10.14f+.285f*n+.038f*sinf(s*16.f-.87f*t);
  float deform=sn(xx*1.61f,yy*3.f+.33f*n);
  float m=sn(xx*2.71f+.84f*deform,yy*4.28f+n);
  float streak=sn(xx*5.22f+.71f*m,yy*6.11f+.47f*n);
  float drip=sn(u*24.f+.7f*n,yy*1.9f+.4f*deform);
  float fade=step(-.34f,.63f,sn(u*4.9f+.3f*drip,yy*2.33f+.12f*n));
  float rivers=.77f*step(.27f,.68f,m+.14f*n+.38f*drip)*step(1.36f,.43f,dt)*step(.17f,.48f,dt)*(.22f+.97f*fade);
  float film=strength*(.51f*sheen+.18f*spread+.58f*thin)*(.54f+.46f*fade)+(.86f*rivers+.012f*strength);
  float a=rise*film;
  float offx=((n*11.f+deform*7+m*5.9f+streak*1.8f)*a+7.6f*band*deform)*unitw;
  float offy=((m*8.31f+n*9.01f+streak*3.7f)*a+(2.f*step(-.0035f,.0035f,d)-1.f)*band*20.4f*meniscus)*unitw;
  float radius=unitw*((.59f+.69f*a)*(.48f+1.37f*abs(n))+.71f*band+5.8f*rivers);
  v c=bilinear(src,x+offx,y+offy)*2.77f;
  c+=bilinear(src,x+offx+.984f*radius,y+offy+.19f*radius);
  c+=bilinear(src,x+offx-.55f*radius,y+offy+.92f*radius);
  c+=bilinear(src,x+offx-.41f*radius,y+offy-1.034f*radius);
  c*=1.f/5.77f;
  float lip1=bell(d/.0085f),lip2=bell((d-.0121f)/.006f),lip3=bell((d+.017f)/.0092f);
  float fem=sn(u*22.f+3.76f*t,u*12+2.f*t);
  c*=1.f-.42f*lip1*meniscus+.067f*rise*film*m;
  c+=v(.417f,.643f,.694f)*(meniscus*(lip2*.34f+lip3*.11f)*(.32f+.49f*fem+.14f*n));
  c+=v(.09f,.118f,.157f)*(film*rise*sat(.13f+.49f*streak+.28f*deform));
  img[y*w+x]=c;
 }
 src=img;
 Rng r(9035);
 for(int j=0;j<68;j++){
  float u=r(-.01f,1.01f),s=r(-.05f,.91f);
  float a=r(),b=r();
  float clock=t-r(2.26f,2.81f);
  float age=step(-.04f,.04f,clock),linger=step(4.27f,3.65f,t);
  float phi=r()*tau;
  if(age<.01f||linger<.005f)continue;
  float speed=.25f+.81f*sq(a);
  float y0=h*(s+(.17f+.36f*b)*clock*clock*speed);
  float x0=w*(u+.014f*clock+.008f*sinf(4.f*clock+phi));
  float scale=unitw*(1.23f+8.6f*sq(a)+10.57f*fifth(a));
  float tall=scale*(1.13f+.84f*clock*clock*speed);
  age*=step(-.8f*scale,1.3f*scale,waterline(x0)-y0);
  if(y0>h+tall||age<.0002f)continue;
  for(int y=max(0,int(y0-1.56f*tall));y<min(h,int(y0+1.1f*tall));y++)for(int x=max(0,int(x0-scale*1.2f));x<min(w,int(x0+1.2f*scale));x++){
   float nx=(x-x0)/scale,ny=(y-y0)/tall;
   nx+=.114f*sinf(ny*3+phi);
   float r=len(nx*(1.f-.21f*ny),ny+.19f*sq(ny));
   if(r>1.08f)continue;
   float alpha=step(1.08f,.81f,r)*age*linger*(.32f+.236f*b);
   float defl=scale*(1.3f+.61f*sq(r));
   v c=bilinear(src,x+nx*defl,y+ny*defl);
   c=ler(c,bilinear(src,x+nx*defl+2,y+ny*defl+1),.5f);
   c*=.89f-.35f*bell((r-.81f)*4.2f);
   c+=v(.43f,.541f,.521f)*(bell(len(nx-.19f,ny-.62f)*4.53f)+.34f*bell(len(nx+.38f,ny+.51f)*3.57f));
   img[y*w+x]=ler(img[y*w+x],c,alpha);
  }
 }
}
static void shutter(vector<v>&img,const vector<float>&zbuf){
 float interval=(shot==0?.43f:shot==1?.45f:shot==3?.39f:.52f)/float(fps);
 Camera prev=lensAt(shot,local-interval*.5f),next=lensAt(shot,local+interval*.5f);
 auto src=img;
 #pragma omp parallel for schedule(static)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
  int i=y*w+x;
  float z=zbuf[i],ux=x+.5f,uy=y+.5f;
  v d=cam.dir(ux,uy);
  v p=cam.eye+d*max(.29f,z);
  float x1,y1,z1,x2,y2,z2;
  if(!prev.project(p,x1,y1,z1)||!next.project(p,x2,y2,z2))continue;
  float vx=x2-x1,vy=y2-y1,range=len(vx,vy);
  if(range>.11f*w){vx*=.11f*w/range;vy*=.11f*w/range;range=.11f*w;}
  float coc=cam.lens*cam.aperture*fabsf(1.f/cam.focus-1.f/max(.17f,z));
  coc=min(coc,14.f*w/1920.f);
  if(shot>=2&&crossing)coc*=.12f;
  float hyp=range+.97f*coc;
  if(hyp<.295f)continue;
  int n=min(37,max(4,int(1.4f+hyp*1.36f)));
  float a=rand01(cell(x,y,15))*tau;
  float du=cosf(a),dv=sinf(a);
  float sum=1;v c=src[i];
  for(int k=0;k<n;k++){
   float t=(k+.5f)/float(n)-.5f;
   float scale=coc*sqrtf(frac(.43f+.75487766f*k));
   float px=x+vx*t+scale*du,py=y+vy*t+scale*dv;
   float qx=.7373689f*du+.6754903f*dv,qy=-.6754903f*du+.7373689f*dv;
   du=qx;dv=qy;
   float z1=zbuf[clamp(int(py+.5f),0,h-1)*w+clamp(int(px+.5f),0,w-1)];
   float k0=1.f-.42f*sq(2*t);
   if(z1<z*.53f)k0*=.46f;
   c+=bilinear(src,px,py)*k0;
   sum+=k0;
  }
  img[i]=c/sum;
 }
}

