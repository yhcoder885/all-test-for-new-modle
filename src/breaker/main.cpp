#include "optic.h"

void draw(const Paint& paint,Image& im){
 int w=im.w,h=im.h;
 #pragma omp parallel for schedule(dynamic,3)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
  int i=y*w+x;
  float depth;
  V c=paint.shade(x+.5f,y+.5f,depth);
  im.pix[i]=c;
  im.depth[i]=depth;
 }
}

void atmosphere(Paint& paint,Image& im,float fps){
 auto& f=paint.f;
 int shot=f.shot;
 if(shot>0&&shot<4){
  Air air(paint);
  air.process(im);
 }
 shutter(f,im,fps);
 Spray spray(paint);
 if(shot==0||(shot==1&&f.g<3.43f))spray.runup();
 if(shot==1||shot==2)spray.lip();
 if(shot>=1&&shot<=3){
  spray.sprayLine();
  spray.foot();
 }
 if(shot==4){
  spray.closeBreaker();
  spray.curtains();
 }
 if(shot>0)spray.spindrift();
 spray.composite(im);
 WetGlass glass(f);
 glass.apply(im);
}

int main(int argc,char** argv){
 if(argc!=8){
  fprintf(stderr,"breaker shot first end width height fps quality\n");
  return 2;
 }
 int shot=atoi(argv[1]),first=atoi(argv[2]),end=atoi(argv[3]);
 int w=atoi(argv[4]),h=atoi(argv[5]),q=atoi(argv[7]);
 float fps=atof(argv[6]);
 if(shot<0||shot>4||first<0||end<first||w<16||h<16||fps<1||fps>240)return 2;
 double started=now();
 RTCDevice dev=rtcNewDevice(omp_get_max_threads()==1?"threads=1":"threads=2");
 if(!dev){fprintf(stderr,"Could not create Embree device\n");return 3;}
 initNoise();initSpray();
 Mesh rocks;
 coast(rocks,shot,q);
 Spectra sp;
 sp.init();
 Image im(w,h);
 fprintf(stderr,"geometry %zu tris; prep %.2fs\n",rocks.f.size(),now()-started);
 for(int frame=first;frame<end;frame++){
  double start=now(),b=start,c=start;
  Film f(shot,(frame+.5f)/fps,q,w,h);
  f.cam=take(f);
  Mesh water;
  // Once the refracting volume fills every ray, submersion() is fully
  // opaque. Camera and turbulent fields keep evolving until the cut.
  if(shot!=4||f.t<1.48f){
   sp.update(f.g);
   Surge surge{f.g,sp};
   if(shot==0)surge.runup(water,f);
   else{
    surge.groundMesh(water,f);
    surge.wallMesh(water,f);
    if(shot==4)surge.impactMesh(water,f);
    if(shot==1&&f.g<4.56f)surge.runup(water,f);
   }
   Scene scene(dev);
   scene.add(rocks,1);scene.add(water,2);
   scene.build();
   Paint paint(f,scene,surge);
   b=now();
   draw(paint,im);
   c=now();
   atmosphere(paint,im,fps);
  }
  submersion(f,im);
  im.write(exposure(f.g));
  if(ferror(stdout)){rtcReleaseDevice(dev);return 4;}
  fprintf(stderr,"breaker %d/%d water %zu tris; mesh %.2f shade %.2f post %.2f total %.2fs\n",
    shot,frame,water.f.size(),b-start,c-b,now()-c,now()-start);
 }
 rtcReleaseDevice(dev);
}
