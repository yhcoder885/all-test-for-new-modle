#include "rime.h"

void render(int f) {
    static bool first=true;
    if(first){crust::shape();first=false;}
    cam=climbCam(T);
    nextCam=climbCam(T+1/60.f);
    F g=gale(T),s=stormFlow(T);
    clear({201,214,229});
    crust::shift(T,s,g);
    crust::skylightField(T,s);
    crust::surface(T,g);
    crust::crystal();
    suspension::volume(T,s,g);
    suspension::drapery(T,s,g);
    optics(2.65f,1.13f,.34f,.48f);
    flurry::veil(T,s,g);
    rime::lens(T);
    finish(f,4.1f,.115f,ss(10.62f,11.8f,T),1.024f);
}
