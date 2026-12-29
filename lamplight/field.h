#pragma once
#include "path.h"
inline F surge(F t){return .16f*bell((t-1.88f)*1.53f)+.84f*bell((t-5.99f)*1.24f)+.43f*bell((t-8.17f)*1.77f)+.33f*bell((t-11.16f)*2.7f)+.94f*ss(13.5f,15.74f,t);}
inline F sweep(F t){return 3.53f*t+2.3f*ss(4.66f,7.23f,t)+3.4f*ss(13.44f,16.5f,t);}
inline F ground(F x,F z){return .093f*sinf(z*.612f+x*.29f)+.11f*noise(x*.33f,z*.49f)+.68f*ss(23,37,z);}
namespace rush {
constexpr int NX=175,NZ=181;
struct Tilt{F bend=.24f,vel=0,side=0;};
Tilt patch[NZ][NX];int tick=-999999;
void solve(){
 int target=round(T*120);
 if(target<tick||target-tick>280){
 tick=target-182;for(auto &row:patch)for(auto &p:row)p=Tilt{};
 }
 while(tick<target){
 F t=++tick/120.f;
 F s=sweep(t),load=surge(t);
 for(int j=0;j<NZ;j++)for(int i=0;i<NX;i++){
 auto &o=patch[j][i];F x=(i-83)*.206f,z=j*.206f-3;
 F u=x-s+z*.37f,v=z+.7f*t+.31f*x;
 F m=noise(u*.42f,v*.285f),l=noise(u*.749f+t*.57f,v*.7f);
 F wave=ss(.22f,.73f,m+.31f*(l-.41f));
 F body=.078f+.52f*wave+.12f*l+.319f*load;
 F w=13.f+4.3f*noise(.9f*x,1.23f*z);
 o.vel+=((body-o.bend)*w*w-1.14f*w*o.vel)/120;
 o.bend+=o.vel/120;
 o.side=.25f*(noise(x*.54f-t*2,z*.47f+t)-.69f)-.16f*body;
 }}}
Tilt tap(F x,F z){
 F a=clamp(x/.206f+83,0.f,NX-1.01f),b=clamp((z+3)/.206f,0.f,NZ-1.01f);
 int i=a,j=b;a-=i;b-=j;
 auto lerp=[](Tilt l,Tilt r,F f){return Tilt{mix(l.bend,r.bend,f),mix(l.vel,r.vel,f),mix(l.side,r.side,f)};};
 return lerp(lerp(patch[j][i],patch[j][i+1],a),lerp(patch[j+1][i],patch[j+1][i+1],a),b);
}
void bed(){
 Node rows[2][230];
 for(int j=0;j<264;j++){
 F z=cam.pos.z-1.f+j*.134f;
 for(int i=0;i<230;i++){
 F x=(i-115)*.171f;
 F taper=ss(34.1f,31.6f,z);
 F h=ground(x,z)+(.127f+.079f*noise(3*x,5*z))*taper;
 rows[j&1][i]=nd({x,h,z},C{11,31,27}*(.67f+.5f*noise(x*1.4f,z*.92f)));
 if(i&&j){auto a=rows[j&1]+i,b=rows[1-(j&1)]+i;quad(a[-1],*a,*b,b[-1]);}
 }}}
void blades(){
 solve();bed();
 constexpr F spacing=.052f;
 int last=min(662,int((cam.pos.z+23.1f)/spacing));
 F s=sweep(T);
 F brush=ss(3.06f,3.88f,T)*ss(5.76f,5.1f,T);
 for(int j=int((cam.pos.z-1.3f)/spacing);j<=last;j++){
 F d=j*spacing-cam.pos.z;
 F center=cam.pos.x+d*cam.fw.x;F span=2.6f+max(0.f,d)*1.2f;
 for(int i=int((center-span)/spacing);i<=int((center+span)/spacing);i++){
 U id=key(i,j);
 F lod=unit(id);
 if(d>9+13*lod)continue;
 Rng r{id+1};
 F x=(i+r())*spacing,z=(j+r())*spacing;
 F g=ground(x,z);
 V pos=cam.local({x,g+1.1f,z});
 if(pos.z<-.64f||abs(pos.x)>.76f*pos.z+1.49f||pos.y<-.37f*pos.z-.81f||pos.y>.4f*pos.z+.85f)continue;
 Tilt f=tap(x,z);
 // The shoulder folds the reeds ahead of the body. Preserve blade length.
 F contact=brush*ss(1.31f,.085f,sq(x+.32f-cam.pos.x)+sq(z-cam.pos.z-.14f));
 f.bend+=.385f*contact;
 f.side+=.12f*contact;
 F h=(1.219f+.186f*noise(.91f*x,.705f*z)+.061f*noise(x*5,z*4))*(.83f+.196f*r());
 F shadow=.53f+.43f*noise(x*.67f,z*.88f)+.27f*noise(.46f*(x-s),z*.68f+T);
 F e=r()*tau;
 int count=2+(z<20.f&&r()>.63f);
 for(int k=0;k<count;k++){
 Rng q{hash32(id+U(k)*14819)};
 F length=h*1.042f*(k?.68f+.328f*q():1.f);
 F spread=q.s(),az=q.s();
 F phase=q()*tau,flex=.89f+.23f*q();
 F amp=(f.bend-.038f*f.vel)*flex;
 F lens=.007f+.0096f*q();
 F slope=.21f*spread+amp*.227f;
 F curve=.47f+amp*.98f+.28f*spread;
 F tint=q(),frost=q();
 C col=mix(C(22,60,43),C(49,81,53),tint)*(.54f+q()*.52f)*shadow;
 if(k)col=col*.87f;
 int steps=z<16?9:6;
 F step=1.f/steps;
 V p={x+.027f*spread,g,z+.031f*az};
 F flick=sinf(phase+T*(7.8f+3.54f*tint)+f.bend*6);
 F twist=.8f+2.93f*q(),gleam=ss(.76f,1,frost);
 F w0=0;V prev;C lastc;
 for(int a=0;a<=steps;a++){
 F u=a*step,ang=slope+curve*u*u+u*u*(q.s()*.021f+.13f*flick+.32f*spread+.38f*u*u+.163f*sinf(phase+u*3.1f));
 F leanZ=.264f*az*(.31f+u)+f.side*(.86f+u)+.046f*sinf(phase+u*2+T*6.7f)*u;
 if(a>0)p+=V{sinf(ang),cosf(ang),leanZ}*(length*step*(1-.424f*leanZ*leanZ));
 V now=cam.screen(p);
 F turn=cosf(phase+u*twist+amp*.99f);
 F w=cam.focal*lens*max(frost>.984f?.218f:.006f,1-u*u*u)*(.26f+.74f*abs(turn))/max(.094f,now.z);
 F highlight=ss(.18f,.94f,u)*(4.f+37*gleam)*sq(sat(.44f+turn*.6f));
 F glint=sq(sat(1-abs(turn-.724f)*7.6f))*gleam*111;
 C color=col*(.21f+.78f*ss(.25f,.96f,u)+.27f*abs(turn))+C(.71f,1,1.16f)*((highlight+glint)*ss(.54f,1.04f,u)+5*u);
 if(a&&now.z>.042f&&prev.z>.042f){
 if(w0>1.5f)stroke<false,true>(prev,now,w0,w,lastc,color);else stroke(prev,now,w0,w,lastc,color);
 if(u>.68f&&frost>.896f&&now.z<6&&k==0){
 F rr=min(3.6f,.98f/now.z);
 dot(now-Z*.017f,rr,C(183,213,219),.63f,1);
 }}
 lastc=color;prev=now;w0=w;
 }
 if(frost>.984f&&k==0&&p.y>g+.82f){
 V q=p+V{.036f+amp*.134f,.125f-.142f*amp,az*.043f};
 C husk=mix(col,C(144,154,125),.385f);
 twig(p,q,.00165f,.00062f,lastc,husk);
 for(int a=1;a<=17;a++){
 F u=a/18.f;V t=mix(p,q,u);
 V end=t+(q-p)*(.13f+.18f*(1-u))+V{.017f*sinf(a*12.91f),.012f*cosf(a*1.77f),.013f*az};
 twig(t,end,.00157f,.00024f,husk,husk*1.35f);
 }
 }
 }
 }}}
}
