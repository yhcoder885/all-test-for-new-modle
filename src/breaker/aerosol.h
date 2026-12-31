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
  // The halo is partly in front of the lantern. Its path length changes
  // continuously as the sightline crosses the tower and the balcony.
  float column=smooth(dist-29.f,dist-1.9f,limit);
  if(column>0.f){
   float k=len2(d-to);
   float norm=dist*dist;
   float glow=column*(.121f+.639f*illumination)*(1-smooth(14.36f,14.87f,g));
   float field=expf(-k*norm*.023f)*.091f+expf(-k*norm*.0027f)*.021f+expf(-k*norm*.112f)*.211f;
   c+=glint*(glow*field);
   float facing=smooth(.976f,.999f,dot(ray,unit(V(-to.x,0,-to.z))));
   if(facing>.001f){
    float halo=expf(-k*norm*.0091f)*.161f+expf(-k*norm*.002f)*.044f;
    c+=V(.98f,.631f,.336f)*(glow*halo*facing);
   }
  }
  // Integrate scattered radiance along a sightline. No division by
  // the angle between beam and camera. In particular, the near end of a
  // cone passing close to the viewer cannot clip against a projected disk.
  float dotdr=dot(d,ray);
  float depth=dot(source,d), base=dot(source,ray);
  float vol=0.f,moment=0.f;
  int n=32;
  float end=min(limit,min(250.f,dist+149.f));
  float size=end/n;
  // More samples near the source when viewed from the side.
  float start=max(0.f,min(depth-.54f*dist,end));
  if(fabsf(dotdr)<.645f){
   end=min(end,depth+.61f*dist);
   size=(end-start)/n;
  }else start=0.f;
  V ortho=d-ray*dotdr,delta=ray*base-source;
  float aa=dot(ortho,ortho),bb=2*dot(ortho,delta),cc=dot(delta,delta);
  for(int j=0;j<n;j++){
   float t=start+(j+.5f)*size;
   float u=t*dotdr-base;
   if(u<1.93f)continue;
   float rad=1.34f+u*.080f;
   float h2=max(0.f,(aa*t+bb)*t+cc)/sq(rad);
   if(h2>22.f)continue;
   float core=.91f*expf(-h2)+.15f*expf(-.202f*h2);
   float v=core*smooth(1.93f,5.12f,u)*expf(-u*.0357f)*size/rad;
   moment+=v*t;vol+=v;
  }
  if(vol>.00002f){
   V q=cam.p+d*(moment/vol);
   float texture=.84f+.33f*fb3((q+V(9.61f*g,-g,g))*V(.16f,.36f,.13f),4);
   float phase=sq(.5f-.5f*dotdr);
   float response=vol/(1.72f+.48f*vol);
   float through=1.f-.72f*smooth(.858f,.996f,-dotdr);
   c+=V(.94f,.593f,.335f)*(response*texture*(.46f+.68f*phase)*.686f*through);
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
