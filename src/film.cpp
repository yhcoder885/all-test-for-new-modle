#include "nave.h"
#include "boat.h"
#include "migration.h"
#include "lens.h"
namespace film{
void render(int f){
 frame=f;t=f/F(fps);eye=camera(t);stage=sequence(t);
 Stop st;
 swell::move(t);animate();migration::leviathan(t);rt::update();st.mark("waves");
 air::transmit();air::march();st.mark("haze");
 image.resize(W,H);display.resize(W*H*3);
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  V d=eye.ray(i+.5f,j+.5f);
  image(i,j)=shade(eye.pos,d,1/eye.fl);
 }
 st.mark("trace");
 lens::sensor();st.mark("contacts");
 lens::focus();st.mark("depth of field");
 lens::glass();st.mark("diffusion");
 lens::develop();
 st.mark("lens");
}
int run(int argc,char**argv){
 if(argc<2)return 1;
 W=getenv("WIDTH")?atoi(getenv("WIDTH")):1080;H=W/2;
 fps=getenv("FPS")?atoi(getenv("FPS")):30;
 quick=getenv("DRAFT")!=nullptr;
 profile=getenv("PROFILE");
 init_noise();rt::init();swell::init();
 Stop st;
 lockers();bathingHall();rt::setup();st.mark("geometry");
 bake(quick?"out/draft4.cache":"out/light4.cache",quick);
 air::mapShadows();wear::generate();st.mark("materials");
 for(int i=1;i<argc;i++){
  int f=lroundf(atof(argv[i])*fps);
  auto a=clock();
  render(f);
  char path[128];sprintf(path,"out/a%04d.ppm",f);
  auto file=fopen(path,"wb");
  fprintf(file,"P6\n%d %d\n255\n",W,H);
  fwrite(display.data(),1,display.size(),file);fclose(file);
  fprintf(stderr,"shot %.3f (%d) cpu %.3f\n",t,f,(clock()-a)/double(CLOCKS_PER_SEC));
 }
 return 0;
}
}
int main(int argc,char**argv){return film::run(argc,argv);}
