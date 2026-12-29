#pragma once
#include "goldsun.h"

namespace fieldwork {
// Metres in the camera world. The lip of the plain drops away beneath
// the walker; height, shadowing, undergrowth and mist share these coordinates.
inline F earth(F x,F z) {
 F foot=.026f*sinf(.97f*x+.47f*z)+.058f*noise(.49f*x,.68f*z)-.037f;
 if(z<12)return foot;
 F n=detail(.041f*x,.048f*z+6.51f)-.51f;
 F basin=-1.92f*ss(12,28,z) - .92f*bell((z-44+x*.117f)*.096f);
 F knoll=2.42f*bell((x+11.6f+.287f*(z-32))*.119f)*bell((z-32)*.108f);
 F dip=-1.08f*bell((x-.39f*z+3.1f)*.061f)*bell((z-37)*.111f);
 F slope=1.23f*sinf(.174f*z+.071f*x)+1.11f*cosf(.127f*x-.114f*z)+3.2f*n;
 F roll=ss(13,41,z)*(.61f*slope+.94f*cosf(.19f*z-.068f*x-1.77f));
 F shore=ss(41,98,z)*(.63f+.028f*z+1.86f*sinf(.11f*z+.051f*x)+5.3f*n);
 F ridge=ss(112,265,z)*(.034f*z+6.97f*n+3.15f*cosf(.047f*x+.036f*z));
 F valley=ss(41,121,z)*z*.027f*bell((x+z*.144f)*.019f);
 return foot+basin+ss(12,22,z)*(knoll+dip)+roll+shore+ridge-valley;
}
inline F breeze(F x,F z,F t){
 F shift=1.93f*t+2.78f*ss(4.57f,7.47f,t)+3.16f*ss(9.24f,11.62f,t);
 F a=noise(x*.661f-shift*.694f+.254f*z,.426f*z+t*.27f);
 F b=noise(.235f*x-.263f*shift,.263f*z+6+t*.106f);
 F gust=bell((t-5.84f-.14f*x+.083f*(z-7))*1.37f);
 F crest=bell((t-9.95f-.19f*x+.083f*(z-15))*1.77f);
 return .074f+.304f*(b-.39f)+.146f*(a-.48f)+.043f*sinf(x*.69f-z*.412f-2.9f*t)+.161f*gust+.173f*crest;
}
namespace longshadow {
// Terrain and the twig canopy are projected into the sun's plane. A ray
// does not cast beyond its actual depth. The penumbra grows with distance.
constexpr int SX=3180,SY=436;
constexpr F px=8.f, py=9.5f;
F zlast[SY][SX];
inline void cast(V p,F rad){
 F i=(p.x-p.z*sun.x)*px+SX*.5f,j=(p.y-p.z*sun.y)*py+SY*.61f;
 F rx=rad*px,ry=rad*py;
 if(i<-rx-1||i>SX+rx||j<-ry-1||j>SY+ry)return;
 for(int y=max(0,int(j-ry));y<=min(SY-1,int(j+ry));y++){
  F r=sqrtf(max(0.f,sq(rx)-sq((y+.5f-j)*(px/py))));
  for(int x=max(0,int(i-r));x<=min(SX-1,int(i+r));x++)zlast[y][x]=max(p.z,zlast[y][x]);
 }
}
inline F smooth(F x,F y,F z){
 int i=x,j=y; F u=x-i,v=y-j;
 auto pen=[z](F d){return sat((z-d+1.48f)*.734f);};
 return mix(mix(pen(zlast[j][i]),pen(zlast[j][i+1]),u),
            mix(pen(zlast[j+1][i]),pen(zlast[j+1][i+1]),u),v);
}
inline F lit(V p){
 F x=(p.x-p.z*sun.x)*px+SX*.5f-.5f,y=(p.y-p.z*sun.y)*py+SY*.61f-.5f;
 if(x<6||x>SX-7||y<6||y>SY-7)return 1;
 F r=.82f+1.9f*ss(35,142,p.z);
 return .25f*(smooth(x-r,y+.74f*r,p.z)+smooth(x+r,y-.72f*r,p.z)+
              smooth(x-.68f*r,y-r,p.z)+smooth(x+.68f*r,y+r,p.z));
}
}
inline F rainshadow(F x,F z){
 F a=noise(x*.103f+.38f,z*.078f),b=noise(x*.347f,z*.156f);
 return .68f+.39f*a+.197f*b;
}
inline F lightwell(V p){
 F cloud=.47f+.53f*ss(.204f,.578f,noise(p.x*.117f+.161f,p.z*.129f-.89f));
 return longshadow::lit(p)*cloud;
}
namespace windbreak {
struct Sprig{V p,q;C a,b;F r,w;};
struct Tuft{V p;C hue;F r;U seed;};
vector<Sprig> wood;
vector<Tuft> canopy;
void leaf(V p,F rad,F bright,F factor,Rng &r){
 F density=.86f+.31f*r();
 C shaded=mix(C(14,24,24),C(45,54,32),bright);
 C tint=C(99,60,16)*bright*bright;
 canopy.push_back({p,(shaded+tint)*(density*factor),rad,r.seed});
 longshadow::cast(p,rad*.87f);
}
void fork(V p,V d,F w,int depth,F count,F light,Rng &r){
 F thick=w*(.55f+.18f*r());
 V q=p+d;
 C tint=mix(C(19,22,25),C(55,38,24),light);
 wood.push_back({p,q,tint*.71f,tint,w,thick});
 if(depth<=0){
  F radius=count*(.76f+.62f*r());
  for(int i=0;i<5;i++){
   V v={r.s(),r.s()*.54f,r.s()};
   F direct=sat(.22f+.33f*light+.43f*v.y+.27f*v.z+.35f*r.s());
   leaf(q+v*radius,radius*(.338f+.427f*r()),direct,1,r);
  }
  return;
 }
 F phase=tau*r();
 int limbs=3+(r()>.43f);
 for(int i=0;i<limbs;i++){
  F az=phase+2.4f*i+.468f*r.s();
  V side=V(cosf(az),.081f+.613f*r(),sinf(az));
  V dir=(d.norm()*.64f+side*(.65f+.78f*r())+V{.09f,0,0}).norm();
  F base=.57f+.43f*r();
  F len=d.len()*(.57f+.299f*r());
  fork(mix(p,q,base),dir*len,thick*(.71f+.18f*r()),depth-1,count,sat(light+.18f*dir.z+.091f*dir.y+.16f*r.s()),r);
 }
}
void alder(F x,F z,F height,int branches,U seed){
 Rng r{seed};V root={x,earth(x,z)-.039f,z};
 V trunk=V{.081f+r.s()*.073f,.29f+.074f*r(),-.052f}*height;
 V foot=root+trunk;
 C bark={35,30,29};
 wood.push_back({root,foot,bark*.56f,bark,height*.028f,height*.014f});
 int limbs=7;
 F theta=tau*r();
 for(int i=0;i<limbs;i++){
  F az=theta+i*2.4f+.193f*r.s();
  V axis=V{.97f*cosf(az)+.23f,.46f+1.13f*r(),sinf(az)}.norm();
  F len=(.177f+.152f*r())*height;
  V start=root+trunk*(.66f+.33f*r());
  fork(start,axis*len,height*.012f,branches,height*.044f,.284f+.25f*r(),r);
 }
}
void hedge(F x,F z,F height,U seed){
 Rng r{seed};V root={x,earth(x,z)-.13f,z};
 V stem=root+V{.052f,.64f,.013f}*height;
 wood.push_back({root,stem,{26,24,26},{41,36,29},height*.032f,height*.014f});
 int arms=z<96?33:17;
 F width=height*(.189f+.16f*r()),green=.56f+.53f*r();
 for(int i=0;i<arms;i++){
  F a=i*2.4f+.61f*r.s(),h=r(),distance=sqrtf(r()*(1-h*h));
  V offset={cosf(a)*distance*width,(.316f+.577f*h+.07f*r.s())*height,sinf(a)*distance*width};
  F lit=sat(.18f+.482f*h+.329f*distance*sinf(a)+.32f*r.s());
  F radius=(.196f+.373f*r())*width*(1-.39f*h);
  leaf(root+offset,radius,lit,green,r);
 }
}
void build(){
 alder(-11.6f,32.89f,4.97f,3,3441);
 alder(-13.46f,34.7f,2.28f,2,3171);
 alder(-10.53f,34.71f,1.47f,2,3599);
 alder(16.11f,47.69f,4.36f,3,88281);
 alder(18.04f,47.98f,3.21f,2,68888);
 alder(5.65f,61.93f,3.94f,2,20041);
 for(int j=0;j<497;j++){
  Rng r{key(833,j)};
  F x=-110+220*r();
  F z=(r()>.48f?88:117)+10.8f*sinf(.133f*x+1.16f)+3.18f*r.s();
  F density=noise(.129f*x,.16f*z);
  if(density<.43f||abs(x+.142f*z)<7.f)continue;
  F height=.73f+2.19f*r();
  hedge(x,z,height,r.seed);
 }
 for(int i=0;i<4007;i++){
  Rng r{key(i,533)}; F z=45+r()*192,x=r.s()*(1.24f*z);
  F n=detail(.068f*x+6,.092f*z);
  if(n<.728f-.245f*ss(40,182,z)||abs(x+z*.128f)<4.6f)continue;
  int count=z<92?6:3;
  F height=.75f+sq(r())*4.13f;
  for(int j=0;j<count;j++){
   F spread=.338f+1.73f*r();
   hedge(x+spread*r.s()*height,z+spread*r.s()*height,height*(.39f+.72f*r()),r.seed);
  }
 }
}
// Open sprays at the crown's edge keep leaf shadow and the silhouette
// from approximating a solid canopy. These branches yield in the gusts.
inline void spray(const Tuft &a,F force){
 Rng r{a.seed^454717};
 V lean={r.s(),.31f+.55f*r.s(),r.s()*.59f};
 V tip=a.p+lean*(.21f+.214f*r())+X*(.106f*force);
 V q=cam.screen(tip);
 if(!inside(q,26))return;
 V elbow=mix(a.p,tip,.563f)+V{.037f*r.s(),.026f*r.s(),.04f*r.s()};
 C shade=a.hue*.71f;
 twig(a.p,elbow,.005f,.0031f,shade,shade*.66f);
 twig(elbow,tip,.0031f,.0018f,shade*.66f,shade*.59f);
 for(int j=0;j<14;j++){
  F t=j/14.f;
  V start=mix(elbow,tip,t);
  F az=2.39996f*j+a.p.z;
  V v=V{cosf(az),.22f+.73f*r.s(),sinf(az)}*.046f;
  V end=start+v+V{.003f*sinf(T*5+t),.016f,.002f};
  C color=shade*(.73f+.562f*r())+C(109,74,19)*sq(r())*ss(-.61f,.96f,v.z*18);
  twig(start,end,.0077f,.0111f,shade,color,.872f);
  twig(end,end+v*.53f,.0111f,.00079f,color,color*1.29f,.935f);
 }
}
void draw(){
 for(auto &a:wood){
  if(a.p.z>51.f||a.r<.008f){twig(a.p,a.q,a.r,a.w,a.a,a.b);continue;}
  F seed=19.5f*a.p.z+8.1f*a.p.x;
  V prev=a.p;
  F w=a.r;
  for(int i=1;i<=5;i++){
   F t=i*.2f,curvature=.163f*sinf(t*pi);
   V center=mix(a.p,a.q,t)+V{sinf(t*4.1f+seed),.3f*cosf(t*3+seed),cosf(t*2.3f+seed)}*(4.67f*a.r*curvature);
   F r=mix(a.r,a.w,t);
   C c=mix(a.a,a.b,t);
   twig(prev,center,w,r,c*.87f,c);
   twig(prev+X*(w*.81f),center+X*(r*.81f),w*.077f,r*.068f,c*1.33f,c*1.51f,.76f);
   prev=center;w=r;
  }
 }
 for(auto &a:canopy){
  V p=cam.screen(a.p);F rad=cam.focal*a.r/p.z;
  if(!inside(p,1.8f*rad))continue;
  Rng r{a.seed};
  F force=breeze(a.p.x,a.p.z,T);
  F flutter=.009f*sinf(T*4.1f+.94f*a.p.x+.64f*a.p.y)+.043f*force;
  if(a.p.z<49&&a.seed%11==0)spray(a,force);
  p.x+=flutter*cam.focal/p.z;
  F broad=min(.985f,ss(1.76f,9.56f,rad));
  dot(p,.732f*rad,a.hue*.74f,.95f-.21f*broad);
  int count=a.p.z>100?7:a.p.z>53?15:33;
  for(int i=0;i<count;i++){
   F az=tau*r(),h=sqrtf(r())*1.26f;
   V q=p+V{cosf(az)*h*rad,sinf(az)*h*rad*.739f,-.176f*r()};
   C c=a.hue*(.67f+.51f*r()+.37f*max(0.f,-sinf(az)));
   F rr=rad*(.112f+.264f*r());
   dot(q,rr,c,.913f);
   if(a.p.z>=53)continue;
   for(int j=0;j<4;j++){
    V u=q+V{rr*r.s()*1.59f,rr*r.s()*1.41f,-.15f*r()};
    F hit=sq(sq(r()))*ss(.721f,1.24f,h);
    C color=c*(.67f+.63f*r())+C(95,55,11)*hit;
    dot(u,rr*(.136f+.32f*r()),color,.91f);
   }
  }
 }
}
}
// Seed drifts settle in the lee of the ridge. Broad lanes and small
// branching patches remain anchored when the walker turns towards them.
inline F seeddrift(F x,F z){
 F region=ss(-9,2,x)*ss(23,35,z)*ss(86,61,z);
 if(region<=0)return 0;
 F warp=4.25f*(detail(x*.236f,z*.187f)-.52f);
 F t=z-.37f*x;
 F lane=bell((t-36.77f-3.72f*sinf(x*.293f)+warp)*.316f);
 F ridge=bell((z-55.8f-4.99f*sinf(x*.141f+.48f)+.21f*x+warp)*.18f);
 F wild=ss(.37f,.76f,detail(.132f*x-.091f*z,.156f*z));
 return region*sat(.891f*lane+.739f*ridge+.556f*wild);
}
struct FarBloom{V p;C c;F w,phase;int species;F lee,drift;};
vector<FarBloom> blooms;
struct Terrain{V p;C c;};
constexpr int GX=929,GZ=481;
Terrain land[GZ][GX];
inline F gleam(F x,F z,F y){
 F a=earth(x+sun.x*.71f,z+.71f)-y;
 F slope=sat(.5f-2.6f*a);
 return (.47f+.53f*slope)*lightwell({x,y+.72f,z});
}
inline C carpet(F x,F z,F y,F illumination){
 F n=detail(x*.66f,z*.81f),a=detail(x*.161f+17,z*.173f);
 F band=detail(.064f*x,.129f*z+8);
 C deep=mix(C(24,39,39),C(69,70,44),n);
 C patch=mix(C(97,92,42),C(211,155,69),ss(.28f,.82f,a));
 patch=mix(patch,C(241,225,173),.59f*ss(.48f,.78f,band+.316f*(n-.51f)));
 patch=mix(patch,C(196,71,27),.75f*ss(.625f,.737f,a+.177f*(n-.41f)));
 patch=mix(patch,C(144,103,140),.85f*ss(.488f,.719f,n-.2f*(band-.49f)));
 patch=mix(patch,C(89,88,55),ss(52,109,z)*.81f);
 patch=patch*((.87f+.39f*n)*(.47f+.72f*illumination));
 C color=mix(deep,patch,.337f+.617f*illumination);
 F lane=seeddrift(x,z)*(1-illumination);
 C fall=mix(C(74,81,107),C(139,126,71),ss(.318f,.699f,a+.287f*(n-.47f)));
 color=mix(color,fall,.658f*lane);
 return mix(C(27,33,23),color,ss(12,25,z));
}
void seed(){
 skybank::build();
 windbreak::build();
 for(int z=0;z<GZ;z++)for(int x=0;x<GX;x++){
  F t=z/(GZ-1.f),d=-2+47*t+244*t*t*t;
  F u=(x/(GX-1.f)-.5f)*(22+3*d);
  F y=earth(u,d);
  land[z][x]={{u,y,d},{}};
  if(d>11)longshadow::cast({u,y,d},.06f+.00162f*d);
 }
 for(auto &row:land)for(auto &cell:row){
  V p=cell.p;
  F a=gleam(p.x,p.z,p.y);
  cell.c=carpet(p.x,p.z,p.y,a);
  cell.p.y+=.129f+.598f*ss(11,23,p.z)+.136f*noise(p.x*2.6f,p.z*3.4f);
 }
 for(int j=0;j<513;j++){
  F z=13.f+j*.081f+.000174f*j*j;
  F step=.081f+.000348f*j;
  for(int i=int(-1.26f*z/step);i<=int(1.26f*z/step);i++){
   Rng r{key(i+412,j)};
   F x=(i+r())*step,d=z+r()*step;
   F floor=earth(x,d);
   F dense=detail(x*.29f,d*.31f);
   F clump=detail(.247f*x-4,.184f*d+3.9f);
   F lane=detail(.061f*x+.031f*d+2.11f,.111f*d);
   F y=floor+.747f+.28f*r()+.181f*dense;
   F g=.46f*r()+.54f*clump+.274f*(dense-.5f);
   F lee=ss(-10,2,x)*ss(21,32,d)*ss(91,73,d);
   F seedbank=seeddrift(x,d);
   bool flower=r()<.274f+.662f*ss(.47f,.77f,lane+.31f*(dense-.46f))+.325f*seedbank;
   int species=flower?(g>.708f?3:g>.548f?2:g>.32f?1:4):0;
   if(flower&&seedbank>.094f){
    if(r()<.487f+.359f*seedbank)species=clump+.216f*r.s()>.433f?2:4;
    y+=.031f+.159f*seedbank;
   }
   C stem=mix(C(72,87,38),C(195,153,73),ss(.314f,.748f,dense+.74f*(lane-.46f)));
   C pigment=species==3?C(221,61,23):species==2?C(256,218,132):
             species==1?C(198,142,51):species==4?C(134,98,159):stem;
   C distant=mix(pigment,stem,.18f+.57f*ss(30,99,d));
   F direct=lightwell({x,y,d});
   F low=lee*(1-direct);
   F ambient=.464f+.695f*direct;
   C c=distant*(ambient*(.683f+.345f*r()));
   C cool=species==4?C(139,126,183):species==2?C(240,222,186):species==1?C(212,148,69):
          species==3?C(192,64,40):C(83,91,61);
   c=mix(c,cool*(.69f+.338f*r()),(.208f+.605f*seedbank)*low);
   F span=(.009f+.021f*r())*(1+.34f*ss(34,79,d))*(1+.343f*seedbank);
   blooms.push_back({{x,y,d},c,span,tau*r(),species,low,seedbank});
  }
 }
}
void hillside(){
 skybank::paint();
 static Node row[2][GX];
 for(int j=0;j<GZ;j++)for(int i=0;i<GX;i++){
  auto &q=land[j][i];
  Node *a=row[j&1]+i,*b=row[(j-1)&1]+i;
  *a=nd(q.p,q.c);
  if(j&&i&&inside(a->p,380))quad(a[-1],a[0],b[0],b[-1]);
 }
 windbreak::draw();
 for(auto &a:blooms){
  V p=cam.local(a.p);if(p.z<.42f||abs(p.x)>p.z*.84f||abs(p.y)>p.z*.4f)continue;
  F alpha=ss(17,24.6f,a.p.z);
  if(alpha<=0)continue;
  F b=breeze(a.p.x,a.p.z,T);
  p.x+=.89f*b+.027f*sinf(a.phase+T*5);
  p.y-=.34f*b*b;
  V q=cam.project(p);
  F radius=min(4.15f,cam.focal*a.w/p.z);
  C c=a.c*(.84f+.88f*b+.081f*sinf(a.phase+T*3.4f));
  if(a.lee>.01f){
   F x=a.p.x,z=a.p.z;
   F sunbreak=noise(.159f*x+.053f*z-.214f*T,.241f*z-.036f*x);
   F shimmer=noise(.253f*x-.41f*T,.82f*z-.316f*x+.211f*T);
   F crest=ss(.088f,.308f,b);
   F dapple=a.lee*ss(.414f,.79f,.634f*sunbreak+.376f*shimmer);
   F shine=dapple*(.459f+.71f*crest)*(.391f+.61f*a.drift);
   c+=C(97,68,32)*shine;
   if(a.drift>.27f&&a.species==2&&a.phase>2.64f){
    V tip=q+V{radius*(1.09f+b),radius*(-1.231f+shimmer),-.018f};
    stroke(q,tip,.526f*radius,.317f*radius,c*.739f,c*1.166f,alpha);
    dot(tip,radius*.394f,c*1.17f,alpha*.84f);
   }
  }
  F s=sinf(a.phase);
  V d=q+V{radius*(-1.89f-b*5+1.32f*s),radius*(5.27f-2.8f*b),.026f};
  if(!a.species){
   C tip=c+C(37,24,4)*(.59f+.72f*s);
   stroke(q,d,.28f*radius,.61f*radius,tip,c*.52f,alpha);
   if(a.p.z<52)stroke(q-X*radius,d-X*radius,.16f*radius,.23f*radius,c*.76f,c*.59f,alpha*.84f);
  }else{
   if(a.p.z<46)stroke(q,d,.25f*radius,.38f*radius,c*.64f,C(53,57,22),alpha*.89f);
   if(a.species==4){
    stroke(q,q+V{radius*(.82f+b),-radius*2.93f,-.02f},radius,.46f*radius,c*.68f,c*1.19f,alpha);
   }else{
    V side={radius*.71f,radius*.35f*s,-.002f};
    stroke(q-side,q+side,.67f*radius,.74f*radius,c*.91f,c*1.04f,alpha);
    dot(q-Z*.005f,.32f*radius,c*.51f,alpha*.81f);
   }
  }
 }
}
} // namespace fieldwork
