#include "nave.h"
#include "boat.h"
#include "migration.h"
#include "mist.h"
#include "ebb.h"
#include "coverage.h"
namespace film{
void render(int f,bool stream){
 frame=f;t=f/F(fps);eye=camera(t);stage=sequence(t);
 Stop st;
 shutter::open(stream);
 swell::move(t);
 if(stage==2){strait::animate();st.mark("tide");}
 else{
  animate();migration::leviathan(t);rt::update();st.mark("waves");
  air::transmit();air::march();st.mark("haze");
 }
 image.resize(W,H);display.resize(W*H*3);
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  V d=eye.ray(i+.5f+shutter::jitter.x,j+.5f+shutter::jitter.y);
  image(i,j)=stage==2?strait::shore(eye.pos,d,1/eye.fl):shade(eye.pos,d,1/eye.fl);
 }
 st.mark("trace");
 lens::sensor();st.mark("contacts");
 coverage::refine();st.mark("coverage");
 shutter::expose();st.mark("shutter");
 lens::focus();mist::trace();st.mark("depth of field");
 lens::glass();st.mark("diffusion");
 lens::develop();
 st.mark("lens");
}
int chart(){
 puts("frame,seconds,shot,x,y,z,dx,dy,dz,right_x,right_y,right_z,focus,aperture,mm,exposure,translation_m_s,look_deg_s,rotation_deg_s,boatU,boatV,dropU,dropV");
 View prior=camera(-1.f/fps);
 for(int i=0;i<60*fps;i++){
  F s=F(i)/fps;
  View v=camera(s);
  F turnBoat=transferAngle(s);
  V a=v.screen(vessel(s)+turn(Y*.064f,Z,turnBoat));
  V b=v.screen(spline(s,ascending));
  F dp=length(v.pos-prior.pos)*fps;
  F dr=asinf(sat(.5f*length(v.fw-prior.fw)))*2*fps/rad;
  F sum=length2(v.fw-prior.fw)+length2(v.rt-prior.rt)+length2(v.up-prior.up);
  F rollrate=2.f*fps*asinf(sqrtf(sat(.125f*sum)))/rad;
  if(!i||sequence(s)!=sequence((i-1)/F(fps)))dp=dr=rollrate=0;
  printf("%d,%.6f,%d,%.5f,%.5f,%.5f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.4f,%.3f,%.2f,%.4f,%.4f,%.4f,%.4f,%.5f,%.5f,%.5f,%.5f\n",
   i,s,sequence(s),v.pos.x,v.pos.y,v.pos.z,v.fw.x,v.fw.y,v.fw.z,v.rt.x,v.rt.y,v.rt.z,v.focus,v.aperture,
   v.fl*36/W,v.exposure,dp,dr,rollrate,a.x/W,a.y/H,b.x/W,b.y/H);
  prior=v;
 }
 return 0;
}
int run(int argc,char**argv){
 if(argc<2)return 1;
 W=getenv("WIDTH")?atoi(getenv("WIDTH")):1080;H=W/2;
 fps=getenv("FPS")?atoi(getenv("FPS")):30;
 if(W<160||W%4||fps<1)return 64;
 if(string(argv[1])=="--chart")return chart();
 quick=getenv("DRAFT")!=nullptr;
 profile=getenv("PROFILE");
 bool stream=argc==4&&string(argv[1])=="--stream";
 init_noise();rt::init();swell::init();
 Stop st;
 wear::generate();st.mark("materials");
 int world=-1;
 int from=stream?atoi(argv[2]):1,last=stream?atoi(argv[3]):argc;
 int first=from;
 if(stream)while(first>max(0,from-4)&&sequence(F(first-1)/fps)==sequence(F(from)/fps))first--;
 for(int i=first;i<last;i++){
  int f=stream?i:lroundf(atof(argv[i])*fps);
  int scene=sequence(f/F(fps))==2;
  if(scene!=world){
   if(rt::world){rtcReleaseScene(rt::world);rt::world=nullptr;}
   moving.clear();building.clear();lamps.clear();patches.clear();
   countSamples=0;mesh=&building;
   if(scene==0){
    lockers();bathingHall();rt::setup();st.mark("geometry");
    bake(quick?"out/draft5.cache":"out/light5.cache",quick);
    air::mapShadows();st.mark("binding");
   }else{
    strait::gate();rt::setup();dawn::light();st.mark("coastline");
   }
   world=scene;
  }
  auto a=clock();
  render(f,stream);
  if(i<from)continue;
  FILE* file=stdout;
  if(!stream){
   char path[128];sprintf(path,"out/a%04d.ppm",f);
   file=fopen(path,"wb");if(!file)return 3;
   fprintf(file,"P6\n%d %d\n255\n",W,H);
  }
  if(fwrite(display.data(),1,display.size(),file)!=display.size())return 4;
  if(!stream)fclose(file);
  fprintf(stderr,"shot %.3f (%d) cpu %.3f\n",t,f,(clock()-a)/double(CLOCKS_PER_SEC));
 }
 return 0;
}
}
int main(int argc,char**argv){return film::run(argc,argv);}

