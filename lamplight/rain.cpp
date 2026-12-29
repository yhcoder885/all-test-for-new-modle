#include "field.h"
#include "rainlight.h"
#include "house.h"
#include "water.h"
Camera inRain(F t){
 Camera c=rainy(t);
 F aim=6.08f*rad*ss(2.76f,.06f,t)+.391f*rad*bell((t-11.92f)*1.61f);
 V fw=c.fw*cosf(aim)+c.top*sinf(aim),top=c.top*cosf(aim)-c.fw*sinf(aim);
 c.fw=fw;c.top=top;
 return c;
}
void render(int f){
 cam=inRain(T);nextCam=inRain(T+1/60.f);
 F g=surge(T),open=ss(8.83f,11.87f,T)*ss(15.18f,13.5f,T);
 F end=ss(14.74f,16.31f,T);
 clear({106,119,122});house::geometry();rush::blades();
 rainlight::veil(g,open,end);
 F focus=mix(1.294f+1.54f*ss(.021f,2.44f,T)+.9f*ss(2.41f,4.f,T)-1.9f*ss(5.25f,6.02f,T),19.f,ss(8.56f,11.41f,T));
 rainlight::expose(focus,4.63f,.465f);
 house::glow(open);
 water::downpour(T,sweep(T),g);water::wetGlass(f);
 rainlight::grade();
 if(end>0)for(C &c:result)over(c,C(212,216,203),end);
 finish(f,4.02f,.117f,0,1.023f);
}
