// Two synchronized views of the wetland. Both use the live geometry. Reflected
// rays use a flipped projection in the plane of the water and a ripple slope.
#pragma once
#include "core.hpp"
enum Mat { SKY,EARTH,HERB,SPIRE,TIMBER,POST,NAIL,TRUNK,LEAF,CLAP,ROOF,WIN,LAMP,STNR,STNL,LINE,WATER,FALL };
struct A {
 V p;
 V c;
 V vel;
 A(V p_,V c_,V v_=0):p(p_),c(c_),vel(v_){}
 A(){}
};
A interpolate(A a,A b,float s){return {ler(a.p,b.p,s),ler(a.c,b.c,s),ler(a.vel,b.vel,s)};}
struct B {
 float x,y,w;
 V c;
 float dx,dy;
};
struct Tr {
 B a,b,c;
 int mat;
};
struct Px{
 float w; V col;
 float dx,dy;
 int m;
};
constexpr int block=48;
struct View {
 int nx,ny;
 float scale, horizon;
 bool mirror;
 vector<vector<int>> bins;
 vector<Px> buf;
 vector<Tr> trs;
 void start(int x,int y,bool reflection){
  nx=x;ny=y;scale=float(nx)/W;mirror=reflection;
  buf.assign(nx*ny,Px{});
  bins.resize((ny+block-1)/block);
  trs.reserve(110000);
  horizon=.5f*ny+scale*eye.focal*eye.f.y;
 }
 B cast(A a)const{
  V p=a.p,q=a.p-a.vel*(dt*.48f);
  if(mirror){p.y=-p.y;q.y=-q.y;}
  P s=eye.project(p),l=lastEye.project(q);
  return {s.x*scale-.5f,s.y*scale-.5f,s.z>0?1.f/s.z:-1.f,a.c,s.x-l.x,s.y-l.y};
 }
 void add(B a,B b,B c,int m){
  float l=min(a.x,min(b.x,c.x)),r=max(a.x,max(b.x,c.x));
  float t=min(a.y,min(b.y,c.y)),v=max(a.y,max(b.y,c.y));
  if(l>nx-1||r<0||t>ny-1||v<0)return;
  if(ceilf(l)>r||ceilf(t)>v)return;
  int i=max(0,int(t))/block,j=min(ny-1,int(v))/block;
  int id=trs.size();
  for(int y=i;y<=j;y++)bins[y].push_back(id);
  trs.push_back({a,b,c,m});
  if(trs.size()>=108000)flush();
 }
 void push(A a,A b,A c,int m){
  if(mirror&&(m==WATER||max(a.p.y,max(b.p.y,c.p.y))<-.0001f))return;
  B p=cast(a),q=cast(b),r=cast(c);
  if(p.w>0&&q.w>0&&r.w>0&&p.w<20&&q.w<20&&r.w<20){add(p,q,r,m);return;}
  if((p.w<0||p.w>20)&&(q.w<0||q.w>20)&&(r.w<0||r.w>20))return;
  if(m==HERB||m==LEAF||m==SPIRE)return;
  A list[]={a,b,c,a};
  B out[5];
  int n=0;
  for(int i=0;i<3;i++){
   A s=list[i],d=list[i+1];
   V o=s.p,v=d.p;
   if(mirror){o.y=-o.y;v.y=-v.y;}
   float so=dot(o-eye.o,eye.f)-.056f,sd=dot(v-eye.o,eye.f)-.056f;
   if(so>=0)out[n++]=cast(s);
   if((so<0)!=(sd<0))out[n++]=cast(interpolate(s,d,so/(so-sd)));
  }
  for(int i=2;i<n;i++)add(out[0],out[i-1],out[i],m);
 }
 void draw(const Tr &tri,int y0,int y1){
  B a=tri.a,b=tri.b,c=tri.c;
  if(b.y<a.y)swap(a,b);
  if(c.y<a.y)swap(a,c);
  if(c.y<b.y)swap(b,c);
  int mn=max(y0,int(ceilf(a.y))),mx=min(y1-1,int(floorf(c.y)));
  if(mn>mx)return;
  float bx=b.x-a.x,cx=c.x-a.x,by=b.y-a.y,cy=c.y-a.y;
  float det=bx*cy-cx*by;
  if(fabsf(det)<1.e-8f)return;
  float inv=1.f/det,bdx=cy*inv,cdx=-by*inv;
  float bdy=-cx*inv,cdy=bx*inv,ac=cx/max(cy,1.e-8f),ab=bx/max(by,1.e-8f),bc=(c.x-b.x)/max(c.y-b.y,1.e-8f);
  for(int y=mn;y<=mx;y++){
   float dy=y-a.y;
   float X=a.x+ac*dy,Y=y<b.y?a.x+ab*dy:b.x+bc*(y-b.y);
   int x0=max(0,int(ceilf(min(X,Y)))),x1=min(nx-1,int(floorf(max(X,Y))));
   Px* d=buf.data()+nx*y;
   float b0=bdy*dy,c0=cdy*dy;
   for(int x=x0;x<=x1;x++){
    float dx=x-a.x,u=bdx*dx+b0,v=cdx*dx+c0;
    float wa=(1.f-u-v)*a.w,wb=u*b.w,wc=v*c.w,w=wa+wb+wc;
    if(w<=d[x].w)continue;
    float ww=1.f/w;wb*=ww;wc*=ww;wa=1.f-wb-wc;
    d[x]={w,a.c*wa+b.c*wb+c.c*wc,a.dx*wa+b.dx*wb+c.dx*wc,a.dy*wa+b.dy*wb+c.dy*wc,tri.mat};
   }
  }
 }
 void flush(){
  #pragma omp parallel for schedule(dynamic,1)
  for(int row=0;row<int(bins.size());row++){
   for(int id:bins[row])draw(trs[id],row*block,min(ny,row*block+block));
   bins[row].clear();
  }
  trs.clear();
 }
};
View mainview,mirror;
bool reflections;
struct CliffFacet {V p,q,r,c; int mat;};
vector<CliffFacet> cliffs;
bool savingCliffs=false;
inline void tri(A a,A b,A c,int m){
 if(savingCliffs){cliffs.push_back({a.p,b.p,c.p,a.c,m});return;}
 mainview.push(a,b,c,m);
 if(reflections)mirror.push(a,b,c,m);
}
inline void face(A a,A b,A c,A d,int m){tri(a,b,c,m);tri(a,c,d,m);}
inline void panel(V a,V b,V c,V d,V col,int m){
 face({a,col},{b,col},{c,col},{d,col},m);
}
void box(V o,V x,V y,V z,V col,int m){
 panel(o-x+y-z,o-x+y+z,o+x+y+z,o+x+y-z,col*1.38f,m);
 panel(o-x-y-z,o-x-y+z,o+x-y+z,o+x-y-z,col*.24f,m);
 panel(o-x-y-z,o+x-y-z,o+x+y-z,o-x+y-z,col*.77f,m);
 panel(o-x-y+z,o+x-y+z,o+x+y+z,o-x+y+z,col*.62f,m);
 panel(o-x-y-z,o-x-y+z,o-x+y+z,o-x+y-z,col*.57f,m);
 panel(o+x-y-z,o+x-y+z,o+x+y+z,o+x+y-z,col*.98f,m);
}
void roundBar(V a,V b,float ra,float rb,V col,int mat,int sides=7,V va=0,V vb=0,float bark=0){
 V axis=unit(b-a),n=norm(fabsf(axis.x)>.92f?up:V(1,0,0),axis),k=cross(axis,n);
 A u,v;
 for(int i=0;i<=sides;i++){
  float ang=TAU*i/sides;
  V rad=n*cosf(ang)+k*sinf(ang);
  float light=.81f+.48f*rad.y+.15f*rad.x-.09f*rad.z;
  float rfac=1.f+bark*nf(rad.x*11.f,rad.z*9.f);
  A s(a+rad*(ra*rfac),col*light,va),d(b+rad*(rb*rfac),col*light,vb);
  if(i)face(u,v,d,s,mat);
  u=s;v=d;
 }
}
inline bool onscreen(V p,float radius){
 P v=eye.project(p);
 if(v.z<.02f-radius)return false;
 if(v.z<radius*1.2f)return true;
 float margin=eye.focal*radius*1.7f/v.z;
 return v.x>=-margin&&v.x<=W+margin&&v.y<H+margin&&(reflections||v.y>=-margin);
}

