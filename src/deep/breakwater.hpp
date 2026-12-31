#pragma once
#include "ray.hpp"
// Entrained air is a family of curled sheets below the breaking crest.
// March only the small domain around the observer. Individual resolved bubbles
// and non-spherical inclusions are modelled later at the actual pixel footprint.
struct Plume {
 float age,burst;
 v origin;
 Plume(float t){
  age=t;
  burst=step(-.3f,1.232f,t);
  origin=v(-.14f*t,-.61f-1.63f*burst+.35f*max(0.f,t-1.45f),-1.8f+1.36f*burst+.172f*t);
 }
 inline float sheet(v world,float &density,float &mask)const{
  v p=world-origin;
  p.x-=.186f*age;
  float u=.39f*sinf(p.x*1.4f+.38f*age)+.13f*sinf(p.x*4.23f-.63f*age);
  float x=p.x*.41f,y=(p.y-.37f*u)*1.12f,z=p.z-.36f*p.x-.19f*u;
  float r=sqrtf(y*y+z*z+.0001f),inv=1.f/r;
  float amp=step(1.47f,.17f,r);
  float phi=amp*(1.4f+.76f*age)+.94f*age;
  float cs=cosf(phi),sn0=sinf(phi);
  v rolled(x*1.75f,cs*y+sn0*z,cs*z-sn0*y);
  rolled.x+=sn(rolled.y*.332f+17,rolled.z*2.05f)*.267f;
  float a0=sn(rolled*1.74f+v(4,-.53f*age,.32f*age));
  float a1=sn(rolled*3.82f+v(.89f,1.45f+age*.57f,1.6f));
  float b=.46f*a0+.224f*a1;
  float dy=abs((r+.14f*rolled.y-.27f*rolled.z)-.942f-.076f*burst+.239f*b);
  float rim=.261f+.228f*rolled.z*inv+.079f*rolled.y*inv;
  float tongue=(.69f+.267f*a0)*bell((z-.14f-.25f*u)*1.53f)*step(2.8f,-.7f,y)*step(-.69f,2.1f,y);
  float lace=step(-.78f,-.12f,y)*step(1.7f,.55f,abs(z))*step(1.08f,.38f,r+.33f*b);
  float v0=.76f*step(rim+.24f,rim-.22f,dy)+tongue+.35f*lace;
  float top=.954f*step(1.2f,.28f,abs(z+.13f*u))*step(-.28f,1.42f,y+.12f*a0);
  float e0=(1.f-.73f*step(.34f,1.76f,age))*step(-1.43f,.01f,y+.41f*a0)*step(1.71f,-1.47f,abs(z+.3f));
  mask=max(v0+e0,top);
  density=sat(mask+.69f*b-.21f);
  if(mask<.023f)return 0;
  v q=rolled*1.62f+v(-.072f*age,.13f*age,1.33f);
  q.y+=.218f*a1;q.z+=.15f*a0;
  float ridge=.49f*sn(q*4.74f)+.267f*sn(twist(q)*10.9f)+.158f*sn(q*22.7f)+.081f*sn(q*47.5f);
  float d=sat(v0+top*.6f+e0+1.21f*b+.61f*ridge-.458f);
  return d*step(-.037f,.31f,mask)*step(.26f,-.24f,world.y)*step(3.45f,.81f,age);
 }
 inline float integrate(v o,v d,float maxd,float noise,v &out,int count)const{
  float strength=step(3.11f,.96f,age);
  if(strength<1e-3f||o.y>.07f)return 1;
  float att=1,q0=step(1.72f,.13f,age);
  float end=min(maxd,5.2f);
  if(end<.012f)return 1;
  float sz=end/count;
  float nearT=.016f+noise*sz;
  float cosine=sat(dot(d,SEA_SUN)),contr=.19f+.49f*sq(cosine)+.08f*d.y;
  for(int k=0;k<count;k++){
   float dist=nearT+sz*k;v p=o+d*dist;if(p.y>.038f)break;
   float dens,m;
   float d0=sheet(p,dens,m);
   float ext=(d0*(5.36f+1.16f*q0)+.057f*dens)*strength;
   if(ext<.004f)continue;
   float tr=expf(-ext*sz);
   float lstep=sat(1.068f+.281f*p.y);
   v above=p+SEA_SUN*.243f;
   float kappa,radius;
   float occlusion=(d0>.142f?sheet(above,kappa,radius):dens);
   float key=lstep*(1.16f-.81f*occlusion)*(.46f+.74f*sat(.54f+(d0-occlusion)*1.57f));
   v diffusion=ler(v(.054f,.126f,.169f),v(.581f,.779f,.855f),sat(.25f+key*.86f-.27f*d0));
   v col=diffusion*(.481f+contr+.22f*d0-.039f*dist)+v(.35f,.475f,.516f)*sq(key)*.43f;
   col=col*ex(v(-.173f,-.071f,-.049f)*dist);
   out+=col*(att*(1.f-tr));
   att*=tr;if(att<.012f)break;
  }
  return att;
 }
};
struct Velvet {v air;float tr;};
inline Velvet mixAir(Velvet a,Velvet b,float f){return {ler(a.air,b.air,f),ler(a.tr,b.tr,f)};}
static void sprayVolume(vector<v>&img,vector<float>&zf){
 if(T>3.379f)return;
 Plume p(T);
 int pitch=quality?3:4;
 int W=(w+pitch-1)/pitch+1,H=(h+pitch-1)/pitch+1;
 vector<Velvet> data(W*H);
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int j=min(h-1,y*pitch),i=min(w-1,x*pitch);
  v ray=cam.dir(i+.5f,j+.5f);v c;
  float nz=.21f+.59f*rand01(cell(x,y,477));
  float a=p.integrate(cam.eye,ray,zf[j*w+i],nz,c,quality?63:36);
  data[y*W+x]={c,a};
 }
 #pragma omp parallel for schedule(static)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
  int b=y/pitch,a=x/pitch;
  float f=float(x-a*pitch)/pitch,g=float(y-b*pitch)/pitch;
  auto *k=&data[b*W+a];
  Velvet q=mixAir(mixAir(k[0],k[1],f),mixAir(k[W],k[W+1],f),g);
  float score=rand01(cell(x,y,422));
  float light=1+.041f*(score-.5f);
  v raw=img[y*w+x];
  img[y*w+x]=q.air*light+raw*q.tr;
 }
}
struct Drift {
 v p,prev;
 float radius;
 float light,dist;
 unsigned type;
 float spin;
};
struct Track {
 float x,y,z,r,strength,alpha;
 float u,vv,stretch;
 int type;
 float phi;
 v hi;
};
static inline v bilinear(const vector<v>&p,float x,float y){
 x=clamp(x,0.f,float(w)-1.001f);y=clamp(y,0.f,float(h)-1.001f);
 int i=int(x),j=int(y);const v *q=&p[j*w+i];return ler(ler(q[0],q[1],x-i),ler(q[w],q[w+1],x-i),y-j);
}
static inline void grain(v &out,v src,float x,float y,const Track& t,const vector<v>&background,int i,int j,float aaf){
 float dx=x,dy=y;
 float R=t.r;
 float p=t.phi;
 float c=cosf(p),s=sinf(p);
 float u=c*x+s*y,w0=s*x-c*y;
 float area=t.stretch;
 float displace=u*u*area*area+w0*w0;
 if(displace>1.31f)return;
 float q=sqrtf(displace);
 float b=sat((1.f-q)*aaf+.5f);
 if(b<=0)return;
 float incidence=t.alpha;
 if(t.type==1){
  float k=(1-sq(q))*.85f+.11f;
  v col=ler(src,t.hi*t.strength,.3f+.55f*incidence);
  out=ler(out,col,incidence*b*k);return;
 }
 if(t.type==2){
  float z0=ler(.29f,.96f,step(.68f,0,q));
  out+=t.hi*(incidence*b*t.strength*z0*.71f);
  return;
 }
 v color;
 float ny=dy,nx=dx;
 if(R<2.14f){
  color=t.hi*((.183f+.623f*step(-.31f,.47f,-ny)+.481f*sat(nx))*t.strength);
 }else{
  float normal=sqrtf(max(0.f,1-displace));
  float ring=bell((q-.848f)/(.094f+.75f/R));
  float reflect=sq(sat(-.311f*nx-.81f*ny+.494f*normal));
  float fl=bell(len(nx+.27f,ny+.55f)*5.74f);
  float fl2=bell(len(nx-.34f,ny-.66f)*7.8f);
  float fleck=bell(len(nx+.5f,ny-.61f)*6.13f);
  float fres=step(.6f,.78f,q)*step(1,.927f,q);
  float bright=t.strength*(.084f+reflect*.34f+2.8f*fl+1.47f*fl2+.46f*fleck+.29f*ring);
  float ior=(.36f+2.2f*normal);
  v view=bilinear(background,i-nx*R*ior,j-ny*R*ior);
  color=ler(view*v(.47f,.66f,.74f),t.hi*bright,.29f+.35f*ring);
  color+=t.hi*(bright*.54f+.016f*normal);
  color*=.95f-.73f*fres;
  color+=t.hi*(max(0.f,.37f-dy)*ring*t.strength*.36f);
 }
 out=ler(out,color,b*incidence);
}
static void drift(vector<v>&img,const vector<float>&zf) {
 if(!underwater||T>10.5f)return;
 vector<Track> tracks;
 float span=(shot==0?.29f:.41f)/fps;
 Camera c0=lensAt(shot,local-span);
 auto put=[&](v pos,v last,float size,float brightness,float alpha,int kind,float angle){
  if(pos.y>.035f||pos.y<-9.4f||alpha<=.008f)return;
  float px,py,z,r;
  if(!cam.project(pos,px,py,z))return;
  float dia=size*cam.lens/z;
  float blur=cam.lens*cam.aperture*abs(1.f/cam.focus-1.f/z);
  r=sqrtf(dia*dia+blur*blur+.165f);
  if(r<.39f||r>.19f*w)return;
  float fall=(dia*dia)/(r*r);
  if(fall<.007f)return;
  float k=step(.017f,-.11f,pos.y)*step(.027f,.15f,z);
  float a=alpha*fall*k*expf(-.124f*z);
  if(a<.0025f)return;
  float qx,qy,qz;
  if(!c0.project(last,qx,qy,qz))return;
  float tr=step(1.8f,8.f,r);
  float stretch=kind==1?.8f+1.21f*abs(sinf(angle)):1.f+tr*(.23f+.125f*sinf(angle));
  float dx=clamp(px-qx,-.12f*w,.12f*w),dy=clamp(py-qy,-.12f*h,.12f*h);
  v bright=v(.577f,.787f,.874f)*(.56f+.69f*step(-6.f,-.32f,pos.y));
  if(kind==1)bright=v(.31f,.376f,.34f)*(.41f+.68f*rand01(unsigned(9*size)));
  tracks.push_back({px,py,z,r,brightness,sat(a),dx,dy,stretch,kind,angle,bright});
 };
 float t=T;
 // Diffuse detritus and far specks, following the same pressure wave at all depths.
 Rng r(4203);
 int density=quality?52300:18000;
 for(int i=0;i<density;i++){
  v p(r(-6.3f,6.3f),r(-6.61f,.84f),r(-4.6f,17.f));
  float a=r()*tau,sz=r();
  float k=r(),speed=r(.019f,.138f);
  float m=sn(p*.73f);
  float size=.0004f+.0053f*fifth(sz);
  bool silt=i%5==0;
  v dp= v(.063f,-.022f+(silt?-.033f:speed),.068f);
  v pos=p+dp*T+v(.23f*m,.117f*sin(.91f*t+a),-.087f*cos(.66f*t-a));
  float shadow=sat(.42f+.58f*no(p.x*1.45f+.138f*t,p.z*1.61f-.115f*t));
  float a0=(.324f+.471f*k);
  v last=pos-dp*span;last.y-=.105f*cosf(.91f*t+a)*span;
  put(pos,last,size,.21f+.46f*shadow,a0,silt?1:2,a+t*.31f);
 }
 // Trails of entrained air in the trough, released from small pockets.
 int clumps=shot==0?190:96;
 for(int i=0;i<clumps;i++){
  float a=r()*tau;
  float kick=step(2.78f,.13f,t),k=r(.17f,.87f);
  v p(r(-3.1f,3.1f),r(-4.78f,-1.23f),r(-2.88f,8.3f));
  if(i<17)p=v(-.58f+.5f*r.normal(),-1.41f+.44f*r.normal(),-2.6f+.37f*r.normal());
  if(i>=17&&i<23)p=v(-1.3f+.59f*r.normal(),-4.56f+.42f*r.normal(),2.13f+.87f*r.normal());
  float spin=r.s()*1.72f,sigma=r(.037f,.34f);
  int count=int(r(21,179)*(quality?1.f:.63f));if(shot==0)count*=3;
  if(shot==2){count=count/3;p.z+=4.9f;}
  for(int j=0;j<count;j++){
   float sz=r(),b=r(),velocity=r(.016f,.185f);
   float radius=.00061f+.00323f*sq(sz)+.00898f*sq(fifth(sz));
   float delay=r(-.49f,.79f);
   float active=t+delay;
   float u=r.normal()*sigma,ys=r.normal()*(sigma*.89f),zs=r.normal()*sigma;
   float B=spin*active;
   float speed=.109f+velocity+.33f*sz+.042f*sin(a+B);
   v pos=p+v(u*(1+.13f*active)+.059f*sinf(u*14+1.07f*B+a),ys+active*speed+zs*sin(B),zs+ys*cos(B));
   pos+=v(.085f,.047f,.076f)*active;
   float wave=(p.y+2.45f)*.5f+.25f*sinf(3.73f*t+a);
   v vel=v(.12f+spin*.107f*cosf(u*14+1.07f*B+a),speed+zs*cosf(B)*spin,-ys*sinf(B)*spin+.076f);
   if(shot==0){
    float ph=b*7.51f+a,run=active*3.63f+ph;
    pos+=v(.12f*sinf(run),.148f*cosf(run),.19f*sinf(1.07f*run));
    vel+=v(.47f*cosf(run),-.5f*sinf(run),.72f*cosf(1.07f*run));
   }
   if(i<17){
    pos+=v(.19f,-1.72f,.62f)*step(-.27f,1.26f,active);
    vel+=v(.19f,-1.72f,.62f)*(step(-.27f,.42f,active)*step(1.26f,.42f,active));
   }
   float alpha=(shot==0?.794f:.741f)*step(-.58f,-.08f,active);
   float power=r(.196f,.94f)+.42f*sz;
   if(T>2.f&&i>=45)alpha*=step(8.f,1.61f,T);
   put(pos,pos-vel*span,radius,power,alpha,0,a+u*11+t*spin);
  }
 }
 vector<v> src=img;
 sort(tracks.begin(),tracks.end(),[](const auto &a,const auto &b){return a.z>b.z;});
 // A few shutter-time samples on the shortest streaks prevent linear pinpoints.
 for(const auto& t:tracks){
  float streak=len(t.u,t.vv);
  int count=clamp(int(.99f+streak/(.39f+min(.81f,t.r*.22f))),1,quality?111:48);
  float itr=1.f/count;
  Track dot=t;dot.alpha=1.f-powf(max(0.f,1-t.alpha),itr);
  for(int j=0;j<count;j++){
   float k=(.5f+j)*itr-.5f;
   float cx=t.x+t.u*k,cy=t.y+t.vv*k,R=t.r;
   int x0=max(0,int(cx-R-.86f)),x1=min(w-1,int(cx+R+.97f)),y0=max(0,int(cy-R-.86f)),y1=min(h-1,int(cy+R+.97f));
   for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
    int index=y*w+x;
    if(zf[index]+.018f<t.z)continue;
    float u=(x+.5f-cx)/R,vv=(y+.5f-cy)/R;
    grain(img[index],src[index],u,vv,dot,src,x,y,R*.94f);
   }
  }
 }
}

