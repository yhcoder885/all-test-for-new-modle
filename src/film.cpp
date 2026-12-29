#include "nave.h"
#include "boat.h"
#include "shade.h"
namespace film {
Img<Sample> image;
vector<unsigned char> display;
inline F curve(F x){
 x=max(0.f,x);F u=x*(2.51f*x+.03f)/(x*(2.43f*x+.59f)+.14f);
 return 255.f*powf(sat(u),.455f);
}
void render(int f){
 frame=f;t=f/F(fps);eye=camera(t);stage=sequence(t);
 Stop st;
 swell::move(t);animate();st.mark("waves");
 air::transmit();air::march();st.mark("haze");
 image.resize(W,H);display.resize(W*H*3);
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  V d=eye.ray(i+.5f,j+.5f);
  image(i,j)=shade(eye.pos,d,1/eye.fl);
 }
 st.mark("trace");
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  auto a=air::read(i,j,image(i,j).depth);
  auto c=image(i,j).c*a.T+a.color;
  F rad=sq((i-W*.5f)/W)+sq((j-H*.5f)/W);
  c*=eye.exposure*(1-rad*.81f);
  int id=(i+j*W)*3;
  display[id]=curve(c.x);display[id+1]=curve(c.y);display[id+2]=curve(c.z);
 }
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
 bake(quick?"out/draft2.cache":"out/light.cache",quick);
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
