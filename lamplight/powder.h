#pragma once
#include "path.h"
inline F gale(F t){return .14f+.28f*bell((t-.17f)*1.81f)+.85f*bell((t-3.167f)*1.37f)+.24f*bell((t-5.55f)*3.3f)+1.18f*bell((t-7.16f)*1.35f)+1.33f*ss(9.51f,11.7f,t);}
inline F stormFlow(F t){return t*6.3f+5.6f*ss(2.41f,4.02f,t)+7.38f*ss(6.3f,8.34f,t)+6*ss(9.68f,12.39f,t);}
namespace crust{
constexpr int M=1256,NZ=1730;
constexpr F step=.012f;
inline F track(F z){return .34f*sinf(z*.719f-.31f)+.067f*sinf(2.07f*z)+.036f*z;}
struct Cell{F base,ao,print,height,value;};
Cell grid[NZ][M];
struct Shoe{F x,z,turn,width,depth;};
vector<Shoe> prints;
void bake(){
 Rng gen{51083};
 for(int i=0;i<37;i++){
 F z=-.5f+i*.553f+gen.s()*.079f;
 F x=track(z)+((i&1)?-.117f:.117f)+.055f*gen.s();
 prints.push_back({x,z,.23f*(track(z+1)-track(z-1))+.16f*gen.s(),.081f+.012f*gen.s(),.065f+.026f*gen.s()});
 }
 for(int j=0;j<NZ;j++)for(int i=0;i<M;i++){
 F x=(i-M/2)*step,z=j*step-.65f;
 F off=x-track(z),h=abs(off);F path=ss(.238f,.781f,h+.124f*noise(x*6,z*3));
 F p=detail(x*.81f,z*.526f,5);
 F cliffs=(.21f+.31f*p)*ss(.52f,2.43f,h+.41f*p);
 F ridge=.086f*powf(1-abs(2*noise(4.1f*x+1.7f*p,2.77f*z+.79f*x)-1),3.f);
 F f=detail(14*x+z,z*6.4f,4)-.5f;
 F grain=gen.s()*.0038f+.018f*(noise(31*x,24*z)-.5f);
 F snowbank=.24f*expf(-sq((off+1.95f-.45f*sinf(.84f*z))/.77f))*(.49f+.51f*noise(x,z*.79f));
 F y=climb(z)+cliffs+(.13f+.17f*(p-.41f)+ridge*.65f)*path+.111f*p+f*(.032f+.074f*path)+grain*(.7f+.4f*path)+snowbank;
 F imprint=0,wall=0;
 int m=int((z+.5f)/.553f+.5f);
 if(m>=0&&m<(int)prints.size()){
 auto s=prints[m];
 F a=x-s.x,b=z-s.z,u=a-b*s.turn+f*.022f,v=b+a*s.turn;
 F q=sq(u/(s.width*(1+.14f*sinf(v*27))))+sq(v/.182f);
 q+=.36f*f;
 imprint=(.75f+.23f*noise(x*24,z*16))*ss(1.36f,.13f,q);
 wall=bell((q-1.57f)*2.6f);
 y-=s.depth*imprint;
 y+=.042f*wall*(.8f+1.41f*f)+imprint*.008f*sinf(v*166);
 }
 auto &o=grid[j][i];o.base=y;o.ao=.85f*f+.169f*gen.s()+grain*13+wall*.03f;o.print=imprint;
 o.height=y;
 }
}
int lower,upper;
void shift(F t,F wind,F blast){
 lower=max(2,int((cam.pos.z-.65f)/step));upper=min(NZ-3,lower+1090);
 for(int j=lower-1;j<=upper+1;j++){
 F z=j*step-.65f;
 int span=min(M/2-2,int(184+(j-lower)*.97f));
 for(int i=M/2-span;i<M/2+span;i++){
 F x=(i-M/2)*step;
 auto &o=grid[j][i];
 F u=noise(x*4.14f+.061f*wind,(z+.075f*wind)*2.4f);
 F v=noise(x*7+.13f*wind,(z+.173f*wind)*4.26f+u);
 F b=sq(sat(1.1f*u+.68f*v-.63f))*(1-o.print*.54f);
 o.height=o.base+(.043f+.053f*blast)*b;
 o.value=b;
 }}
}
inline F at(F x,F z){
 int i=clamp(int(x/step+M/2),0,M-1),j=clamp(int((z+.65f)/step),0,NZ-1);
 return grid[j][i].height;
}
void surface(){
 Node rows[2][M];int last=0;
 for(int j=lower;j<=upper;j++){
 int span=min(M/2-2,int(181+(j-lower)*.97f));
 F z=j*step-.65f;
 for(int i=M/2-span;i<M/2+span;i++){
 F x=(i-M/2)*step;
 auto &c=grid[j][i];
 V p=cam.screen({x,c.height,z});C color={163,186,203};
 if(p.x>=-120&&p.x<W+120&&p.y>=-120&&p.y<H+120&&p.z>.16f){
 F left=grid[j][i-1].height,right=grid[j][i+1].height;
 F down=grid[j-1][i].height,front=grid[j+1][i].height;
 V normal=V{left-right,2*step,down-front}.norm();
 F lap=c.height*4-left-right-down-front;
 F broad=grid[j][max(0,i-15)].base;
 F occl=sat((broad-c.base)*4.4f);
 F light=sat(.24f+normal.dot({-.54f,.669f,-.53f})*.79f);
 F shade=.90f*light+.51f*c.ao+.13f*c.value-.62f*c.print+clamp(lap*4,-.15f,.105f)-.24f*occl;
 color=C(88,115,142)+C(128,112,97)*shade;
 if(c.ao>.249f)color+=one*(47*ss(.24f,.416f,c.ao));
 }
 rows[j&1][i]={p,color};
 if(j>lower&&i>M/2-last&&i<M/2+last&&p.x>-99&&p.x<W+99&&p.y<H+112&&p.y>-98){
 Node *a=&rows[j&1][i],*b=&rows[(j-1)&1][i];quad(a[-1],a[0],b[0],b[-1]);
 }
 }
 last=span;
 }}
void dust(F t,F dist,F blast){
 Rng r{134567};
 for(int n=0;n<356000;n++){
 F a=r(),b=r(),l=r(),d=r(),h=r(),e=r();
 F speed=.136f+.18f*l;F z=wrap(a*9.9f-speed*dist-cam.pos.z,9.9f)+cam.pos.z;
 F x=wrap(b*10-.04f*dist*speed+.05f*sinf(t*13+l*25),10)-5;
 if(abs(x-cam.pos.x)>1.1f+(z-cam.pos.z)*1.34f)continue;
 F y=at(x,z),hump=noise(x*1.7f+dist*.064f,z*1.57f+.541f*dist);
 F rise=sq(h)*(.032f+.36f*hump*hump)*(.75f+blast);
 F alt=max(y+.004f,at(x,z+.12f)-.059f);
 V p=cam.screen({x,alt+rise,z});if(!inside(p,22))continue;
 F w=min(7.f,(.44f+2.26f*sq(e)*sq(e))/p.z);
 C c=C(233,243,254)+one*(e*47);
 F alpha=.51f+.46f*sat(d-.1f);
 if(e>.79f){
 V q=cam.screen({x-.001f,alt+rise+.002f,z-.018f-.014f*blast});
 stroke(p,q,w*.68f,w*.44f,c,c,alpha*.78f);
 }else dot(p,w,c,alpha);
 }}
}
