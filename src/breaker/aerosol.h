#pragma once
#include "spray.h"
// Volume field sampled in camera space with world-space noise. The beam is
// integrated along each viewing ray using the closest section of its cone.
struct Air {
 const Paint& paint;
 const Film& f;
 const Camera& cam;
 float g;
 V ray;
 Air(const Paint& p):paint(p),f(p.f),cam(p.cam),g(f.g),ray(yaw(lampAngle(g))){}
 V lens(V d,float z,V c)const{
  V source=LAMP-cam.p;
  float dist=len(source);V to=source/dist;
  float cosA=max(.1f,dot(d,cam.front));float limit=z/cosA;
  float illumination=paint.lantern(-to);
  if(limit>dist-4.2f){
   float k=len2(d-to);
   float norm=dist*dist;
   float glow=(.16f+.72f*illumination)*(1-smooth(14.36f,14.87f,g));
   float field=expf(-k*norm*.023f)*.091f+expf(-k*norm*.0027f)*.021f+expf(-k*norm*.112f)*.211f;
   c+=glint*(glow*field);
   float facing=smooth(.976f,.999f,dot(ray,unit(V(-to.x,0,-to.z))));
   if(facing>.001f){
    float halo=expf(-k*norm*.0091f)*.161f+expf(-k*norm*.002f)*.044f;
    c+=V(.98f,.631f,.336f)*(glow*halo*facing);
   }
  }
  // Solve the horizontal crossing of the moving beam, then sample through
  // the footprint. A shallow beam remains visible in dense rain.
  float den=ray.x*d.z-ray.z*d.x;
  float u=den==0?0.f:(source.z*d.x-source.x*d.z)/den;
  if(u>0.f&&u<269.f){
   float t=dot(source+ray*u,d);
   float radial=len(source+ray*u-d*t);
   float r=1.22f+u*.096f;
   if(radial<r*3.f&&t>0&&t<limit+r*1.47f){
    float weight=smooth(-1.47f*r,.87f*r,limit-t)*smooth(.014f,.17f,fabsf(den));
    V q=cam.p+d*t;
    float texture=.79f+.41f*fb3((q+V(9.61f*g,-g,g))*V(.16f,.36f,.13f),4);
    float hotspot=bell(radial/r)*.91f+bell(radial/(2.41f*r))*.22f;
    float phase=sq(.5f-.5f*dot(d,ray));
    float shadow=smooth(2.02f,4.73f,u)*expf(-u*.0307f);
    c+=V(.94f,.593f,.335f)*(shadow*weight*texture*(.38f+.89f*phase)*hotspot*.59f);
   }
  }
  return c;
 }
 void process(Image& im){
  int w=im.w,h=im.h;
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){
   int i=y*w+x;
   V d=cam.dir(x+.5f,y+.5f);
   V c=im.pix[i];
   float depth=im.depth[i];
   if(f.shot>0&&f.shot<4)c=lens(d,depth,c);
   im.pix[i]=c;
  }
 }
};
