#pragma once
#include "path.h"

// The velocity and position of a squall are shared by the air and the rain.
inline F surge(F t){
 return .16f*bell((t-1.82f)*1.65f)+.91f*bell((t-5.99f)*1.49f)
       +.54f*bell((t-8.12f)*1.97f)+.32f*bell((t-11.03f)*2.5f)
       +.99f*ss(13.5f,15.54f,t);
}
inline F sweep(F t){
 return 3.52f*t + .41f*sinf(1.53f*t)
        + 4.18f*ss(4.81f,7.16f,t)+1.36f*ss(7.53f,8.73f,t)
        + 4.61f*ss(13.44f,16.5f,t);
}
inline F ground(F x,F z){
 return .078f*sinf(z*.612f+x*.29f)+.108f*noise(x*.33f,z*.49f)
      +.683f*ss(22.5f,36.5f,z)+.11f*ss(10,21,z)*sinf(.216f*x-.291f*z);
}

namespace rush {
constexpr int NX=177,NZ=189;
constexpr F dx=.207f;
struct Tilt{F bend=.31f,vel=0,side=.01f,torsion=0;};
Tilt patch[NZ][NX];int tick=-999999;

// Root torque is sampled from an advected velocity field. Two unequal natural
// frequencies let individual plumes shiver as the larger clumps bend and recoil.
void solve(){
 int target=round(T*120);
 if(target<tick||target-tick>280){
  tick=target-186;
  for(auto &row:patch)for(auto &p:row)p=Tilt{};
 }
 while(tick<target){
  F t=++tick/120.f;
  F s=sweep(t),load=surge(t);
  for(int j=0;j<NZ;j++)for(int i=0;i<NX;i++){
   auto &o=patch[j][i];
   F x=(i-83)*dx,z=j*dx-3;
   F u=x-s+.37f*z,v=z+.7f*t+.27f*x;
   F m=noise(u*.348f,v*.254f);
   F l=noise(u*.831f+t*.57f,v*.694f);
   // A phase front travels through the whole field, faster through bends
   // than over the wet ground. Narrow crests catch silver sky in the leaves.
   F wave=ss(.18f,.86f,m+.27f*(l-.43f));
   F belt=.5f+.5f*sinf(.965f*u+.37f*v+2.15f*noise(.195f*u,.2f*v)+1.21f);
   F crest=ss(.356f,.94f,belt);
   F kick=surge(t+.097f*z-.113f*x-.37f);
   F body=.118f+.302f*wave+.069f*l+.486f*crest+.18f*load+.246f*kick;
   F side=.23f*noise(x*.57f-t*1.53f,z*.56f+t*.9f)-.19f*body-.116f;
   F w=12.4f+4.5f*noise(.9f*x,1.23f*z);
   o.vel+=((body-o.bend)*w*w-1.33f*w*o.vel)/120;
   o.bend+=o.vel/120;
   o.torsion+=((side-o.side)*(1.43f*w*w)-1.34f*w*o.torsion)/120;
   o.side+=o.torsion/120;
  }
 }
}
inline Tilt tap(F x,F z){
 F a=clamp(x/dx+83,0.f,NX-1.01f),b=clamp((z+3)/dx,0.f,NZ-1.01f);
 int i=a,j=b;a-=i;b-=j;
 auto lerp=[](Tilt l,Tilt r,F f){return Tilt{mix(l.bend,r.bend,f),mix(l.vel,r.vel,f),mix(l.side,r.side,f),mix(l.torsion,r.torsion,f)};};
 return lerp(lerp(patch[j][i],patch[j][i+1],a),lerp(patch[j+1][i],patch[j+1][i+1],a),b);
}
void bed(){
 Node rows[2][270];
 for(int j=0;j<240;j++){
  F z=cam.pos.z-1.f+j*.162f;
  for(int i=0;i<270;i++){
   F x=(i-135)*.179f;
   F taper=ss(34.9f,31.6f,z);
   F h=ground(x,z)+(.112f+.076f*noise(3*x,5*z))*taper;
   if(z>21)h+=.43f*ss(21,24,z)*taper;
   rows[j&1][i]=nd({x,h,z},C{11,25,19}*(.67f+.5f*noise(x*1.4f,z*.92f)));
   if(i&&j){
    auto a=rows[j&1]+i,b=rows[1-(j&1)]+i;
    quad(a[-1],*a,*b,b[-1]);
   }
  }
 }
}

// Each pair of coordinates refers back to a curved blade and its local
// surface basis, so veins and the wet-film reflection follow the leaf.
struct Strip {
 U id; F length,halfWidth,seed,green,moisture,shadow;
 int base;
};
struct Joint { V n,span; F mx,my; };
struct Surface { int id=-1; F u,v; };
struct Motion { F dx,dy; };
struct Vertex { V p; F u,v; };
struct Ear { V base,axis;F d,scale;U id;Motion flow; };
struct Splash{V origin,velocity;U id;F age;};
Surface uv[N];
struct Layer{F z;Surface uv;};
Layer subpixel[N];
Pixel border[N];
Motion motion[N];
vector<Strip> strips;
vector<Joint> joints;
vector<Ear> ears;
vector<Splash> spray;

// Coverage is opaque. Conservative tile depths only reject polygons
// entirely hidden by the canopy between the camera and the current row.
constexpr int shift=4,tile=1<<shift;
constexpr int cols=(W+tile-1)/tile,rows=(H+tile-1)/tile;
F depth[rows][cols];
inline void reduce(bool second){
 for(int j=0;j<rows;j++)for(int i=0;i<cols;i++){
  F d=0;
  for(int y=j*tile;y<min(H,(j+1)*tile);y++){
   Pixel* p=&field[y*W+i*tile];
   auto *q=&subpixel[y*W+i*tile];
   if(second)for(int x=0;x<tile;x++)d=max(d,max(p[x].z,q[x].z));
   else for(int x=0;x<tile;x++)d=max(d,p[x].z);
   if(d>=499)break;
  }
  depth[j][i]=d;
 }
}
inline bool hidden(F x0,F x1,F y0,F y1,F z){
 if(x1<0||x0>W-1||y1<0||y0>H-1)return true;
 int left=max(0,int(x0)>>shift),right=min(cols-1,int(x1)>>shift);
 for(int y=max(0,int(y0)>>shift);y<=min(rows-1,int(y1)>>shift);y++){
  for(int x=left;x<=right;x++)if(depth[y][x]>=z)return false;
 }
 return true;
}
// Project the two edges of a twisted strip directly into a pair of
// interleaved subpixel scanlines. A twist naturally passes through zero
// projected width, without the diagonal kink from splitting a quad.
struct End{F x,z,u,v;};
struct Edge{
 End a,d;
 F lo,hi;
 void init(const Vertex &p,const Vertex &q){
  lo=p.p.y;hi=q.p.y;
  F inv=1/max(1.e-6f,hi-lo);
  a={p.p.x,p.p.z,p.u,p.v};
  d={(q.p.x-p.p.x)*inv,(q.p.z-p.p.z)*inv,(q.u-p.u)*inv,(q.v-p.v)*inv};
 }
 End at(F y)const{
  F t=y-lo;
  return {a.x+d.x*t,a.z+d.z*t,a.u+d.u*t,a.v+d.v*t};
 }
};
template<bool second>
inline void span(End l,End r,int j,int id){
 if(l.x>r.x)swap(l,r);
 constexpr F bias=second?.25f:-.25f;
 int begin=max(0,int(ceilf(l.x+bias)));
 int end=min(W,int(ceilf(r.x+bias)));
 if(begin>=end)return;
 F inv=1.f/max(1.e-6f,r.x-l.x);
 for(int x=begin;x<end;x++){
  int n=j*W+x;
  F t=(x-bias-l.x)*inv;
  F z=mix(l.z,r.z,t);
  F &old=second?subpixel[n].z:field[n].z;
  if(z>=old)continue;
  old=z;
  Surface &s=second?subpixel[n].uv:uv[n];
  s={id,mix(l.u,r.u,t),mix(l.v,r.v,t)};
 }
}
inline void ribbon(Vertex l,Vertex r,Vertex a,Vertex b,int id){
 F minz=min(min(l.p.z,r.p.z),min(a.p.z,b.p.z));
 if(minz<.025f)return;
 F u=min(min(l.p.x,r.p.x),min(a.p.x,b.p.x));
 F v=max(max(l.p.x,r.p.x),max(a.p.x,b.p.x));
 F p=min(min(l.p.y,r.p.y),min(a.p.y,b.p.y));
 F q=max(max(l.p.y,r.p.y),max(a.p.y,b.p.y));
 if(hidden(u-.25f,v+.25f,p-.25f,q+.25f,minz))return;
 const Vertex ring[]={l,r,b,a};
 int top=p==l.p.y?0:(p==r.p.y?1:(p==b.p.y?2:3));
 int i=top,k=top;
 int low=max(0,int(ceilf(p*2-.5f))+1),high=min(2*H,int(ceilf(q*2-.5f))+1);
 if(low>=high)return;
 Edge left,right;
 left.init(ring[top],ring[(top+1)&3]);
 right.init(ring[top],ring[(top+3)&3]);
 for(int j=low;j<high;j++){
  F y=.5f*j-.25f;
  if(y>=q)break;
  if(y<p)continue;
  while(y>=left.hi){i=(i+1)&3;left.init(ring[i],ring[(i+1)&3]);}
  while(y>=right.hi){k=(k+3)&3;right.init(ring[k],ring[(k+3)&3]);}
  End p0=left.at(y),p1=right.at(y);
  if(j&1)span<false>(p0,p1,j>>1,id);
  else span<true>(p0,p1,j>>1,id);
 }
}
inline bool culled(V a,V b,F r){
 return hidden(min(a.x,b.x)-r,max(a.x,b.x)+r,min(a.y,b.y)-r,max(a.y,b.y)+r,min(a.z,b.z));
}
inline F power4(F x){return sq(sq(x));}
inline F power8(F x){return power4(x*x);}
inline F power16(F x){return power8(x*x);}
inline F power32(F x){return power16(x*x);}
inline C leafShade(int i,int j,int n,const Surface& tex,F z){
 const Strip& b=strips[tex.id];
 F t=tex.u;int u=int(t);
 const Joint &a=joints[b.base+u],&c=joints[b.base+u+1];
 F v=tex.v;
 F tt=t-u;
 V normal=mix(a.n,c.n,tt),span=mix(a.span,c.span,tt);
 motion[n]={mix(a.mx,c.mx,tt),mix(a.my,c.my,tt)};
 F f=t/(b.length);
 F edge=abs(v);
 F width=cam.focal*b.halfWidth*max(.01f,1-f*f)/z;
 F sharp=ss(1.02f,7.f,width);
 F along=b.seed*53.7f+f*42;
 F line=sharp*(noise(v*11.4f+b.seed*40,along*.062f)-.46f);
 F ridge=.38f*v+.13f*ss(-.1f,.1f,v)-.069f+.198f*line;
 F water=noise(v*4+b.seed*64,along*.97f);
 ridge+=.104f*(water-.5f)*sharp;
 V m=(normal+span*ridge).norm();
 V eye=-cam.ray(i,j).norm();
 constexpr V light={-.249f,.822f,.512f};
 F dotEye=m.dot(eye),inv=dotEye<0?-1:1;
 F sky=m.y*inv;
 F angle=abs(dotEye),fresnel=power4(1-sat(angle));
 F backlight=max(0.f,-m.dot(light)*inv);
 V reflect=m*(2*dotEye)-eye;
 F cloud=ss(-.47f,.67f,reflect.y);
 F spec=power16(sat(light.dot(reflect)));
 F rim=.41f*sharp*ss(.81f,.991f,edge)+.26f*sharp*ss(.125f,.005f,edge);
 F shadow=b.shadow;
 F exposure=ss(.38f,.88f,f)*.71f+.29f;
 F env=(.515f+.42f*ss(-.84f,.94f,sky)+.58f*backlight);
 F brightness=(1+.36f*line+.12f*(water-.5f)*sharp+rim)*exposure*shadow;
 C leaf=mix(C(11,61,40),C(42,95,54),b.green)*env;
 F diffuse=cloud*(11+51*fresnel)+5*fresnel;
 F wet=(33*power8(sat(reflect.y)) + 184*spec)*(.26f+.65f*b.moisture+.44f*water);
 // Water trapped along the veins splits the sky highlight into small beads.
 F spike=0;
 if(width>.91f&&b.moisture>.22f){
  F q=along*1.24f;
  F d=frac(q)-.5f;
  F tangent=noise(floorf(q)+b.seed*34.1f,3.82f);
  F spot=sq(d*9.f)+sq((v-(tangent-.5f)*1.68f)*5.26f);
  spike=(.45f+1.17f*b.moisture)*ss(1.38f,.015f,spot)*ss(.41f,.89f,tangent);
 }
 F glow=brightness*(diffuse+wet*.951f+spike*238);
 return leaf*brightness+C(.853f,.941f,.938f)*glow;
}
inline void develop(){
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int i=y*W+x;
  const auto &a=uv[i],&b=subpixel[i].uv;
  Pixel &pixel=field[i];
  border[i].z=0;
  if(a.id==b.id){
   if(a.id<0){motion[i]={};continue;}
   Surface m{a.id,(a.u+b.u)*.5f,(a.v+b.v)*.5f};
   pixel.z=.5f*(pixel.z+subpixel[i].z);
   pixel.col=leafShade(x,y,i,m,pixel.z);
   continue;
  }
  // Keep both depths until the air has been integrated. Avoid a pale fringe
  // where the silhouette of a moving blade crosses another blade or the sky.
  motion[i]={};
  Pixel first=pixel,second{pixel.col,subpixel[i].z};
  if(a.id>=0)first.col=leafShade(x,y,i,a,first.z);
  Motion va=motion[i];
  if(b.id>=0)second.col=leafShade(x,y,i,b,second.z);
  if(a.id>=0&&b.id>=0){
   Motion vb=motion[i];
   motion[i]={.5f*(va.dx+vb.dx),.5f*(va.dy+vb.dy)};
  }
  if(first.z>second.z)swap(first,second);
  pixel=first;
  border[i]=second;
 }
}
// Detached seed heads are never culled by the motion of the supporting stalk.
void plumes(){
 for(auto &e:ears){
  Rng r{e.id+2134};
  V a=e.base,b=a+e.axis;
  F w=e.scale;
  C husk=mix(C(41,75,43),C(121,132,72),r());
  twig(a,b,.00165f*w,.00047f*w,husk*.68f,husk);
  for(int j=0;j<18;j++){
   F s=(j+.19f*r())/19.f;
   F dir=(j%2?1.f:-1.f);
   V mid=mix(a,b,s)+e.axis*(s*(1-s)*.07f);
   V head=mid+e.axis*(.09f+.098f*r())+V{dir*(.003f+.011f*r()),.004f,.012f*r.s()}*w;
   C c=husk*(.83f+.44f*r());
   twig(mid,head,.0012f*w,.00055f*w,c*.7f,c);
   if(e.d<5){
    V tip=head+e.axis*(.035f+.126f*r())+V{dir*.006f,.005f,.008f*r.s()}*w;
    twig(head,tip,.00041f*w,.00008f*w,c,c*1.25f);
   }
  }
 }
}
inline void bendReed(V root,Tilt f,F height,F shadow,U id,F groundDistance,int k){
 Rng q{id};
 F length=height*(k?.71f+.264f*q():1.f);
 F spread=q.s(),az=q.s();
 F phase=q()*tau,flex=.857f+.27f*q();
 F amp=min(1.46f,(f.bend-.021f*f.vel)*flex);
 F lens=.0073f+.0094f*q();
 F slope=.154f*spread+amp*.418f;
 F curve=.384f+amp*.925f+.186f*spread;
 F tint=q(),frost=q();
 F twist=.72f+2.68f*q();
 F pitch=phase+T*(5.46f+3.37f*tint)+f.bend*5.26f;
 F roll=phase+amp*.86f;
 F h=.89f+.21f*q();
 bool seedhead=frost>.972f&&k==0;
 F flutter=.112f*sinf(pitch)+.235f*spread;
 F waver=.098f*cosf(phase+T*4.26f);
 V p=root+V{.024f*spread,0,.042f*az};
 // Stagger mesh refinement over whole clumps. Trapezoidal integration
 // keeps endpoints aligned as the number of interior joints changes.
 F band=unit(hash32(id+981));
 bool near=groundDistance<7.67f+2.47f*band;
 int count=near?(groundDistance<3.44f+1.61f*band?15:11):7;
 F step=1.f/count;
 int first=joints.size(),index=strips.size();
 if(near)strips.push_back({id,(F)count,lens,tint,tint*tint,frost,shadow*h,first});
 Vertex left,right;
 V prev;
 F w0=0;C lastc;
 V dp{};
 V topAxis{},lastDerivative{};
 Motion flow{};
 int hit=-1;
 F age=0;
 if(near&&(id&7)==5){
  U seed=hash32(id+51972);
  F period=.598f+.811f*unit(seed);
  age=period*frac(T/period+unit(hash32(seed)));
  if(age<.235f)hit=int(count*(.66f+.33f*unit(hash32(seed+1))));
 }
 for(int a=0;a<=count;a++){
  F u=a*step,u2=u*u;
  F rt=phase+u*3.3f+T*2.86f;
  F flexion=u2+.43f*u*(1-u);
  F ang=slope+flexion*curve+u2*(flutter+.357f*u2+.11f*sinf(rt));
  F side=.21f*az*(.51f+u)+f.side*(.87f+u)+.049f*sinf(phase+u*2+T*5.4f)*u;
  F sa=sinf(ang),ca=cosf(ang),sb=sinf(side),cb=cosf(side);
  V axis={sa*cb,ca*cb,sb};
  if(a>0)p+=(topAxis+axis)*(.5f*length*step);
  V now=cam.screen(p);
  F taper=max(seedhead?.108f:.022f,1-u2*(.57f+.43f*u));
  F turn=roll+twist*u+waver*u2;
  if(near){
   V e={ca,-sa,0},b={sb*sa,sb*ca,-cb};
   V span=e*cosf(turn)+b*sinf(turn);
   V normal=b*cosf(turn)-e*sinf(turn);
   F da=(.418f+.925f*flexion)*f.vel*flex + u2*(.112f*cosf(pitch)*(5.46f+3.37f*tint+f.vel*5.26f)+.3146f*cosf(rt));
   F ds=f.torsion*(.87f+u)+.26f*cosf(phase+u*2+T*5.4f)*u;
   V derivative=e*(da*cb)-b*ds;
   if(a)dp+=(derivative+lastDerivative)*(.5f*length*step/60.f);
   lastDerivative=derivative;
   if(a==hit&&inside(now,385.f))spray.push_back({p,dp*60,id,age});
   V vel=cam.screen(p+dp)-now;
   flow={clamp(vel.x,-184.f,184.f),clamp(vel.y,-184.f,184.f)};
   joints.push_back({normal,span,flow.dx,flow.dy});
   V rightP=p+span*(taper*lens);
   V leftP=p-span*(taper*lens);
   Vertex l{cam.screen(leftP),min(a+.0f,count-.0001f),-1};
   Vertex r{cam.screen(rightP),min(a+.0f,count-.0001f),1};
   if(a)ribbon(left,right,l,r,index);
   left=l;right=r;
  }else{
   F w=cam.focal*lens*taper*(.28f+.72f*abs(cosf(turn)))/now.z;
   C c=mix(C(12,61,37),C(48,94,54),tint*tint)*(.26f+.74f*u)*shadow;
   if(a&&!culled(prev,now,max(w,w0)+.6f))stroke(prev,now,w0,w,lastc,c);
   w0=w;lastc=c;prev=now;
  }
  topAxis=axis;
 }
 if(seedhead&&groundDistance<13){
  V a=cam.screen(p);
  if(inside(a,1140)){
   F len=(.083f+.071f*q())*ss(.092f,.91f,groundDistance);
   ears.push_back({p,topAxis*len,a.z,.61f+.49f*q(),id,flow});
  }
 }
}
void blades(){
 solve();bed();
 fill_n(uv,N,Surface{});
 for(int i=0;i<N;i++)subpixel[i]={field[i].z,Surface{}};
 strips.clear();joints.clear();ears.clear();spray.clear();
 strips.reserve(128344);joints.reserve(1680000);ears.reserve(652);spray.reserve(1460);
 constexpr F spacing=.052f;
 int last=min(665,int((cam.pos.z+23.1f)/spacing));
 F s=sweep(T);
 for(int j=int((cam.pos.z-1.3f)/spacing);j<=last;j++){
  F d=j*spacing-cam.pos.z;
  F center=cam.pos.x+d*cam.fw.x;F span=2.6f+max(0.f,d)*1.2f;
  if(j==int((cam.pos.z-1.3f)/spacing)||j%12==0)reduce(d<10.2f);
  for(int i=int((center-span)/spacing);i<=int((center+span)/spacing);i++){
   U id=key(i,j);
   F lod=unit(id);
   if(d>11+11*lod)continue;
   Rng r{id+1};
   F x=(i+r())*spacing,z=(j+r())*spacing;
   F g=ground(x,z);
   V pos=cam.local({x,g+1.1f,z});
   if(pos.z<-.52f||abs(pos.x)>.79f*pos.z+1.51f||pos.y<-.354f*pos.z-.87f||pos.y>.41f*pos.z+.9f)continue;
   if(pos.z>2.1f){
    V p=cam.project(pos);
    F radius=1.96f*cam.focal/(p.z-.65f);
    if(hidden(p.x-radius,p.x+radius,p.y-radius,p.y+radius,p.z-1.16f))continue;
   }
   Tilt f=tap(x,z);
   F contact=ss(1.02f,.024f,sq(x+.39f-cam.pos.x)+sq(z-cam.pos.z-.26f));
   F anticip=ss(1.02f,.024f,sq(x+.39f-nextCam.pos.x)+sq(z-nextCam.pos.z-.26f));
   f.vel+=.463f*(anticip-contact)*60.f;
   f.torsion+=.099f*(anticip-contact)*60.f;
   f.bend+=.463f*contact;
   f.side+=.099f*contact;
   F h=(1.247f+.176f*noise(.91f*x,.705f*z)+.087f*noise(x*3,z*4))*(.846f+.169f*r());
   F shadow=.531f+.338f*noise(x*.67f,z*.88f)+.221f*noise(.46f*(x-s),z*.68f+T);
   shadow*=.828f+.584f*ss(.33f,.92f,f.bend);
   int count=2+(z<20.f&&r()>.46f);
   for(int k=0;k<count;k++)
    bendReed({x,g,z},f,h,shadow,hash32(id+U(k)*14819),d,k);
  }
 }
 develop();plumes();
}
}
