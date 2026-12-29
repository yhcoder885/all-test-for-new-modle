#define NO_MAIN
#include "path.h"
int main(){
 struct Shot{const char* name;Camera(*evaluate)(F);int start,size;};
 Shot shots[]={{"rain",inRain,0,990},{"garden",garden,942,840},{"snow",climbCam,1734,708}};
 puts("shot,source_frame,master_frame,seconds,x,y,z,yaw_deg,pitch_down_deg,roll_deg,focal_pixels,speed_m_s");
 for(const auto &s:shots){
  Camera prior=s.evaluate(-1.f/60);
  for(int i=0;i<s.size;i++){
   auto c=s.evaluate(i/60.f);
   printf("%s,%d,%d,%.8f,%.6f,%.6f,%.6f,%.5f,%.5f,%.5f,%.2f,%.5f\n",
          s.name,i,s.start+i,(s.start+i)/60.,c.pos.x,c.pos.y,c.pos.z,
          atan2f(c.fw.x,c.fw.z)/rad,-asinf(c.fw.y)/rad,atan2f(c.rt.y,c.top.y)/rad,
          c.focal,60*(c.pos-prior.pos).len());
   prior=c;
  }
 }
}
