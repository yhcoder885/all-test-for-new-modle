#include "flowers.h"
#include "drift.h"
using namespace fieldwork;
void grasses(){
 constexpr F space=.066f;
 for(int j=int((cam.pos.z-1)/space);j<486;j++){
 F d=j*space-cam.pos.z;
 if(d>14.5f)break;
 for(int i=int((-2-1.36f*d)/space);i<=int((2+1.36f*d)/space);i++){
 U id=key(i+531,j+66);Rng r{id};
 F x=space*(i+r()),z=space*(j+r());
 if(d>7+7.5f*r())continue;
 F y=earth(x,z);
 V base={x,y,z};
 V p=cam.local(base+up*.79f);
 if(p.z<-.5f||p.y<-.43f*p.z-.67f||p.y>.44f*p.z+.87f||abs(p.x)>.86f*p.z+1)continue;
 F k=breeze(x,z,T),light=rainshadow(x,z),patch=noise(x*1.4f,z*1.2f);
 F e=r(),phase=tau*r();
 F clear=ss(.86f,.34f,abs(x-.54f))*ss(3.18f,1.24f,abs(z-3.39f));
 F high=.61f+.14f*patch+.26f*r()+(e>.922f?.16f:0)-.45f*clear;
 F grain=e>.922f?1:.0f;
 F a=k*(.61f+.48f*r())+.055f*sinf(T*6.15f+phase);
 F az=.24f*r.s();
 F spread=.31f*r.s()+a;
 F warm=ss(.67f,.95f,e);
 C pigment=mix(C(60,78,34),C(151,115,54),warm)*((.54f+.68f*r())*(.88f+.29f*light));
 F width=grain?.00138f:.0047f+.0066f*r();
 V prev=base;C A=pigment*.28f;
 for(int m=1;m<=5;m++){
 F t=m*.2f;
 F u=t*t,turn=u*(.48f+.67f*t);
 V q=base+V{spread*turn,(high-.16f*sq(spread)*u)*t-.063f*(1-grain)*u*t,az*u};
 C color=pigment*(.146f+.69f*u+.293f*t+.21f*sinf(phase+t*5.73f));
 F shade=ss(.41f,.92f,t)*ss(.29f,.21f,abs(spread-.24f));
 color+=C(42,31,8)*(shade*(.32f+.85f*e));
 twig(prev,q,width*(1-.77f*sq(t-.2f)),width*(1-(grain?.41f:.985f)*sq(t)),A,color);
 prev=q;A=color;
 }
 if(grain){
 V blade={spread*.172f,.152f-.116f*abs(spread),az*.21f};
 C top=mix(C(146,112,58),C(289,226,137),r())*(.64f+.43f*light);
 twig(prev,prev+blade,.0017f,.0011f,pigment,top);
 int count=z<20?13:8;
 for(int k=0;k<count;k++){
 F u=k/(F)count;
 V tip=prev+blade*u;
 V tuft=V{r.s()*.026f,r()*.028f,r.s()*.031f}+blade*(.15f+.28f*(1-u));
 twig(tip,tip+tuft,.00172f,.00012f,mix(pigment,top,u),top,.8f);
 }
 }
 }
 }}
void render(int f){
 static bool first=true;if(first){fieldwork::seed();first=false;}
 cam=garden(T);nextCam=garden(T+.01666667f);hillside();grasses();meadow();flotilla();
 F focus=mix(2.51f+.38f*T,9.41f,ss(4.64f,6.54f,T));
 V hero={.63f,1.045f,4.46f};
 focus=mix(focus,max(.79f,cam.local(hero).z),ss(.78f,1.63f,T)*ss(4.16f,3.37f,T));
 optics(focus,4.82f+4.41f*ss(1.36f,2.79f,T)*ss(4.37f,3.74f,T),.46f,.54f);
 bloom(.139f,18,179);
 atmosphere();
 finish(f,3.6f,.174f,0,1.023f);
}
