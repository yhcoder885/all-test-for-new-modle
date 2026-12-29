#pragma once
#include "lens.h"
namespace film::shutter{
struct Memory {C color;F z;};
Img<C> history,stabilized;
Img<F> zbuf;
Img<V> movement;
View previous;
int tick=-240;
V jitter,prior;
const V taps[8]={
 {-.17f,-.29f,0},{.24f,.053f,0},{-.29f,.21f,0},{.062f,-.14f,0},
 {-.072f,.314f,0},{.313f,-.25f,0},{-.346f,-.031f,0},{.153f,.138f,0}};
bool continuous=false,firstOfShot=false;
void open(bool sequenceRender){
 continuous=sequenceRender&&tick==frame-1&&sequence((frame-.98f)/fps)==stage;
 firstOfShot=sequence((frame-1.f)/fps)!=stage;
 // The shutter cannot borrow a transform from the other side of a cut.
 // At the first frame use the derivative looking into the new take.
 previous=continuous?previous:camera(t+(firstOfShot?1.f:-1.f)/fps);
 prior=jitter;
 jitter=sequenceRender?taps[frame&7]:V{};
 tick=frame;
}
inline V low(V a,V b){return {min(a.x,b.x),min(a.y,b.y),min(a.z,b.z)};}
inline V high(V a,V b){return {max(a.x,b.x),max(a.y,b.y),max(a.z,b.z)};}
void expose(){
 // Reproject the rigid room in world space and the paper in boat space.
 // Changing water facets and transparent surfaces have shorter history.
 history.resize(W,H);stabilized.resize(W,H);zbuf.resize(W,H);movement.resize(W,H);
 V droplet=stage==1?spline(t-1.f/fps,ascending)-spline(t,ascending):V{};
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  auto s=image(i,j);
  V d=eye.ray(i+.5f+jitter.x,j+.5f+jitter.y);
  V p=eye.pos+d*s.depth;
  if(s.layer==3&&continuous)p=lastShip.world(ship.local(p));
  if(s.layer==4){
   if(stage==2&&continuous){
    F weight=ss(.377f,.021f,length(p-ship.p));
    p+=weight*(lastShip.world(ship.local(p))-p);
   }else p+=droplet;
  }
  V q=previous.screen(p);
  V v={q.x-(i+.5f+jitter.x),q.y-(j+.5f+jitter.y),0};
  if(firstOfShot)v=-v;
  F speed=sqrtf(v.x*v.x+v.y*v.y);
  v*=min(1.f,W*.0371f/(.0001f+speed));
  movement(i,j)=v;
  C c=exposed(i,j);
  if(continuous&&q.z>0&&q.x>1.1f&&q.x<W-1.1f&&q.y>1.1f&&q.y<H-1.1f){
   F x=q.x-prior.x-.5f,y=q.y-prior.y-.5f;
   F past=zbuf(int(x+.5f),int(y+.5f));
   F delta=abs(past-length(p-previous.pos));
   F match=ss(.024f+.068f*past,.0008f+.005f*past,delta);
   if(match>0){
    C prev=history.sample(x,y);
    auto left=exposed(max(0,i-1),j),right=exposed(min(W-1,i+1),j);
    auto top=exposed(i,max(0,j-1)),bottom=exposed(i,min(H-1,j+1));
    V lo=low(c,low(low(left,right),low(top,bottom)));
    V hi=high(c,high(high(left,right),high(top,bottom)));
    C pad=C(.00016f)+(hi-lo)*.08f+c*.023f;
    prev=low(hi+pad,high(lo-pad,prev));
    F weight=s.layer==1?.667f:s.layer==3?.539f:s.layer==2?.313f:.373f;
    F scale=(.046f+luma(prev))/(.046f+luma(c));
    F correct=1.f/(1.f+(scale-1.f)*.536f);
    c=mix(c,prev,min(.744f,weight*match*correct));
   }
  }
  stabilized(i,j)=c;
 }
 swap(history,stabilized);
 for(int k=0;k<W*H;k++)zbuf[k]=image[k].depth;
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  F depth=zbuf(i,j);
  V offset=movement(i,j)*.474f;
  int n=clamp(int(.91f+length(offset)/1.26f),0,13);
  if(n==0){
   exposed(i,j)=history(i,j);
   continue;
  }
  C c=history(i,j);
  F weight=1;
  float shutter=.13f*(.5f-(j+.5f)/H);
  float angle=uniform(key(i,j))-.5f;
  for(int k=0;k<n;k++){
   F time=shutter+((k+.5f+.64f*angle)/n-.5f);
   F x=clamp(i+offset.x*time,0.f,W-1.001f),y=clamp(j+offset.y*time,0.f,H-1.001f);
   F z=zbuf(int(x+.5f),int(y+.5f));
   F a=(1.f-.33f*sq(time*2.f))*ss(.71f*depth,.058f*depth,abs(z-depth));
   c+=history.sample(x,y)*a;weight+=a;
  }
  exposed(i,j)=c/weight;
 }
 previous=eye;lastShip=ship;
}
}

