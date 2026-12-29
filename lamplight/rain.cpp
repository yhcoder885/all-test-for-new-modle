#include "field.h"
#include "air.h"
#include "house.h"
#include "water.h"
void render(int f){
 cam=rainy(T);nextCam=rainy(T+1/60.f);
 F g=surge(T),open=ss(8.18f,11.56f,T)*ss(15.43f,13.42f,T);
 F end=ss(14.74f,16.31f,T);
 clear({138,151,154});house::geometry();rush::blades();
 air::fog<false>(T,sweep(T),g,end+.057f*bell((T-4.08f)*1.82f),open);
 optics(mix(1.51f+.6f*ss(1.1f,3,T),16.f,ss(9.31f,12,T)),3.91f,.49f,.84f);
 house::glow(open);
 water::downpour(T,sweep(T),g);water::wetGlass(f);
 if(end>0)for(C &c:result)over(c,C(212,216,203),end);
 finish(f,4.35f,.116f,0,1.046f);
}
