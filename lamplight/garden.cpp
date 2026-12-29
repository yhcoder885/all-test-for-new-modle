#include "orchardgrass.h"
#include "drift.h"
#include "petzval.h"
using namespace fieldwork;

struct Pull {F distance,stop;};
Pull lens(){
 // Focus moves in dioptres. The stem, seed head, knoll and drifting
 // silk take turns, with overlap while their distances are similar.
 F poppy=max(.735f,cam.local(study().p).z);
 F seedhead=max(1.055f,cam.local(samara::receptacle(T)).z);
 F last=max(.631f,cam.local(samara::follow(samara::crossing[size(samara::crossing)-1])).z);
 F focus=mix(1.f/(2.27f+.34f*T),1.f/poppy,ss(.79f,1.67f,T));
 focus=mix(focus,1.f/seedhead,ss(3.568f,4.269f,T));
 focus=mix(focus,1.f/9.46f,ss(4.958f,6.133f,T));
 focus=mix(focus,1.f/last,ss(11.911f,12.813f,T));
 F stop=8.61f-1.3f*ss(12.29f,13.33f,T)+3.76f*ss(1.36f,2.79f,T)*ss(4.31f,3.74f,T)+1.16f*ss(4.03f,4.58f,T)*ss(6.22f,5.41f,T);
 return {1.f/focus,stop};
}
void render(int f){
 static bool first=true;if(first){fieldwork::seed();first=false;}
 cam=garden(T);nextCam=garden(T+1.f/60);
 hillside();
 grasses();
 meadow();
 flotilla();
 eveningair::apply();
 Pull pull=lens();
 aperture::resolve(pull.distance,pull.stop);
 F hold=.174f*ss(1.31f,2.82f,T)*ss(3.947f,3.54f,T);
 hold+=.113f*ss(4.12f,4.54f,T)*ss(5.42f,4.97f,T);
 aperture::shutter(.43f-hold);
 aperture::exposure();
 finish(f,4.36f,.167f,0,1.01f);
}
