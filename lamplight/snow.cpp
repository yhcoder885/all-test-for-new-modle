#include "powder.h"
#include "air.h"
namespace drift{
constexpr int M=W/3+2,L=H/3+2;
F density[L][M];
void blown(F t,F s,F g){
 for(int j=0;j<L;j++)for(int i=0;i<M;i++){
 int y=min(H-1,j*3),x=min(W-1,i*3);
 F z=min(7.6f,field[y*W+x].z);
 F alpha=0;
 V v=cam.ray(x,y);
 for(int k=1;k<=12;k++){
 F d=z*(k*.079f);
 V p=cam.pos+v*d;F h=p.y-crust::at(p.x,p.z);
 if(h<0||h>1.42f)continue;
 V m={p.x*1.65f+.19f*t,h*2.74f-t*.42f,(p.z+s*.59f)*.88f};
 F u=plume(m),a=plume(m*2.41f+V{0,u*.81f,s*.61f});
 F w=ss(.56f+u*.37f+.27f*g,.03f,h);
 alpha+=sq(ss(.52f,.934f,.72f*u+a*.54f))*w*w;
 }
 density[j][i]=1-expf(-alpha*z*(.149f+.29f*g));
 }
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
 int i=x/3,j=y/3;F u=(x-i*3)/3.f,v=(y-j*3)/3.f;
 auto p=density[j]+i,q=density[j+1]+i;
 F a=mix(mix(p[0],p[1],u),mix(q[0],q[1],u),v);
 over(field[y*W+x].col,C(226,233,242),a);
 }}
void flakes(F t,F s,F g){
 Rng r{6253};
 F vel=(stormFlow(t+.008f)-s)/.008f;
 for(int n=0;n<608000;n++){
 F a=r(),b=r(),c=r(),d=r(),e=r(),l=r(),p=r();
 F speed=(.64f+.58f*d);
 F z=wrap(a*14-speed*s-cam.pos.z+1.2f,14)+cam.pos.z-1.2f;
 F x=wrap(b*18+speed*s*(.07f+l*.215f)+.1f*sinf(t*6.3f+a*60)-cam.pos.x+9,18)+cam.pos.x-9;
 if(abs(x)>1.95f+1.4f*(z-cam.pos.z))continue;
 F y=wrap(c*9.7f-t*(1.94f+d)+.144f*sinf(9*t+48*b),9.7f);
 V pos={x,y,z};
 V h=cam.screen(pos);if(h.z<.168f||!inside(h,123))continue;
 V dir={speed*vel*(.07f+l*.215f)+.63f*cosf(t*6.3f+a*60),-1.94f-d+1.296f*cosf(9*t+48*b),-speed*vel};
 V q=cam.screen(pos+dir*(.0031f+.008f*sq(p)));
 F k=ss(.168f,.72f,h.z)*ss(8.92f,1.02f,h.z);
 F opacity=k*(.19f+.56f*e)*(.72f+.38f*g);
 F radius=.32f+(.41f+e*e*1.65f)/max(.18f,h.z);
 C color=p>.04f?C(254,255,255):C(150,169,185);
 if(h.z<1.47f){
 F coc=clamp(4.4f/h.z-2.4f,0.f,29.f);
 radius+=coc*.49f;opacity*=.56f;
 stroke<true>(h,q,radius*1.86f,radius*1.31f,color,color,opacity*.246f);
 }
 stroke<true>(h,q,radius,radius*.45f,color,color*.942f,opacity);
 }
}
void frozen(F t,F g){
 // Accretions change shape as the surface warms and sheets of powder slide away.
 Rng r{98123};
 blur(result,tmp,4);
 for(int i=0;i<91;i++){
 F age=t-(r()*12-.51f);F x=r()*W,y=r()*H,q=r(),w=r(),dur=1.3f+r()*6.f;
 if(i==0){age=t-3.14f;x=1214;y=307;q=.76f;dur=2.4f;}
 if(age<0||age>dur+.73f)continue;
 F weight=ss(0,.062f,age)*ss(dur+.73f,dur,age);
 F size=(4+55*sq(q*q))*ss(-.023f,.13f,age);
 if(x>340&&x<W-350&&y>111&&y<H-85&&i)size*=.4f;
 F ay=y+age*(.4f+q)+113*sq(max(0.f,age-dur+.29f)),ax=x+age*w*1.1f;
 for(int j=max(0,int(ay-size*1.43f));j<min(H,int(ay+size*1.62f));j++)for(int k=max(0,int(ax-size*1.58f));k<min(W,int(ax+size*1.51f));k++){
 F u=(k-ax)/size,v=(j-ay)/size;
 F a=detail(i*27+u*3.21f,v*3.71f+age*.067f,3);
 F d=sq(u-.22f*v)+sq(v*(.68f+w*.39f))+.94f*(a-.39f);
 F b=ss(1.32f,.08f,d);
 if(b<=0)continue;
 C c=sample(tmp,k-u*size*.36f,j-v*size*.51f);
 C ice=mix(c,C(251,253,255),sat(.23f+a*.87f+.14f*v));
 ice+=one*(7*v-26*bell((d-.79f)*4.59f));
 over(result[j*W+k],ice,b*weight*.59f);
 }
 }}
}
void render(int f){
 static bool first=true;if(first){crust::bake();first=false;}
 cam=climbCam(T);nextCam=climbCam(T+1/60.f);
 F g=gale(T),s=stormFlow(T),end=ss(9.84f,11.56f,T);
 clear({200,212,224});
 crust::shift(T,s,g);crust::surface();crust::dust(T,s,g);
 drift::blown(T,s,g);
 air::fog<true>(T,s,g,.51f*ss(1.21f,.04f,T)+.112f*g*g+end);
 optics(2.87f,1.53f,.241f,.51f);
 drift::flakes(T,s,g);
 drift::frozen(T,g);
 finish(f,4.6f,.101f,ss(10.61f,11.8f,T),1.012f);
}
