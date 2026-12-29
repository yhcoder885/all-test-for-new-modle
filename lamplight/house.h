#pragma once
#include "film.h"
namespace house {
const V origin(-1.05f,.48f,36.65f),E(.95f,0,-.312f),D(.312f,0,.95f);
const F wall=3.36f,rise=2.26f;
V world(F x,F y,F z=0){return origin+E*x+up*y+D*z;}
void beam(V p,V q,F r,C c){twig(p,q,r,r,c,c);}
void plaster(V a,V b,V c,V d,C color){
 face(a,b,c,d,color*.6f,color*.66f,color,color*.95f);
}
void frontPane(F x,F y,F w,F h,F off,F k){
 V p=world(x,y,off);V a=E*w,b=up*h;
 C light=C(431,253,93)*k;
 plaster(p-a-b,p+a-b,p+a+b,p-a+b,C(39,28,23));
 for(int i=0;i<3;i++)for(int j=0;j<2;j++){
 V o=p-D*.048f+a*((i-1)*.66f)+b*(j-.5f),l=a*.298f,r=b*.466f;
 F f=(.81f+.21f*noise(x+i*3,y+j*2))*(1-.105f*j);
 face(o-l-r,o+l-r,o+l+r,o-l+r,light*f,light*f*.94f,light*f*.78f,light*f*.79f);
 }
 beam(p-a-b-D*.093f,p+a-b-D*.093f,.063f,{91,65,45});
 for(F sign:{-1.f,1.f})beam(p+a*sign-b-D*.094f,p+a*sign+b-D*.094f,.037f,{73,53,39});
}
void geometry(){
 Rng r{89467};
 V o=world(-2.22f,0),a=E*4.44f,b=up*wall,c=D*5.53f;
 plaster(o,o+a,o+a+b,o+b,C(69,56,41));plaster(o+a,o+a+c,o+a+c+b,o+a+b,C(43,47,46));
 V top=world(0,wall+rise);
 tri(nd(o+b,{50,47,39}),nd(o+a+b,{59,51,42}),nd(top,{23,28,26}));
 for(int i=0;i<34;i++){
 F x=-2.21f+i*.133f;
 C c=C(64,52,39)*(.72f+r()*.31f);
 beam(world(x,0,-.02f),world(x,wall+rise*(1-abs(x)/2.23f),-.02f),.06f,c);
 }
 for(int side:{1,-1}){
 V left=world(2.6f*side,wall-.355f,-.39f);
 V peak=top-D*.39f,v=D*6.29f;
 plaster(left,left+v,peak+v,peak,C(35,40,44));
 for(int j=0;j<30;j++){
 F t=j/30.f;
 V p=mix(left,peak,t)+up*.046f;
 beam(p,p+v,.046f,C(52,57,57)*(.84f+.31f*r()));
 }
 beam(left-D*.055f,peak-D*.055f,.098f,{45,38,33});
 beam(left,left+v,.09f,{27,30,31});
 }
 V flue=world(1.15f,3.93f,3.17f),u=E*.5f,v=D*.61f,h=up*1.67f;
 plaster(flue,flue+u,flue+u+h,flue+h,C(48,42,39));
 plaster(flue+u,flue+u+v,flue+u+v+h,flue+u+h,C(34,37,39));
 beam(flue+h-E*.12f,flue+h+u+v,.156f,{33,31,30});
 V door=world(.366f,0,-.107f);
 plaster(door,door+E,door+E+up*2.57f,door+up*2.57f,C(28,29,28));
 frontPane(-.957f,1.81f,.701f,.719f,-.14f,1.15f);
 frontPane(.9f,1.91f,.31f,.388f,-.17f,.66f);
 frontPane(-.08f,4.02f,.36f,.403f,-.14f,.26f);
 for(F off:{1.1f,3.9f}){
 V p=world(2.29f,1.84f,off);
 V l=D*.53f,g=up*.68f;
 plaster(p-l-g,p+l-g,p+l+g,p-l+g,off<2?C(387,206,59):C(91,65,37));
 beam(p-g+E*.063f,p+g+E*.063f,.034f,{30,23,21});
 beam(p-l+E*.063f,p+l+E*.063f,.036f,{36,28,21});
 }
 for(int j=0;j<2;j++){
 V prev;
 for(int i=0;i<6;i++){
 F x=(j?1:-1)*(3.3f+i*1.865f);V p=world(x,-.03f,-2.27f-abs(x)*.73f),q=p+V{r.s()*.143f,1.38f+r.s()*.21f,0};
 beam(p,q,.065f,{56,44,33});
 if(i){beam(q-up*.24f,prev-up*.24f,.031f,{63,50,37});beam(q-up*.63f,prev-up*.63f,.027f,{63,50,37});}
 prev=q;
 }}
}
void glow(F opening){
 if(opening<.001f)return;
 for(V v:{world(-.96f,1.81f,-.18f),world(.91f,1.91f,-.19f),world(2.29f,1.84f,1.1f)}){
 V p=cam.screen(v);if(!inside(p,120))continue;
 F w=cam.focal/p.z*.82f,k=(v.x<-1?.92f:.34f)*opening;
 for(int j=max(0,int(p.y-w*6));j<min(H,int(p.y+w*6));j++)for(int i=max(0,int(p.x-w*6));i<min(W,int(p.x+w*6));i++){
 F s=(sq(p.x-i)+sq(p.y-j))/sq(w);
 int n=j*W+i;
 result[n]+=C(78,32,4)*(k*(.61f*expf(-s*.38f)+.205f*expf(-s*.088f)));
 }}
}
}
