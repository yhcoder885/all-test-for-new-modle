#pragma once
#include "valley.h"
#include "petal_raster.h"
namespace fieldwork {
struct Blossom{V p,n;F radius;U seed;C shade;int tier=2;F light=1;};
inline V radial(V u,V v,F angle){return u*cosf(angle)+v*sinf(angle);}
// Fixed for the entire shot. Neither the flower's bend nor its distance
// to the moving lens can change tessellation, petal count or stamen IDs.
inline int detailClass(F x,F z){
 F d=sqrtf(sq(max(0.f,abs(x-.42f)-.74f))+sq(max(z-15.6f,0.f)));
 return d<1.36f?1:d<3.82f?2:d<8.37f?3:4;
}
struct PoppyPose{V root,p,n;F radius,angle;};
inline PoppyPose study(){
 V root={.483f,earth(.483f,4.54f),4.54f};
 F force=breeze(root.x,root.z,T);
 F bend=.095f+.57f*force+.013f*sinf(T*4.57f+.31f);
 V p=root+V{bend,1.109f-.478f*bend*bend+.006f*sinf(T*3),-.103f+.085f*force};
 V n=V{-.375f+1.88f*force+.098f*sinf(T*2.74f),.674f+.176f*sinf(T*3.32f+.86f),-.877f}.norm();
 return {root,p,n,.094f,.301f+.75f*force+.037f*sinf(3.8f*T)};
}
namespace poppies {
struct Tissue{V p;F u,s,crease,wrinkle,edge;};
inline Tissue sheet(F s,F u,F w,F length,F theta,F variant,F curl,F arch,F flutter,
                    V e,V v,V axis,int layer){
 F near=1-s*s;
 F span=w*(.822f+.193f*u);
 F az=theta+s*span+.037f*near*sinf(u*3.11f+variant);
 V dir=radial(e,v,az);
 F broad=.74f*sinf(4.44f*s+variant+.936f*u)+.28f*sin(8.67f*s-variant-.615f*u);
 F pinch=.57f*sinf(s*10.13f+.44f*variant-u*.42f)+.428f*cosf(s*14.61f+.25f*variant+u);
 F pleat=.413f*sinf(s*25.67f-.61f*variant+1.23f*u)+.344f*cosf(s*34.1f+.35f*variant+u*.61f)
         +.215f*sin(s*45.71f+variant+.84f*u);
 F edge=ss(.55f,1,u);
 F border=.752f+.248f*sqrtf(max(0.f,near))-.178f*sq(s*s);
 F scallop=.032f*broad+.023f*pinch+.026f*pleat+.009f*sinf(19.58f*s+variant)+.009f*cosf(53.74f*s-.479f*variant);
 F radius=.079f+u*(border*length-.065f)+edge*scallop;
 F warp=.071f*broad+.053f*pinch+.029f*pleat;
 F height=-.223f+u*(.39f+.112f*layer+u*curl);
 height+=(.209f*s*s+arch+warp+flutter*(.76f+.39f*pinch))*u*u;
 height+=.067f*edge*(pinch-.23f*layer)-.051f*edge*near;
 return {dir*radius+axis*height,u,s,pinch,pleat,edge};
}
constexpr int DIM=144;
F blockers[DIM][DIM];
inline void cast(V p){
 int i=int(DIM*.5f+53.f*(p.x-p.z*sun.x)),j=int(DIM*.5f+53.f*(p.y-p.z*sun.y));
 for(int y=max(0,j-2);y<=min(DIM-1,j+2);y++)
  for(int x=max(0,i-2);x<=min(DIM-1,i+2);x++)
   blockers[y][x]=max(blockers[y][x],p.z-.013f*((x-i)*(x-i)+(y-j)*(y-j)));
}
inline F sunlit(V p){
 F x=DIM*.5f+53.f*(p.x-p.z*sun.x)-.5f,y=DIM*.5f+53.f*(p.y-p.z*sun.y)-.5f;
 int i=x,j=y;
 if(i<1||i>=DIM-2||j<1||j>=DIM-2)return 1;
 F depth=mix(mix(blockers[j][i],blockers[j][i+1],x-i),mix(blockers[j+1][i],blockers[j+1][i+1],x-i),y-j);
 return .627f+.373f*ss(.205f,.041f,depth-p.z);
}
inline C color(const Tissue &a,V normal,F variant,F vigor,F light,int layer,bool hero){
 F u=a.u,s=a.s;
 F facing=abs(normal.dot(sun));
 F transmission=.29f+.66f*facing+.078f*normal.y;
 F ridges=.084f*a.crease+.093f*a.wrinkle;
 F veins=0,sheen=0;
 if(hero){
  F d=s*38.42f+variant+u*.461f+.418f*a.crease;
  F branch=abs(frac(d*.381f+.051f*sinf(5.12f*d)*u)-.5f);
  F first=ss(.102f,.012f,branch);
  F fine=.44f*sinf(d*2.34f)+.31f*cosf(d*3.38f+.81f*u)+.235f*sinf(1.658f*d+1.23f*u);
  F cell=noise(62*s+variant,19.21f*u);
  veins=(.162f*first+.117f*fine+.241f*(cell-.5f))*(.38f+.62f*u);
  sheen=ss(.661f,.955f,abs(normal.y*.39f+normal.z*.88f))*(.51f+.47f*cell);
 }
 F rim=ss(.923f,1,u);
 F overlap=ss(.833f,.542f,abs(s));
 F strength=transmission*(.69f+.281f*overlap)+.191f*a.edge+.12f*rim;
 strength=(strength+ridges+veins)*vigor;
 F shadow=ss(-.61f,.46f,a.p.y+.09f*a.p.x);
 F rich=(.356f+.594f*light)*(.49f+.419f*u+.139f*shadow+.031f*layer);
 if(hero)rich*=sunlit(a.p);
 F t=sat(.914f*strength*rich);
 C deep=C(66,8,24),red=C(194,17,27),orange=C(311,69,32);
 C value=mix(deep,red,sat(1.72f*t));
 value=mix(value,orange,ss(.4f,1.12f,t));
 value+=C(44,36,26)*(sheen*.41f+rim*.36f+.119f*shadow+.16f*a.wrinkle);
 value+=C(48,24,17)*(veins*2.76f+ss(.973f,1,u)*(.49f+.69f*light));
 F blotch=.217f+.079f*cosf(s*4.f)+.024f*sinf(11.3f*s+variant)+.012f*a.wrinkle;
 C ink=mix(C(18,12,21),C(44,18,27),.26f+.73f*facing);
 return mix(ink,value,ss(blotch-.093f,blotch+.118f,u));
}
void anthers(const Blossom &b,V e,V v){
 V n=b.n;
 F r=b.radius;
 V p=b.p;
 int tier=b.tier;
 const int count[]={154,66,31,13,0};
 Rng rng{hash32(b.seed+154)};
 V middle=p-n*(.067f*r);
 F size=cam.focal*r/max(cam.local(p).z,.093f);
 C dark={27,15,24};
 dot(cam.screen(middle),.184f*size,dark);
 for(int j=0;j<count[tier];j++){
  F az=j*2.39996f+.151f*rng.s();
  V d=radial(e,v,az),side=n.cross(d);
  F reach=.167f+.155f*rng();
  F bend=.021f*rng.s(),rise=.079f+.133f*rng();
  V root=p+(d*.081f-n*.182f)*r;
  V high=p+(d*reach+n*rise+side*bend)*r;
  V mid=mix(root,high,.57f)+d*(r*.037f);
  C glint=mix(C(61,35,43),C(209,131,56),sq(rng()))*b.light;
  V pollen=(radial(side,n,rng.s()*.97f)*.021f+d*.008f)*r;
  if(tier<2){
   twig(root,mid,r*.0051f,r*.0038f,dark,C(66,28,40));
   twig(mid,high,r*.0038f,r*.0041f,C(55,31,38),C(81,42,53));
   twig(high-pollen,high+pollen,r*.0091f,r*.008f,glint*.59f,glint);
   dot(cam.screen(high+pollen-Z*.00039f),max(.26f,.0051f*size),C(251,194,94)*(.54f+.57f*rng()),.83f);
  }else{
   twig(root,high,r*.008f,r*.005f,dark,glint*.74f);
   dot(cam.screen(high),max(.31f,.015f*size),glint);
  }
 }
 if(tier>=3)return;
 // Fluted ovary and the radial stigmatic disc of Papaver.
 int ridges=tier?11:14;
 int sides=ridges*(tier?2:6);
 Node ring[2][87];
 for(int j=0;j<=5;j++){
  F height[]={-.125f,-.036f,.073f,.136f,.148f,.153f};
  F rad[]={.055f,.123f,.124f,.083f,.132f,.002f};
  for(int i=0;i<=sides;i++){
   F az=i*tau/sides;
   F crease=sin(az*ridges);
   V dir=radial(e,v,az);
   V pt=p+(n*(height[j]+.002f*crease)+dir*(rad[j]*(1+.071f*crease)))*r;
   C green=mix(C(40,50,24),C(139,132,65),sat(.53f+.28f*dir.y+.201f*crease));
   C c=green*(.61f+.42f*j/5.f);
   if(j>=4)c=mix(C(107,87,47),C(169,152,83),.57f+.38f*crease);
   Node *a=ring[j&1]+i,*q=ring[(j+1)&1]+i;
   *a=nd(pt,c);
   if(i&&j)quad(a[-1],a[0],q[0],q[-1]);
  }
 }
 V cap=p+n*(.158f*r);
 for(int i=0;i<ridges;i++){
  V dir=radial(e,v,i*tau/ridges);
  V tip=cap+(dir*.124f-n*.006f)*r;
  twig(cap,tip,r*.006f,r*.0073f,C(64,46,27),C(82,64,35));
  twig(cap+dir*.015f*r,tip+n*.006f*r,r*.002f,r*.0047f,C(142,107,43),C(248,184,93));
 }
}
}
void poppy(const Blossom &b,F phase,bool featured=false){
 using namespace poppies;
 V center=cam.screen(b.p);
 F radius=cam.focal*b.radius/max(.06f,center.z);
 if(!inside(center,radius*1.64f+1))return;
 int tier=featured?0:b.tier;
 petal_raster::bloom.begin(center,1.84f*radius+1);
 Rng r{b.seed};
 // Analytic basis parallel to the ground at the blossom. Its stem tilt
 // is constrained away from X so the wound petal identities stay continuous.
 V n=b.n,e=(X-n*n.x).norm(),v=n.cross(e).norm();
 constexpr int m[]={142,31,15,8,5},k[]={42,10,6,4,2};
 int steps=m[tier],rings=k[tier];
 F hue=clamp(b.shade.x/237.f,.69f,1.27f);
 static Tissue tissue[4][43][143];
 if(featured)for(auto &row:blockers)fill(begin(row),end(row),-2.f);
 F variants[4],vigors[4];
 Node rows[2][143];
 for(int petal=0;petal<4;petal++){
  int layer=petal&1;
  F theta=phase+petal*.5f*pi+.094f*r.s();
  F width=(layer?1.138f:1.244f)+.079f*r.s();
  F size=(layer?.91f:1.034f)+.052f*r.s();
  F variant=14.1f*r(),curl=.119f+.263f*r()+.141f*layer;
  F arch=.074f*r.s(),vigor=(.817f+.21f*r())*hue;
  F flutter=.049f*sinf(variant+T*5.86f)+.019f*cosf(theta+T*10.1f);
  for(int j=0;j<=rings;j++)for(int i=0;i<=steps;i++){
   F u=j/F(rings),s=(2.f/steps)*i-1;
   tissue[petal][j][i]=sheet(s,u,width,size,theta,variant,curl,arch,flutter,e,v,n,layer);
   if(featured)cast(tissue[petal][j][i].p);
  }
  variants[petal]=variant;
  vigors[petal]=vigor;
 }
 for(int petal=0;petal<4;petal++){
  int layer=petal&1;
  F variant=variants[petal],vigor=vigors[petal];
  auto &grid=tissue[petal];
  for(int j=0;j<=rings;j++)for(int i=0;i<=steps;i++){
   Tissue &a=grid[j][i];
   V tangent=grid[j][min(steps,i+1)].p-grid[j][max(0,i-1)].p;
   V along=grid[min(rings,j+1)][i].p-grid[max(0,j-1)][i].p;
   V normal=along.cross(tangent).norm();
   C col=color(a,normal,variant,vigor,b.light,layer,featured);
   Node *p=rows[j&1]+i,*q=rows[(j+1)&1]+i;
   *p=nd(b.p+a.p*b.radius,col);
   if(i&&j)petal_raster::bloom.panel(p[-1],p[0],q[0],q[-1]);
  }
 }
 petal_raster::bloom.resolve();
 anthers(b,e,v);
}
} // fieldwork
