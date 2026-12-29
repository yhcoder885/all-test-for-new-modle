// Rebuild the two overlaps in the original 60 Hz timebase, before delivery encoding.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
using namespace std;
constexpr int W=1920, H=804, P=W*H, N=P*3;
using Byte=uint8_t;
struct Take {
 string name; int begin, duration;
 vector<Byte> data=vector<Byte>(N);
 FILE* pipe=nullptr;
 void read(){
  if(!pipe){
   string cmd="ffmpeg -nostdin -loglevel error -xerror -threads 1 -i out/"+name+
     ".mp4 -map 0:v:0 -pix_fmt yuv444p -f rawvideo -";
   pipe=popen(cmd.c_str(),"r");
  }
  if(!pipe||fread(data.data(),1,N,pipe)!=N){
   fprintf(stderr,"Cannot decode the whole take %s\n",name.c_str());exit(1);
  }
 }
};
Take takes[]={{"rain",0,990},{"garden",942,840},{"snow",1734,708}};
Byte mixbuf[N],previous[N],output[N];

float smooth(float t){t=clamp(t,0.f,1.f);return t*t*(3-2*t);}
float mist(float x,float y){
 int i=int(floorf(x)),j=int(floorf(y));
 auto n=[](int a,int b){
  unsigned h=28923u*a+318769u*b+77761;
  h^=h>>16;h*=0x7feb352du;h^=h>>15;h*=0x846ca68bu;h^=h>>16;
  return (h>>8)*(1.f/16777216.f);
 };
 float fx=smooth(x-i),fy=smooth(y-j);
 return (n(i,j)*(1-fx)+n(i+1,j)*fx)*(1-fy)+(n(i,j+1)*(1-fx)+n(i+1,j+1)*fx)*fy;
}
int main(){
 for(int f=0;f<2442;f++){
  bool set=false;
  for(auto &s:takes){
   int j=f-s.begin;
   if(j<0||j>=s.duration)continue;
   s.read();
   auto b=s.data.data();
   if(!set){memcpy(mixbuf,b,N);set=true;}
   else {
    double t=(j+.5)/48.;
    int w=lround(256*t*t*(3-2*t));
    // Warm daylight breaks through the rain from the skyline down.
    // Later, a moving front of powder catches the last seed in the air.
    float crest=sin(t*3.141592654);
    bool summer=f<1100;
    for(int y=0;y<H;y+=2)for(int x=0;x<W;x+=2){
     float u=x/float(W),a=y/float(H);
     float nx=u*3.11f-1.192f*t,ny=a*1.74f+t*.52f+u*.94f;
     float fog=.74f*mist(nx,ny)+.26f*mist(nx*2.75f+5,ny*2.71f);
     float lead=summer?(.14f-.23f*a+.063f*(u-.5f)):(.146f-.196f*u-.037f*a);
     float phase=lead+.208f*(fog-.5f);
     int k=clamp(w+int(256.f*(1.12f*crest*crest)*phase),0,256);
     int v=int(crest*crest*(summer?23:39)*(.36f+fog));
     const int sunlit[3]={summer?220:225,summer?121:125,summer?132:130};
     for(int q=0;q<3;q++){
      int i=y*W+x+q*P;
      for(int off:{0,1,W,W+1}){
       int p=i+off;
       int c=(mixbuf[p]*(256-k)+b[p]*k+128)>>8;
       mixbuf[p]=Byte((c*(256-v)+sunlit[q]*v+128)>>8);
      }
     }
    }
   }
   if(j==s.duration-1){
    if(pclose(s.pipe)!=0)return 3;
    s.pipe=nullptr;
   }
  }
  if(!set)return 4;
  int weight=f==0?0:f<942?23:f<1782?26:14;
  for(int i=0;i<N;i++)output[i]=Byte((mixbuf[i]*(256-weight)+previous[i]*weight+128)>>8);
  memcpy(previous,mixbuf,N);
  if(fwrite(output,1,N,stdout)!=N)return 2;
  if(f%120==0||f==2441)fprintf(stderr,"edit %d\n",f);
 }
}
