#include "ray.hpp"
#include "lens.hpp"

static vector<v> frame;
static vector<float> zbuffer;
static vector<unsigned char> pixels;
static v tonic(v p){
 float lum0=lum(p);v l=max(.0f,lum0);
 float air=shot==2?step(-.17f,.221f,lensClearance):float(!underwater);
 v q=ler(l,p,ler(.846f,.931f,air));
 q=positive(q*ler(v(.748f,.868f,1.002f)*1.51f,v(1.f,.934f,.864f)*1.153f,air));
 v t=q*(q*2.2f+.074f)/(q*(q*2.35f+.73f)+.14f);
 return rise(sat(t),.455f);
}
static void grade(){
 #pragma omp parallel for schedule(static)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
  int k=y*w+x;v c=tonic(frame[k]);
  for(int j=0;j<3;j++)pixels[3*k+j]=clamp(int(c[j]*255.f+.5f),0,255);
 }
}
static void process(int index){
 static const float start[]={0.f,2.f,7.f,11.f};
 local=(index+.5f)/fps;
 T=local+start[shot];
 surfaceSun=unit(v(.235f,.244f,1));
 cam=lensAt(shot,local);
 lensClearance=cam.eye.y-topSurface(T,cam.eye.x,cam.eye.z);
 crossing=shot==2&&abs(lensClearance)<.259f;
 sourceLens=cam;
 int nPass=crossing?2:1;
 for(int pass=0;pass<nPass;pass++){
 bool wet=crossing?pass==0:lensClearance<0;
 if(crossing){
  float dif=step(.261f,.12f,abs(lensClearance));
  float t=topSurface(T,cam.eye.x,cam.eye.z);
  float target=wet?min(-.094f,min(sourceLens.eye.y,t-.08f)):max(.109f,max(sourceLens.eye.y,t+.092f));
  cam.eye.y=ler(sourceLens.eye.y,target,dif);
  if((wet&&cam.eye.y>-.043f)||(!wet&&cam.eye.y<.045f))cam.eye.y=target;
 }
 fogPass(wet);
 // Underwater extinction removes subpixel detail away from the surface.
 // Spend four rays on emergence and the cable-and-water skyline.
 int ns=(quality>1&&(!wet||crossing||shot!=2||local>=1.97f))?4:1;
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
  int k=x+w*y;
  float line=crossing?waterline(x+.5f):0.f;
  float air=crossing?step(-.036f*h,.032f*h,line-y):1.f;
  if(crossing&&(wet?air>=.99999f:air<=.00001f))continue;
  v total=v();float dep=0;
  for(int a=0;a<ns;a++){
   v c;float d;
   const float rx[]={.39f,.875f,.127f,.625f},ry[]={.125f,.375f,.631f,.873f};
   sceneRay(x+(ns==1?.5f:rx[a]),y+(ns==1?.5f:ry[a]),c,d);total+=c;dep+=d;
  }
  if(!wet&&crossing&&air<.99999f){
   frame[k]=ler(frame[k],total/float(ns),air);if(air>.5f)zbuffer[k]=dep/float(ns);
  }else{frame[k]=total/float(ns);zbuffer[k]=dep/float(ns);}
 }
 // Resolve high contrast silhouettes, cables and rapidly changing water glints.
 // No temporal history: the edges survive fast reveal without dragging a trail.
 if(quality==1&&!wet&&!crossing){
  const vector<v> src=frame;
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=1;y<h-1;y++)for(int x=1;x<w-1;x++){
   int j=y*w+x;
   float a=lum(src[j-1]),b=lum(src[j+1]),c=lum(src[j+w]),d=lum(src[j-w]),m=lum(src[j]);
   float lo=min(m,min(min(a,b),min(c,d))),hi=max(m,max(max(a,b),max(c,d)));
   float blend=step(.132f,.58f,(hi-lo)/(.065f+m));
   if(blend<=.01f)continue;
   static const float dx[]={.135f,.881f,.286f,.717f},dy[]={.714f,.284f,.137f,.863f};
   v tot=src[j];float dep=0;
   for(int k=0;k<4;k++){
    v sample;float dz;
    sceneRay(x+dx[k],y+dy[k],sample,dz);
    tot+=sample;dep+=dz;
   }
   frame[j]=ler(src[j],tot*.2f,blend);
  }
 }
 }
 cam=sourceLens;
 underwater=lensClearance<0;
 sprayVolume(frame,zbuffer);
 shutter(frame,zbuffer);
 if(!crossing)drift(frame,zbuffer);
 wetGlass(frame);
 grade();
 if(fwrite(pixels.data(),1,pixels.size(),stdout)!=pixels.size()){perror("rgb");exit(2);}
}
int main(int argc,char**argv){
 if(argc!=8){fprintf(stderr,"%s shot first end width height fps quality\n",argv[0]);return 1;}
 shot=atoi(argv[1]);int start=atoi(argv[2]),end=atoi(argv[3]);w=atoi(argv[4]);h=atoi(argv[5]);fps=atoi(argv[6]);quality=atoi(argv[7]);
 if(shot<0||shot>3||w<64||h<16||start<0||end<=start||!fps)return 2;
 initialize_noise();Scene scene;coast=&scene;
 auto before=omp_get_wtime();populate(scene);
 fprintf(stderr,"setup=%.3fs %dx%d @%d\n",omp_get_wtime()-before,w,h,fps);
 frame.resize(w*h);zbuffer.resize(w*h);pixels.resize(w*h*3);
 for(int i=start;i<end;i++){
  auto st=omp_get_wtime(); auto cpu=clock(); process(i);
  if(i==start||i==end-1||i%24==0)fprintf(stderr,"DEEP.%d.%04d: %.3f s cpu=%.3f\n",shot,i,omp_get_wtime()-st,double(clock()-cpu)/CLOCKS_PER_SEC);
 }
}

