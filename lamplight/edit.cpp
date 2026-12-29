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
constexpr int W=1920, H=804, P=W*H, N=P*3/2;
using Byte=uint8_t;
struct Take {
 string name; int begin, duration;
 vector<Byte> data=vector<Byte>(N);
 FILE* pipe=nullptr;
 void read(){
  if(!pipe){
   string cmd="ffmpeg -nostdin -loglevel error -xerror -threads 1 -i out/"+name+
     ".mp4 -map 0:v:0 -pix_fmt yuv420p -f rawvideo -";
   pipe=popen(cmd.c_str(),"r");
  }
  if(!pipe||fread(data.data(),1,N,pipe)!=N){
   fprintf(stderr,"Cannot decode the whole take %s\n",name.c_str());exit(1);
  }
 }
};
Take takes[]={{"rain",0,990},{"garden",942,840},{"snow",1734,708}};
Byte mixbuf[N],previous[N],output[N];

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
    // The clearings are connected by a thin veil of backlit vapour.
    int v=lround((f<1100?29:35)*pow(sin(t*3.141592654),2));
    for(int i=0;i<N;i++){
     int c=(mixbuf[i]*(256-w)+b[i]*w+128)>>8;
     int fog=i<P?207:(i<(P+P/4)?126:130);
     mixbuf[i]=Byte((c*(256-v)+fog*v+128)>>8);
    }
   }
   if(j==s.duration-1){
    if(pclose(s.pipe)!=0)return 3;
    s.pipe=nullptr;
   }
  }
  if(!set)return 4;
  int weight=f==0?0:f<942?34:f<1782?37:19;
  for(int i=0;i<N;i++)output[i]=Byte((mixbuf[i]*(256-weight)+previous[i]*weight+128)>>8);
  memcpy(previous,mixbuf,N);
  if(fwrite(output,1,N,stdout)!=N)return 2;
  if(f%120==0||f==2441)fprintf(stderr,"edit %d\n",f);
 }
}
