#pragma once
#include "raster.hpp"
// Froxel pairs store accumulated scattering and surviving radiance, at equal
// intervals in log view-space depth. Dense drifting pockets remain anchored to
// the weather and are intersected by both direct and reflected rays.
struct Air {V s;float tr;};
inline Air blend(const Air&a,const Air&b,float u){return {ler(a.s,b.s,u),ler(a.tr,b.tr,u)};}
struct AirGrid {
 int nx,ny,nz;
 vector<Air> g;
 float m,wx,wy;
 float flash=0;
 static float shaft(V p){
  float x=p.x-(67-p.y)*.154f-crest(p.z);
  float spread=9.f+max(0.f,67.f-p.y)*.18f;
  return sm(spread,2.f,abs(x));
 }
 Air sample(int k,int x,int y)const{return g[(k*ny+y)*nx+x];}
 Air get(float x,float y,float d)const{
  float a=x*wx,b=y*wy,c=min(nz-1.05f,logf(1.f+d)*m);
  int i=int(a),j=int(b),k=int(c);
  a-=i;b-=j;c-=k;
  return blend(
   blend(blend(sample(k,i,j),sample(k,i+1,j),a),blend(sample(k,i,j+1),sample(k,i+1,j+1),a),b),
   blend(blend(sample(k+1,i,j),sample(k+1,i+1,j),a),blend(sample(k+1,i,j+1),sample(k+1,i+1,j+1),a),b),c);
 }
 void build(bool reflection){
  nx=reflection?103:(Q?224:130);ny=int(nx*float(H)/W)+2;nz=reflection?25:Q?54:36;
  g.resize(nx*ny*nz);
  wx=(nx-1.001f)/W;wy=(ny-1.001f)/H;m=(nz-1)/logf(680.f);
  flash=.43f*bell(T,14.108f,.062f)+.18f*bell(T,14.314f,.17f)+.068f*bell(T,5.25f,.18f);
  #pragma omp parallel for schedule(dynamic,2)
  for(int y=0;y<ny;y++){
   for(int x=0;x<nx;x++){
    V ray=eye.ray(x/wx,y/wy);
    V origin=eye.o;
    if(reflection){origin.y=-origin.y;ray.y=-ray.y;}
    float klen=len(ray);
    V d=ray*(1.f/klen);
    Air a={V(),1.f};
    g[y*nx+x]=a;
    float old=0;
    for(int k=1;k<nz;k++){
     float z=expf(k/m)-1;
     V p=origin+ray*((z+old)*.5f);
     float h=max(0.f,p.y);
     float low=expf(-.46f*h);
     float roll=fb3(V((p.x+5.4f*T)*.073f,h*.23f,p.z*.086f+T*.179f));
     float sheet=sm(-.41f,.96f,roll);
     float layered=n3(V((p.x+7.23f*T)*.028f,h*.051f,p.z*.037f));
     float cloud=sm(-.38f,.74f,layered);
     float density=.0028f+.0059f*sheet+.0098f*cloud+low*(.0047f+.023f*sq(sheet));
     density*=1.f-.51f*sm(8.f,43.f,h);
     if(h>130)density*=.4f;
     float day=shaft(p);
     float glow=.19f+.67f*day+.51f*cloud+.16f*sheet+.21f*low;
     glow*=.75f+.64f*sm(-.05f,.79f,d.y)+.31f*sm(.01f,.84f,d.z);
     glow*=.98f+flash-.58f*sm(2.f,32.f,h)*(1-day);
     float torn=sm(.22f,.88f,fb3(V((p.x+2*T)*.081f,p.y*.061f,p.z*.052f))+.36f*layered);
     float hide=sm(13.81f,11.23f,T);
     float veil=sm(31.f,71.f,z)*sm(1.f,16.f,p.y);
     density+=hide*veil*(.013f+.009f*torn);
     glow+=torn*day*(.32f+.2f*sm(3,27,p.y));
     if(h>10.f){
      float swell=.31f+.27f*nf(p.x*.19f+T*.53f,p.z*.19f)+.168f*nf(p.x*.38f+T*.83f,p.z*.42f);
      float dust=sm(1.76f,.29f,abs((p.x-crest(p.z)-(67-h)*.111f)*.097f));
      glow+=dust*swell*sm(8.f,38.f,h)*1.33f;
     }
     float trans=expf(-density*(z-old)*klen);
     a.s+=V(.131f,.176f,.179f)*((1-trans)*a.tr*glow);
     a.tr*=trans;
     g[(k*ny+y)*nx+x]=a;
     old=z;
    }
   }
  }
 }
} air,waterair;
V sky(V d){
 float c=fb3(d*3.91f+V(.31f*T,.5f,T*.14f));
 float r=fb3(d*10.3f+V(T*.89f,.13f*c,T*.23f));
 float lit=.64f+.34f*c+.16f*r;
 return V(.79f,.97f,1.03f)*max(.12f,lit)*(.56f+1.4f*sm(.02f,.72f,d.y))*(1+air.flash);
}
inline V grade(V c){
 // A low-key, overcast negative. Local chroma stays in the exposure roll-off.
 float l=dot(c,V(.252f,.683f,.065f));
 float ev=(shot==4?.79f:shot==3?.95f:1.21f);
 c=c*V(.908f,1.f,1.071f)*ev;
 c=ler(V(l*ev),c,.89f);
 auto toe=[](float x){
  x=max(0.f,x);
  float y=x*(1.89f*x+.288f)/(x*(1.74f*x+.913f)+.204f);
  return min(.994f,.012f+powf(sat(y),.572f)*.981f);
 };
 return {toe(c.x),toe(c.y),toe(c.z)};
}
inline float tone(float x){return sat(x);}

