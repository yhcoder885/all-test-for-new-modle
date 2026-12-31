#pragma once
#include "spectra.h"
#include "cliff.h"

struct Surge{
 float g;
 const Spectra& sp;
 float distance()const{return (16.835f-g)*43.5f;}
 struct Column {
  float x,h,z0,curl,tip;
 };
 Column section(float x)const{
  // The shoulder of the front refracts around submerged rock at the left,
  // while the right-hand lobe shoals and peels first.
  float y=x+7*g;
  float swell=fb(.00422f*y-12.1f,.043f*g,4);
  float scale=1.f+.14f*swell+.18f*bell((x-125)/130)-.24f*bell((x+270)/139);
  float h=mix(152.f,211.f,smooth(1.f,12.3f,g))*scale;
  float z0=distance()-.154f*x+21.4f*noise(.0107f*x+13.4f,g*.04f)+6.1f*noise(.042f*y,.063f*g)-3.7f;
  float curl=sat(.23f+.84f*smooth(1.6f,16.f,g)+.15f*fb(.0085f*y-11.f,.07f*g,3));
  float tip=.18f*fb(.0123f*y-16.87f,.135f*g+6.4f,4);
  return {x,h,z0,curl,tip};
 }
 // s runs along the trough, up the convex face and back over the overturning lip.
 static V profile(Column c,float s){
  float x=c.x,h=c.h;
  float y1=.90f*s+.20f*s*s;
  float round=smooth(.78f,1.25f,s);
  float y=h*mix(y1,.978f-2.74f*sq(s-1.f),round);
  float mouth=smooth(.34f,1.f,s);
  float dz=-.123f+.328f*(1.f-expf(-5.3f*s))+.24f*s-.21f*s*s;
  dz-=mouth*(.22f+c.curl*.28f);
  dz+=smooth(.932f,1.31f,s)*.97f;
  dz+=c.tip*(.15f+mouth*.59f);
  return {x,y,c.z0+h*dz};
 }
 V large(Column c,float s)const{
  V p=profile(c,s);
  float y=p.y-6.1f*g;
  float strain=smooth(-.02f,.33f,s)+smooth(.65f,1.f,s);
  float form=fb(.022f*c.x+.033f*g,y*.0104f+.27f,4,.48f);
  float bulge=fb(.043f*c.x+4.12f,y*.031f+4.88f,3,.5f);
  float crest=fb(.15f*c.x-.21f*g,s*.1f+.36f*g,3);
  p.z+=(1.f+strain)*(form*3.67f+bulge*1.24f);
  p.y+=(form*4.38f+bulge*2.87f+crest*1.83f)*smooth(.52f,1.f,s);
  p.x+=3.7f*strain*noise(c.x*.0138f+8.19f,y*.0098f);
  return p;
 }
 Vertex makeWave(Column c,float s)const{
  V p=large(c,s);
  float u=c.x+.77f*g,v=c.h*s-6.37f*g;
  auto a=sp.swell.get(u*.85f+71.7f,-v+27.63f);
  auto b=sp.chop.get(u*.81f+16.3f,-v*.77f);
  float w=smooth(.01f,.31f,s),fold=smooth(.56f,1.f,s);
  float f=1.2f+fold*1.79f;
  p+=V(a.off.x,-a.off.z,-a.off.y)*f;
  p+=V(b.off.x,-b.off.z,-b.off.y)*(1.82f+fold*2.17f);
  return {p,V(0),V(s,a.foam*.76f+b.foam*.77f,0.f)};
 }
 Vertex sea(float x,float z)const{
  auto a=sp.swell.get(x,z);
  auto b=sp.chop.get(x,z);
  auto c=sp.capillary.get(x,z);
  float against=bell((x-LBASE.x)/19.f)*bell((z-LBASE.z)/13.f);
  float north=bell((x+29)/19.f)*bell((z-31)/12.f);
  float flood=smooth(8.5f,14.22f,g);
  float swell=smooth(55.f,-13.f,distance()-z-.14f*x);
  float rusher=against*(.47f+flood*1.2f)+north*.93f;
  V v=a.off*(1.f+rusher*.4f)+b.off*(1.16f+rusher*.65f)+c.off*1.36f;
  float rough=1.f+smooth(9.f,16.f,g)*.64f;
  V p=V(x,-.15f,z)+v*rough;
  p.y+=rusher*fb(x*.09f+6.3f,z*.111f+.81f*g,3);
  p.y+=swell*(4.81f+4.6f*noise(x*.087f,z*.079f+g*.7f));
  float foam=a.foam+b.foam*.64f+c.foam*.22f;
  return {p,V(0),V(-2.f,foam,rusher*.57f+swell*.78f)};
 }
 void groundMesh(Mesh& m,const Film& f)const{
  // Airy back field covers the radial edge of the denser local patch.
  int r=f.quality?1:0;
  int nx=r?678:291,ny=r?376:168;
  if(f.shot==3){nx=r?498:207;ny=r?301:132;}
  if(f.shot==4){nx=240;ny=124;}
  m.v.reserve((nx+1)*(ny+1));int base=m.v.size();
  float far=max(167.f,distance()+48.f);
  float logK=logf(far/6.f);
  m.grid(nx,ny,[&](int ix,int iy){
   float a=float(ix)/nx*2-1,b=float(iy)/ny;
   float z=6.f*expf(logK*b);
   float x=a*(z*1.19f+1.4f);
   if(f.shot==3){x=LBASE.x+37.f*a;z=64.f+b*103.f;}
   return sea(x,z);
  },WATER);
  m.normals(base,nx,ny);
 }
 void wallMesh(Mesh& m,const Film& f)const{
  bool q=f.quality;
  int nx=q?1040:462,ny=q?467:229;
  if(f.shot==3){nx=q?618:321;ny=q?307:141;}
  if(f.shot==4){nx=q?820:354;ny=q?494:223;}
  int base=m.v.size();
  vector<Column> cols(nx+1);
  for(int i=0;i<=nx;i++){
   float a=2.f*i/nx-1;
   float x=625.f*a+679.f*a*a*a*a*a;
   if(f.shot==3)x=19.f+66.f*a+185.f*a*a*a*a*a;
   if(f.shot==4)x=187.f*a+591.f*a*a*a*a*a;
   cols[i]=section(x);
  }
  m.grid(nx,ny,[&](int x,int y){return makeWave(cols[x],mix(-.117f,1.297f,float(y)/ny));},WATER);
  m.normals(base,nx,ny);
 }
 // A local upright shoulder overtakes the big front on the rocks. Both
 // scales retain their own orbit speed while the camera falls beneath them.
 Column blow(float x,float t)const{
  float h=39.74f+7.31f*noise(x*.046f+.18f*t,71.31f)+3.89f*fb(x*.092f+.27f*t,t*.13f+9.7f,3);
  float tip=fb(x*.059f+.37f*t,-11.27f+.57f*t,3);
  float z=7.3f+(1.634f-t)*39.21f-x*.263f+3.71f*noise(x*.0351f+.26f*t,9.41f)+tip*.86f;
  return {x,h,z,.5f+.18f*tip,tip};
 }
 V impact(Column c,float s,float t)const{
  float lift=cubic(sat(s*.88f));
  float head=smooth(.54f,.98f,s);
  float roll=smooth(.93f,1.29f,s);
  float y=c.h*mix(s+.09f*lift,1.012f-.93f*sq(s-1.03f),head);
  float z=c.z0+c.h*(.023f+.36f*(1.f-expf(-5.f*s))-.6f*head+.69f*roll-.29f*smooth(.8f,-.17f,s));
  float curl=fb(c.x*.097f+t*.064f,y*.081f-.73f*t+.042f*c.x,4);
  float r=fb(c.x*.33f+t*.16f,y*.191f-.89f*t,3);
  return {c.x+.91f*curl,y+head*(.89f*r+.68f*curl),z+2.27f*curl+.83f*r};
 }
 void impactMesh(Mesh& m,const Film& f)const{
  int nx=f.quality?602:319,ny=f.quality?391:172,base=m.v.size();
  vector<Column> cols(nx+1);
  for(int i=0;i<=nx;i++){
   float x=2.f*i/nx-1.f;
   cols[i]=blow(62.f*x+94.f*x*x*x,f.t);
  }
  m.grid(nx,ny,[&](int x,int y){
   float s=mix(-.17f,1.33f,float(y)/ny);
   V p=impact(cols[x],s,f.t);
   auto a=sp.chop.get(p.x+.64f*f.t,-p.y+3.7f*f.t);
   auto b=sp.capillary.get(p.x-.27f*f.t,-p.y+2.14f*f.t);
   V d=a.off*1.59f+b.off*1.81f;
   p+=V(d.x,-d.z,-d.y);
   float whiten=smooth(.34f,.91f,s+.13f*noise(.6f*p.x,-.34f*p.y+.47f*f.t));
   return Vertex{p,V(0),V(s,.76f*a.foam+.44f*b.foam+.19f*whiten,.73f*whiten)};
  },WATER);
  m.normals(base,nx,ny);
 }
 // Bore overtops the stone landing. Waves and cascades are continuous in local time.
 void runup(Mesh& m,const Film& f)const{
  int nx=f.quality?358:148,ny=f.quality?468:215;
  if(f.shot==1){nx=f.quality?218:104;ny=f.quality?282:154;}
  int base=m.v.size();
  m.grid(nx,ny,[&](int ix,int iz){
   float x=ix*7.f/nx-3.5f,z=iz*10.47f/ny-1.60f;
   float t=f.g;
   float ground=7.07f+(.5f+(z+2.f)/.585f)*.116f;
   float front=(.72f-t)*4.37f+(z-3.06f)*.69f+.24f*fb(z*1.89f-t,t*.64f);
   float h=smooth(-.2f,.23f,x-front)*smooth(3.83f,1.52f,x-front);
   float phase=(x-front)*1.3f+z*.3f;
   float froth=bell((x-front-.21f)/.48f);
   float eta=fb(phase*3.79f,z*2.1f+1.7f*t,4);
   auto a=sp.capillary.get(x+t*1.55f,z+.87f*t);
   auto b=sp.ripple.get(x+t*1.48f,z+.78f*t);
   float level=ground-.124f+.132f*h+.012f*eta+.074f*froth;
   V p=V(x,level,z)+a.off*(.48f+.51f*h)+b.off*(1.16f+.32f*h);
   float bubbles=.52f*froth+.27f*h;
   return Vertex{p,V(0),V(-3.f,a.foam*.38f+b.foam*.44f,bubbles)};
  },WATER);
  m.normals(base,nx,ny);
 }
};
