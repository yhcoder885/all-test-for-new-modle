#include "rime.h"

void render(int f) {
    static bool first=true;
    if(first){crust::shape();first=false;}
    cam=climbCam(T);
    nextCam=climbCam(T+1/60.f);
    F g=gale(T),s=stormFlow(T);
    clear({201,214,229});
    crust::shift(s,g);
    crust::skylightField(T,s);
    crust::surface(T,g);
    crust::crystal();
    crust::debris(T,g);
    suspension::volume(T,s,g);
    suspension::drapery(T,s,g);
    // Shift attention from the trail to the blowing curtain, then briefly
    // back to the nearer snow under the impact of the strongest gust.
    F focus=2.29f+1.28f*bell((T-2.56f)*1.73f)+1.71f*bell((T-6.49f)*1.38f)
           -.63f*bell((T-7.45f)*2.87f)-.36f*bell((T-4.25f)*1.31f);
    optics(focus,1.48f,.34f,.48f);
    flurry::veil(T,s,g,focus);
    rime::lens(T);
    finish(f,4.1f,.115f,ss(10.62f,11.8f,T),1.024f);
}
