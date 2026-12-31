#include "flora.hpp"
#include "clip.hpp"
#include "willow.hpp"
#include "cottage.hpp"
#include "surface.hpp"
#include "gust.hpp"
void frame(int frameNumber,float fps){
 F=frameNumber;dt=1.f/fps;localT=F*dt;T=mark[shot]+localT;
 eye=camera(localT);lastEye=camera(localT-dt*.48f);
 reflections=shot<=3;
 int nx=AA*W,ny=AA*H;
 mainview.start(nx,ny,false);
 if(reflections)mirror.start(max(96,W*2/3),max(42,H*2/3),true);
 auto t=omp_get_wtime();
 showScar();
 if(shot!=4){
  terrain();boardwalk();cottage();if(shot!=2)tree();
 }
 auto s=omp_get_wtime();
 meadow();
 mainview.flush();
 if(reflections)mirror.flush();
 auto f=omp_get_wtime();
 air.build(false);
 buildReflection();
 capture(false);
 if(shot==2){
  reflections=false;
  tree();mainview.flush();capture(true);
 }
 expose(false);
 if(shot==2)expose(true);
 auto l=omp_get_wtime();
 falls();loose();rain();sprayback();filter();
 vector<byte8> data(3*H*W);
 #pragma omp parallel for
 for(int i=0;i<H*W;i++){
   V c=grade(rgb[i]);
   data[i*3]=int(c.x*255+.5f);
   data[i*3+1]=int(c.y*255+.5f);
   data[i*3+2]=int(c.z*255+.5f);
 }
 fprintf(stderr,"fen %d:%d  static %.3f flora %.3f light %.3f lens %.3f total %.3f\n",shot,F,s-t,f-s,l-f,omp_get_wtime()-l,omp_get_wtime()-t);
 if(fwrite(data.data(),1,data.size(),stdout)!=data.size())exit(2);
}
int main(int argc,char **argv){
 if(argc!=8)return 1;
 shot=atoi(argv[1]);int first=atoi(argv[2]),last=atoi(argv[3]);
 W=atoi(argv[4]);H=atoi(argv[5]);
 float fps=atof(argv[6]);Q=atoi(argv[7]);AA=Q>0?2:1;
 initNoise();
 for(int i=first;i<last;i++)frame(i,fps);
 return 0;
}

