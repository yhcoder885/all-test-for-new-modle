#pragma once
#include "film.h"
namespace water {
struct Bead{F x,y,r,birth,phase,vx=0,vy=0,alpha=0;};
vector<Bead> frames[1000],tails[1000];
void simulate(){
 Rng a{485131};vector<Bead> drops;
 for(int i=0;i<128;i++){
 F t=17.87f*a()-1.42f;
 F x=a()*2010-60,y=856*a()-96,r=3.7f+24*powf(a(),3);
 if(t>9&&x>582&&x<1222&&y<539&&y>140)x+=674;
 drops.push_back({x,y,r,t,a()*60,113+72*a(),27+123*a()});
 }
 drops.push_back({367,58,34.2f,2.018f,9,255,51});
 drops.push_back({1420,148,25.3f,5.817f,17,314,90});
 for(int i=-180;i<1980;i++){
 F t=i/120.f;
 for(int j=0;j<(int)drops.size();j++){
 Bead& d=drops[j];F age=t-d.birth;if(age<0||d.r<1)continue;
 F slip=ss(7,29,d.r);
 F mv=slip*(.18f+1.44f*ss(.13f,.84f,noise(d.y*.006f,d.phase+1.52f*t)))+.048f;
 F g=surge(t);
 d.vx+=.089f*((8+mv*(46+95*g+34*sinf(d.phase+d.y*.021f)))-d.vx);
 d.vy+=.11f*((4+mv*201)-d.vy);
 d.alpha=ss(0,.069f,age)*(.31f+.36f*slip);
 d.x+=d.vx/120;d.y+=d.vy/120;
 if(d.y>H+113||d.x>W+100){d.r=0;continue;}
 for(int k=0;k<j;k++){
 Bead& b=drops[k];if(b.r<1||t<b.birth)continue;
 if(sq(d.x-b.x)+sq(d.y-b.y)<sq((d.r+b.r)*.627f)){
 F f=sq(b.r)/(sq(d.r)+sq(b.r));
 d.x=mix(d.x,b.x,f);d.y=mix(d.y,b.y,f);
 d.r=min(37.f,sqrtf(sq(b.r)+sq(d.r)));
 b.r=0;
 }}
 if(i>=0&&i%2==0){
 frames[i/2].push_back(d);
 if(d.r>10&&d.vy>36&&age>.041f){
 for(int m=0;m<36&&m+i/2<990;m++){
 Bead b=d;b.r*=.31f;b.alpha*=.161f*sq(1-m/36.f);
 tails[m+i/2].push_back(b);
 }}
 }
 }
 }}
void wetGlass(int frame){
 static bool ready=false;if(!ready){simulate();ready=true;}
 for(auto &b:tails[frame]){
 F v=1.f/(b.r*b.r);int y0=max(0,int(b.y-b.r)),y1=min(H,int(b.y+b.r));
 for(int j=y0;j<y1;j++)for(int x=max(0,int(b.x-b.r));x<min(W,int(b.x+b.r));x++){
 F s=(sq(j-b.y)+sq(x-b.x))*v;
 if(s<1)over(result[j*W+x],C(198,211,206),b.alpha*(1-s));
 }}
 blur(result,tmp,5);
 for(auto &d:frames[frame]){
 F age=T-d.birth;
 F r=d.r*ss(-.018f,.063f,age)*(1+.23f*bell((age-.048f)*26));
 if(r<1)continue;
 F stretch=.14f+.002f*d.vy+.14f*sinf(d.phase);
 for(int y=max(0,int(d.y-r*2.5f));y<min(H,int(d.y+r*1.62f));y++){
 F v=(y-d.y)/r,dy=v/(1+stretch*ss(.41f,-1,v));
 for(int x=max(0,int(d.x-r*1.6f));x<min(W,int(d.x+r*1.6f));x++){
 F u=(x-d.x)/r-v*.00153f*d.vx;
 F a=u*(1-(.21f+.16f*cosf(d.phase))*dy)+.093f*sinf(v*2.6f+d.phase)+.116f*v*cosf(d.phase);
 F q=sq(a)+sq(dy+.065f*sinf(u*4.6f+d.phase));if(q>1.62f)continue;
 F w=ss(1.56f,.23f,q);
 C c=sample(tmp,d.x-a*r*2.33f,d.y-dy*r*4.62f);
 F shadow=.31f*bell((dy+.35f)*2.3f)+.24f*bell((q-.86f)*5);
 c=c*(1-shadow)+C(126,146,152)*(.41f*bell((dy-.559f)*3.9f)*bell(u*1.91f)+.30f*bell((u+.33f)*5.54f)*bell((dy+.52f)*7));
 over(result[y*W+x],c,w*d.alpha);
 }}
 }}
void downpour(F t,F wind,F gust){
 Rng r{49627};
 F v=(sweep(t+.01f)-wind)*100;
 for(int i=0;i<85600;i++){
 F a=r(),b=r(),c=r(),d=r(),e=r(),h=r();
 F z=wrap(a*18-.337f*wind-c*t*.621f-cam.pos.z+1.5f,18.f)+cam.pos.z-1.5f;
 F x=wrap(b*26+wind*(.78f+d*.49f)+2.3f*d+t*d*.6f-cam.pos.x+13,26)+cam.pos.x-13;
 F fall=6.81f+c*3.83f;
 F y=wrap(h*11.2f-fall*t,11.2f);
 if(y<.64f)continue;
 V p={x,y,z},s=cam.screen(p);
 if(s.z<.35f||!inside(s,355))continue;
 V velocity={v*(.78f+d*.49f)+.6f*d,-fall,-v*.337f-c*.621f};
 V end=cam.screen(p+velocity*(.006f+e*.005f));
 V start=s-(end-s)*.56f;
 F width=.28f+(.46f+.717f*e)/s.z;
 F amp=(.075f+.205f*e*e)*ss(14.f,1.2f,s.z)*ss(.72f,1.13f,y)*ss(.35f,1.02f,s.z);
 C col={213,232,244};
 if(s.z<2.9f)stroke<true>(start,end,width*2,width*2.6f,col,col,amp*.17f);
 stroke<true>(start,end,width*.48f,width*1.22f,col,col,amp);
 }
 // Small sprays break from the moving surface.
 for(int i=0;i<8300;i++){
 F a=r(),b=r(),c=r(),e=r(),d=r(),z=wrap(c*15-cam.pos.z,15)+cam.pos.z;
 F age=frac(t*(1.55f+e)+b);
 F x=wrap(a*18+age*(.35f+gust*.42f)-cam.pos.x+9,18)+cam.pos.x-9;
 F y=ground(x,z)+1.197f-.47f*gust+.15f*noise(x,z)+age*(1-age)*1.3f*d;
 V p=cam.screen({x,y,z});
 if(!inside(p,18))continue;
 F radius=clamp(.32f+1.02f*e/p.z,.34f,4.52f);
 dot(p,radius,C(224,244,248),.71f*ss(6,.2f,p.z)*ss(.025f,.126f,age)*ss(1,.61f,age),2);
 }
}
}
