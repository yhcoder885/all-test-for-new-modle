#pragma once
#include "path.h"
namespace fieldwork{
constexpr V sun={-.068f,.076f,1.f};
inline F earth(F x,F z){
 F n=detail(.055f*x,.052f*z+6.51f);
 F base=.035f*sinf(1.23f*x+.472f*z)+.055f*noise(x*.43f,z*.68f)-.032f;
 F rolling=1.3f*sinf(z*.17f+sin(x*.16f))+1.76f*cosf(x*.166f+z*.119f)+4.2f*n;
 F drop=ss(11.81f,30.f,z)*3.69f;
 F mound=ss(16,44,z)*.82f*(rolling-2.47f+1.14f*sinf(x*.063f+z*.28f));
 F ridge=ss(33,86,z)*(8*n+z*.015f-3.03f);
 return base-drop+mound+ridge;
}
inline F rainshadow(F x,F z){
 return .42f+.65f*noise(x*.084f+.38f,z*.095f)+.18f*noise(x*.26f,z*.168f);
}
inline F airDepth(F d){return 1-expf(-.0124f*max(0.f,d-4));}
inline C farColor(C c,F z){return mix(c,C(227,171,132),airDepth(z));}
// A curved sky vault. Cache the high frequency cloud field in directional coordinates.
constexpr int SX=3970,SY=1490;
C vault[SX*SY];
void skymap(){
 for(int y=0;y<SY;y++)for(int x=0;x<SX;x++){
 F u=(x-SX*.5f)/1365.f,v=y/1365.f-.071f;
 F da=sqrtf(sq(u-sun.x)+sq(v-sun.y));
 F h=ss(.008f,.59f,v);
 C sky=mix(C(254,184,114),C(108,109,148),h);
 sky+=C(60,59,46)*expf(-4.36f*da);
 F d=1.f/(max(v,.002f)+.34f);
 F a=u*d,b=d;
 F n=detail(a*2.61f+44,b*2.05f-56,6);
 F veil=detail(u*4.5f-v*13.4f+64,v*21+16,6);
 F m=detail(a*5.67f+n*.71f,b*5.95f+n*.86f,6);
 F density=.57f*n+.44f*m+.105f*veil;
 F shadow=ss(.13f,.47f,v)*.058f;
 F hollow=.28f*expf(-6.7f*da)+.074f*bell((u+.13f)*5);
 F cloud=density+shadow-hollow;
 F opacity=ss(.424f,.594f,cloud);
 C rim=mix(C(255,186,121),C(189,132,128),h);
 C shade=mix(C(123,89,103),C(69,67,93),h);
 C vapor=mix(rim,shade,ss(.458f,.82f,cloud+.114f*(m-.4f)));
 vapor+=C(108,77,54)*(bell((cloud-.506f)*20)*(.46f+1.31f*expf(-5*da))+.15f*veil);
 C c=mix(sky,vapor,opacity);
 F wisps=ss(.47f,.81f,veil)*ss(.12f,.43f,v);
 c=mix(c,C(249,192,169),.19f*wisps);
 c=mix(c,C(249,174,112),.52f*ss(.141f,-.011f,v));
 vault[y*SX+x]=c;
 }}
void sky(){
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
 V v=cam.ray(i,j); F inv=1/v.z,x=v.x*inv,y=v.y*inv;
 F a=clamp((x+.0017f*T)*1365+SX*.5f,0.f,SX-1.01f),b=clamp((y+.071f+.00035f*T)*1365,0.f,SY-1.01f);
 int k=a,l=b;
 C* p=vault+l*SX+k;
 C c=mix(mix(p[0],p[1],a-k),mix(p[SX],p[SX+1],a-k),b-l);
 F r=sq(x-sun.x)+sq(y-sun.y);
 c+=C(89,112,134)*(.2f/(1+65*r)+.76f*expf(-147*r)+2.33f*ss(.000264f,.000171f,r));
 field[j*W+i]={c,510};
 }}
