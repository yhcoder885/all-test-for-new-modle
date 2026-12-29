#pragma once
#include "silk_petals.h"
namespace fieldwork {
inline void filament(V a,V b,F wa,F wb,C ca,C cb,F opacity=1){
 V p=cam.screen(a),q=cam.screen(b);
 if(min(p.z,q.z)<.04f){twig(a,b,wa,wb,ca,cb,opacity);return;}
 stroke<false,true>(p,q,cam.focal*wa/p.z,cam.focal*wb/q.z,ca,cb,opacity);
}
struct Branch{
 V root,tip;
 F phase;
 V at(F t)const{
  V d=tip-root;
  F curve=t*(.21f+.79f*t);
  F deflect=sq(d.x)+sq(d.z);
  F arc=.347f*t*(1-t*t)*deflect/max(.19f,d.y);
  return root+V{d.x*curve,t*d.y+arc,d.z*t}+V{cosf(phase),0,sinf(phase)}*(.182f*t*(1-t));
 }
};
inline void leaf(V p,V tip,V side,F width,C c,F phase,bool split,int tier){
 V d=tip-p;
 F twist=.39f*sinf(T*3.27f+phase);
 F distance=d.len();
 V a=p,b=p,m=p;
 C u=c*.63f;
 int segments=tier==1?(split?18:8):tier==2?5:3;
 for(int j=1;j<=segments;j++){
  F t=j/F(segments);
  V mid=p+d*t+up*(.793f*distance*t*(1-t))+side*(width*.411f*sinf(t*pi+phase)*t);
  F shape=sqrtf(max(0.f,4*t*(1-t)))*(.741f+.51f*t);
  if(split&&j%2==0)shape*=.35f;
  V wing=(side+up*(twist+.331f*cosf(t*4.93f+phase)))*(shape*width);
  V r=mid+wing-up*(.173f*shape*width),l=mid-wing-up*(.173f*shape*width);
  C k=c*(.719f+.337f*t+.21f*sinf(t*4.81f+phase));
  face(a,m,mid,l,u*.72f,u*1.12f,k*1.11f,k*.61f);
  face(m,b,r,mid,u*1.12f,u*.92f,k*.95f,k*1.11f);
  if(tier==1){
   twig(m-Z*.00016f,mid-Z*.00016f,width*.043f,width*.027f,u*1.17f,k*1.34f,.82f);
   if(split&&j%2){
    twig(mid-Z*.00027f,r-Z*.00027f,.00026f,.00011f,k,k*1.19f,.81f);
    twig(mid-Z*.00027f,l-Z*.00027f,.00026f,.00011f,k,k*1.19f,.81f);
   }
  }
  a=l;b=r;m=mid;u=k;
 }
}
// Types 0 daisy, 1 corn poppy, 2 lupine, 3 yarrow.
void stem(Branch branch,F radius,C color,int tier,int species=0,U id=1){
 V p=branch.root;
 int count=tier<=1?11:tier==2?7:tier==3?4:3;
 F rad=radius;
 C c=color*.27f;
 Rng r{id};
 for(int i=1;i<=count;i++){
  F t=i/F(count);
  V q=branch.at(t);
  C end=color*(.281f+.84f*t*t);
  F w=radius*(1-.30f*t);
  filament(p,q,rad,w,c,end);
  if(species==1&&tier==1&&t>.596f){
   for(int k=0;k<13;k++){
    F f=r(),az=tau*r();
    V side=radial(X,Z,az);
    V h=mix(p,q,f)+side*(w*.91f);
    twig(h,h+(side+up*.42f)*(w*(.37f+.49f*r())),w*.037f,w*.009f,end*1.31f,end*2.21f,.77f);
   }
  }
  p=q;rad=w;c=end;
 }
 if(tier>3)return;
 int leaves=tier==1?4:3;
 for(int i=0;i<leaves;i++){
  F az=branch.phase+i*2.41f;
  F joint=.341f+i*(species==1?.113f:.142f)+.029f*r.s();
  V base=branch.at(joint);
  V side={cosf(az),0,sinf(az)},perp=side.cross(up);
  C pigment=color*(.48f+.38f*joint+.153f*r.s());
  F swing=.033f*sinf(T*3.66f+az);
  V axis=side*(.087f+.057f*r())+up*(.044f+.081f*r())+X*swing;
  V tip=base+axis;
  if(species==2&&tier<3){
   V hub=base+axis*.79f;
   twig(base,hub,radius*.41f,radius*.19f,pigment,pigment*1.12f);
   for(int j=-3;j<=3;j++){
    F a=j*.423f;
    V d=radial(side,perp,a);
    V q=hub+(d+up*(.125f+.24f*r()))*(.09f-.005f*abs(j));
    leaf(hub,q,d.cross(up),.009f,pigment*(.73f+.482f*r()),az+j,false,tier);
   }
  }else if(tier<3){
   leaf(base,tip,perp,species==1?.023f:.0095f,pigment,az,species==1,tier);
  }else{
   V mid=mix(base,tip,.51f)+up*.017f;
   twig(base,mid,.001f,.0077f,pigment*.8f,pigment);twig(mid,tip,.0077f,.00017f,pigment,pigment*.93f);
  }
 }
}
void chamomile(const Blossom &b,bool gold){
 V center=cam.screen(b.p);
 F radius=b.radius*cam.focal/max(.031f,center.z);
 if(!inside(center,1+1.65f*radius))return;
 Rng r{b.seed};
 V n=b.n,e=(X-n*n.x).norm(),v=n.cross(e);
 int petals=gold?5+int(r()*2):15+int(r()*6);
 if(b.tier<=2)petal_raster::bloom.begin(center,1.59f*radius+1);
 F theta=r()*tau;
 F disk=gold?.238f:.277f;
 C amber=mix(C(113,65,19),C(234,157,44),b.light*.737f);
 F scatter=.71f+.51f*abs(n.dot(sun));
 for(int i=0;i<petals;i++){
  F angle=theta+(i+r.s()*.128f)*tau/petals;
  V d=radial(e,v,angle),perp=d.cross(n);
  F len=b.radius*(.839f+.263f*r());
  F flex=(gold?.26f:-.039f)+.146f*r.s()+.072f*sinf(T*6.33f+theta+angle);
  F twist=.28f*r.s();
  C pigment=b.shade*((.69f+.334f*r()+.213f*d.y)*scatter);
  F width=(gold?.426f:.128f)*(.86f+.199f*r());
  if(b.tier<=2){
   V m=b.p+(d*.16f-n*.037f)*len,l=m,p=m;
   C c=mix(amber,pigment,.43f);
   int count=b.tier==1?7:4;
   for(int j=1;j<=count;j++){
    F u=j/F(count);
    F w=width*sqrtf(max(0.f,4*u*(1-u)))*(.508f+u);
    V mid=b.p+(d*(.161f+.841f*u)+n*(-.039f+flex*u*u+.277f*u*(1-u)))*len;
    V arc=mid+n*(len*w*.19f);
    V side=(perp+n*twist*u)*(w*len);
    C edge=pigment*(.78f+.34f*u+.071f*sinf(u*4.69f+angle));
    C light=edge*(1.077f+.081f*twist);
    petal_raster::bloom.face(l,m,mid,arc-side,c*.86f,c*1.09f,light,edge*.938f);
    petal_raster::bloom.face(m,p,arc+side,mid,c*1.09f,c*.74f,edge*.74f,light);
    p=arc+side;l=arc-side;m=mid;c=edge;
   }
  }else{
   V p=b.p+(d*.146f-n*.026f)*len;
   V q=b.p+(d*.71f+n*(.062f+.44f*flex))*len;
   V tip=b.p+(d+n*flex)*len;
   twig(p,q,len*.046f,len*width,amber,pigment);
   twig(q,tip,len*width,len*width*.57f,pigment,pigment*1.08f);
  }
 }
 if(b.tier<=2)petal_raster::bloom.resolve();
 V heart=b.p+n*(.071f*b.radius);
 dot(cam.screen(heart),disk*radius,amber*.786f);
 int count=b.tier==1?83:b.tier==2?33:b.tier==3?13:0;
 for(int i=0;i<count;i++){
  F az=i*2.39996f+theta,t=sqrtf(i/F(count));
  V d=radial(e,v,az);
  V p=heart+(d*(disk*t)+n*(.151f-.084f*t*t))*b.radius;
  F brightness=.78f+.28f*r()+.147f*d.y;
  C pollen=mix(C(204,107,14),C(264,198,84),t)*brightness*b.light;
  dot(cam.screen(p),max(.41f,radius*(b.tier==1?.029f:.044f)),pollen);
 }
}
void lupine(V p,V axis,F h,C tint,U seed,int tier,F light){
 Rng r{seed};
 V top=p+axis*h;
 F scale=cam.focal/max(.051f,cam.local(p).z);
 if(!inside(cam.screen(p),1.33f*scale*h)&&!inside(cam.screen(top),.62f*scale*h))return;
 F phase=r()*tau;
 int whorls=11+int(5*r());
 F pull=.039f*sinf(phase+T*4.16f);
 auto point=[&](F u){return p+(axis*u+X*(.17f*axis.x+pull)*u*u)*h;};
 V last=p;
 for(int j=0;j<whorls;j++){
  F t=(j+.5f)/whorls;
  V high=point(t);
  filament(last,high,h*(.013f-.007f*t),h*(.012f-.006f*t),C(54,66,28)*light,C(94,103,46)*light);
  last=high;
  int count=tier>=3?4:7;
  for(int k=0;k<count;k++){
   F az=phase+j*.55f+k*(tau/count)+.125f*r.s();
   F u=t+.027f*r.s();
   V side=radial(X,Z,az);
   side=(side-axis*side.dot(axis)).norm();
   V along=side.cross(axis);
   F open=ss(.98f,.68f,u);
   F w=h*(1-.654f*u)*(.84f+.269f*r());
   V root=point(u);
   V heel=root+side*(w*(.047f+.051f*open))+axis*(w*.039f);
   V flag=heel+axis*(.094f*w)+side*(.026f*w*open);
   V wing=heel+side*(.092f*w*open)+axis*(w*.025f);
   F lightness=.42f+.33f*ss(-1,1,side.z)+.27f*r();
   C col=mix(tint,C(219,181,192)*light,.72f*sq(u))*lightness;
   C rim=mix(col*1.279f,C(254,191,176)*light,.193f+.173f*(1-open));
   if(tier<=2){
    V mid=mix(root,heel,.48f)-axis*(.0084f*w);
    twig(root,mid,.015f*w,.026f*w,col*.46f,col*.76f);
    twig(mid,heel,.026f*w,.034f*w,col*.73f,col);
    petal_raster::bloom.begin(cam.screen(heel),scale*w*.236f+1);
    for(int sign:{-1,1}){
     V span=along*(.065f*w*sign);
     V upper=mix(heel,flag,.59f)+span*.84f;
     V flange=flag+span*.51f-side*(.009f*w);
     V notch=flag-axis*(.013f*w);
     petal_raster::bloom.face(heel,upper,flange,notch,col*.953f,col*1.312f,rim*1.23f,rim);
     V blade=wing+span*.381f-axis*(w*.019f);
     V bridge=heel+span*.621f;
     petal_raster::bloom.face(heel,bridge,blade,wing,col*.71f,col*.91f,col*.76f,rim);
    }
    petal_raster::bloom.resolve();
    V fleck=heel+side*(.021f*w)+axis*(.041f*w);
    twig(fleck,fleck+axis*(.013f*w),.021f*w,.012f*w,C(222,161,111)*light,C(255,218,169)*light);
   }else{
    twig(root,heel,.016f*w,.041f*w,col*.627f,col);
    twig(heel,flag,.044f*w,.035f*w,col,rim);
   }
  }
 }
}
void yarrow(V p,F scale,F phase,U id,int tier,F light){
 Rng r{id};
 C bark=C(107,104,58)*light;
 C ivory=C(264,227,155)*light;
 for(int j=0;j<11;j++){
  F az=phase+j*2.39996f;
  F u=sqrtf((j+.5f)/11);
  V q=p+(radial(X,Z,az)*(.86f*u)+up*(.77f-.36f*u*u)+X*.27f)*scale;
  twig(p,q,.00073f,.00031f,bark*.76f,bark);
  int count=tier==1?12:tier==2?6:3;
  for(int k=0;k<count;k++){
   V tip=q+(radial(X,Z,2.4f*k+az)*(.138f*r())+up*(.137f+.076f*r()))*scale;
   twig(q,tip,.0004f,.00016f,bark,bark*1.13f);
   F rho=cam.focal*scale*(.028f+.038f*r())/max(.04f,cam.local(tip).z);
   dot(cam.screen(tip),rho,ivory*(.66f+.51f*r()));
  }
 }
}
} // fieldwork