struct FarBloom{V p;C c;F w,phase;};
struct Crown{V p;C c;F r;};
vector<FarBloom> blooms;
vector<Crown> leaves;
struct Terrain{V p;C c;};
constexpr int GX=761,GZ=501;
Terrain land[GZ][GX];
void seed(){
 skymap();
 for(int z=0;z<GZ;z++)for(int x=0;x<GX;x++){
 F t=z/(GZ-1.f),depth=-2+39*t+151*t*t*t;
 F u=(x/(GX-1.f)-.5f)*(30+depth*3);
 F m=earth(u,depth);
 F level=ss(11.f,23.f,depth);
 F patch=detail(1.7f*u,depth*1.91f);
 F n=detail(.275f*u+41,depth*.297f);
 F light=rainshadow(u,depth);
 F grade=(earth(u+.34f,depth+.68f)-m)*.85f;
 C color=mix(C(39,56,28),C(131,106,44),ss(.29f,.72f,patch));
 color=mix(color,C(148,51,31),.43f*ss(.48f,.75f,n));
 color=color*(light*(1.05f-.44f*grade));
 color=mix(C(40,38,13),color,ss(10,26,depth));
 color=mix(color,C(128,90,70)*(.56f+.62f*patch),ss(49,102,depth));
 land[z][x]={{u,m+.19f+.56f*level+.132f*patch,depth},farColor(color,depth)};
 }
 for(int j=0;j<650;j++){
 F z=13.f+j*.073f+.000153f*j*j;
 F step=.073f+.000305f*j;
 for(int i=int(-1.38f*z/step);i<=int(1.38f*z/step);i++){
 Rng r{key(i+412,j)};
 F u=(i+r())*step,d=z+r()*step;
 F y=earth(u,d)+.743f+.416f*r();
 F dense=detail(u*.22f,d*.364f);
 F g=r()+.54f*(dense-.43f);
 C flower=g>.83f?C(192,51,28):g>.639f?C(259,222,151):g>.49f?C(140,104,143):g>.26f?C(189,136,65):C(89,99,39);
 C c=farColor(flower*(rainshadow(u,d)*(.517f+.47f*r())),d);
 blooms.push_back({{u,y,d},c,(.009f+.031f*r())*(1+.9f*ss(31,68,d)),tau*r()});
 }}
 // Uneven windbreaks and small islands of trees, rooted on the same terrain.
 for(int i=0;i<2048;i++){
 Rng r{key(i,2033)};F z=33+r()*116,x=r.s()*(1.26f*z);
 F v=noise(.105f*x+6,z*.128f);
 if(z<53&&(v<.81f||abs(x)<4.96f))continue;
 if(z<92&&v<.65f)continue;
 F height=(1.16f+2.46f*r())*(z>67?1.16f:1.f);
 V root={x,earth(x,z),z};
 C base=C(61,65,28)*(.68f+.43f*r());
 for(int k=0;k<44;k++){
 F a=r()*tau,h=r(),d=.29f*sqrtf(r())*sqrtf(1-h*h);
 V p=root+V{cosf(a)*d,.37f+.54f*h,sinf(a)*d}*height;
 F sunlit=sat(h*.77f+.34f*sin(a)+.13f*r());
 C c=farColor(mix(base,C(144,129,54),.72f*sunlit)*rainshadow(x,z),z);
 leaves.push_back({p,c,height*(.048f+.084f*r())});
 }}
}
inline F breeze(F x,F z,F t){
 F shift=2.09f*t+2.23f*ss(4.57f,7.7f,t)+2.13f*ss(9.28f,11.46f,t);
 F a=noise(x*.7f-shift*.78f+.224f*z,.52f*z+t*.31f);
 F b=noise(.26f*x-.34f*shift,z*.278f+6+t*.17f);
 return .071f+.48f*(b-.37f)+.244f*(a-.48f)+.074f*sinf(x*.61f-z*.562f-3.1f*t)+.112f*bell((t-5.73f+.21f*x)*1.51f);
}
void hillside(){
 sky();
 static Node row[2][GX];
 for(int j=0;j<GZ;j++)for(int i=0;i<GX;i++){
 auto &q=land[j][i];
 Node *a=row[j&1]+i,*b=row[(j-1)&1]+i;
 *a=nd(q.p,q.c);
 if(j&&i&&inside(a->p,450))quad(a[-1],a[0],b[0],b[-1]);
 }
 for(auto &a:leaves){
 V p=cam.screen(a.p);if(!inside(p,100))continue;
 F h=cam.focal*a.r/p.z;
 Rng r{key(int(a.p.x*120),int(a.p.z*160))};
 dot(p,h*.88f,a.c*.88f,.87f);
 if(h<2)continue;
 for(int i=0;i<(h>4.f?44:15);i++){
 F b=tau*r(),s=h*(.51f+.63f*r());
 V q=p+V{cosf(b)*s,sinf(b)*s,-.063f};
 C c=a.c*(.81f+.297f*r());
 dot(q,h*(.04f+.22f*r()),c,.82f);
 }
 }
 for(auto &a:blooms){
 V p=cam.local(a.p);if(p.z<1.5f||abs(p.x)>p.z*.836f||abs(p.y)>p.z*.42f)continue;
 p.x+=.078f+.13f*sinf(a.p.x*.856f-.37f*a.p.z-2.75f*T)+.036f*sinf(a.phase+5*T);
 p.y+=.027f*cosf(4*T+a.phase);
 p=cam.project(p);
 F r=min(3.54f,cam.focal*a.w/p.z);
 F alpha=.901f*ss(14,22,a.p.z)*ss(6,13,p.z);
 if(alpha<=0)continue;
 F wave=.48f+.52f*sinf(a.phase+.53f*a.p.z+T*2.36f);
 if(p.z<39&&a.phase<3.4f){
 V q=p+V{r*(1.15f+wave),-r*1.52f,-.053f};
 stroke(p,q,.62f*r,.28f*r,a.c*.82f,a.c*1.35f,alpha);
 }
 dot(p,r,a.c*(1+.26f*wave),alpha);
 }
}
}
