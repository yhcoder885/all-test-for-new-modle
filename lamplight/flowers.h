#pragma once
#include "valley.h"
namespace fieldwork {
struct Blossom{V p,n; F radius; U seed; C shade;};
inline V radial(V u,V v,F angle){return u*cosf(angle)+v*sinf(angle);}
void poppy(const Blossom &b,F phase,bool featured=false){
 V p=cam.screen(b.p);F radius=b.radius*cam.focal/max(p.z,.06f);
 if(!inside(p,3.5f*radius))return;
 Rng r{b.seed};
 V n=b.n,e=n.cross(up);
 if(e.dot(e)<.081f)e=n.cross(X);
 e=e.norm();V v=n.cross(e).norm();
 if(radius<2.6f){
 dot(p,radius,b.shade*1.23f);return;
 }
 int steps=featured?42:b.p.z<19?13:7;
 int rings=featured?12:b.p.z<19?5:3;
 C color=b.shade;
 for(int petal=0;petal<5;petal++){
 F curl=.285f+.32f*r(),w=(.89f+.21f*r())*(1-.053f*petal);
 F theta=phase+petal*(tau/5)+r.s()*.131f;
 F sz=(.92f+.12f*r())*(1-.024f*petal);
 F variant=r()*8;F quality=.64f+.352f*r();
 Node row[2][44];
 for(int j=0;j<=rings;j++){
 F u=j/(F)rings;
 for(int i=0;i<=steps;i++){
 F s=i*(2.f/steps)-1;
 F angle=theta+s*w*(.72f+.29f*u);
 V dir=radial(e,v,angle);
 F creases=.52f*sinf(27*s+variant)+.29f*cosf(54*s-u)+.34f*sinf(17*s-2*u);
 F vent=.069f*sinf(T*8.78f+theta*5.13f+variant+u*1.61f);
 F span=(.13f+u*(.88f+u*(.067f*creases+.054f*sinf(2.91f*s+theta)-.355f*powf(abs(s),4.3f))))*sz;
 F depth=-.251f+curl*sq(u)+u*(.11f+.24f*s*s+.061f*petal)+(.076f*creases+vent)*u*u;
 V world=b.p+(dir*span+n*depth)*b.radius;
 F transmission=sat(.41f+.57f*dir.dot(sun)+.37f*dir.y+.144f*creases);
 C c=color*(quality*(.39f+.136f*creases+.46f*transmission+.45f*u));
 c+=C(113,74,37)*(transmission*sq(u)+ss(.87f,1.f,u)*.35f);
 c=mix(C(23,11,18),c,ss(.056f,.36f+.074f*sinf(s*4.31f),u));
 auto a=row[j&1]+i,d=row[(j+1)&1]+i;
 *a=nd(world,c);
 if(j&&i)quad(a[-1],a[0],d[0],d[-1]);
 }}}
 // Ring of stamens and ribbed seed capsule.
 V heart=b.p+n*b.radius*.035f;
 dot(cam.screen(heart),radius*.198f,C(57,29,17));
 if(radius<=9)return;
 int number=featured?171:radius>25?71:24;
 for(int i=0;i<number;i++){
 F angle=i*2.4f+.13f*r();
 V d=radial(e,v,angle);
 V q=heart+(d*(.149f+.145f*r())+n*(.012f+.106f*r()))*b.radius;
 V tip=cam.screen(q);
 C gold=mix(C(74,37,13),C(255,188,76),r());
 stroke(cam.screen(heart+d*(.09f*b.radius)),tip,.54f,.325f,C(52,23,15),gold*.71f);
 dot(tip,max(.61f,radius*.011f),gold);
 }
 V cap=cam.screen(heart+n*(b.radius*.096f));
 dot(cap,radius*.124f,C(63,67,22));
 for(int i=0;i<15;i++){
 V edge=cam.screen(heart+(n*.101f+radial(e,v,i*tau/15)*.114f)*b.radius);
 stroke(cap-Z*.002f,edge,.31f,radius*.016f,C(231,181,99),C(130,121,55));
 }
}
void chamomile(const Blossom& b,bool gold){
 V center=cam.screen(b.p);F size=b.radius*cam.focal/max(center.z,.031f);
 if(!inside(center,2.2f*size))return;
 if(size<2.92f){dot(center,size,b.shade);return;}
 Rng r{b.seed};
 V e=X.cross(b.n).norm(),v=b.n.cross(e);
 int k=gold?8:13;
 F theta=r()*6;
 for(int i=0;i<k;i++){
 F angle=(i+r.s()*.11f)*tau/k+theta;
 V dir=radial(e,v,angle),perp=dir.cross(b.n);
 F len=b.radius*(.84f+.26f*r());
 F fold=.12f*r.s()+.09f*cosf(theta+T*6+angle);
 V a=b.p+(dir*.12f-b.n*.042f)*len,m=b.p+(dir*.66f+b.n*(fold*.25f+.04f))*len;
 V p=b.p+(dir+b.n*fold)*len;
 C edge=b.shade*(.883f+.33f*r()+.21f*dir.y);
 C c=mix(edge,C(200,147,47),.49f);
 F w=gold?.271f:.139f;
 if(size>11){
 V s=perp*(len*w);
 face(a-s*.023f,m-s,p-s*.493f,p,c,edge*.84f,edge,edge*1.04f);
 face(a+s*.023f,m+s,p+s*.493f,p,c,edge,edge*1.12f,edge);
 }else{
 stroke(cam.screen(a),cam.screen(m),size*.056f,w*size,c,edge);
 stroke(cam.screen(m),cam.screen(p),w*size,.32f*w*size,edge,edge*1.09f);
 }}
 V axis=cam.screen(b.p+b.n*b.radius*.131f);
 dot(axis,size*.262f,C(164,84,19));
 axis.z-=.011f;
 dot(axis,size*.177f,C(245,162,24));
 if(size>8.f)for(int i=0;i<29;i++){
 F d=size*.22f*sqrtf(r()),a=6.28f*r();V p=axis+V{d*cosf(a),d*sinf(a),-.003f};
 dot(p,max(.48f,size*.041f),C(259,187,63)*(.58f+r()*.79f));
 }}
void lupine(V p,V axis,F h,C tint,U seed){
 Rng r{seed};
 V a=cam.screen(p),b=cam.screen(p+axis*h);
 F scale=cam.focal/max(.03f,a.z);
 if(!inside(a,scale*h*1.38f)&&!inside(b,scale*h*1.38f))return;
 twig(p,p+axis*h,.0023f,.001f,C(73,89,33),C(184,158,77));
 F phase=r()*6;
 int rings=scale*h>47?46:25;
 for(int j=0;j<rings;j++){
 F u=j/float(rings),theta=j*2.4f+phase;
 V side=V{cosf(theta),0,sinf(theta)};
 F w=(1-u*.66f)*(.78f+.32f*r())*h;
 V pos=p+axis*(u*h);
 V left=pos+side*(.095f*w)+up*(.041f*w);
 V q=cam.screen(left);
 F rr=.042f*scale*w;
 C c=mix(tint,C(244,195,206),.62f*sq(u))*(.64f+.32f*r()+.41f*ss(-1,1,side.z));
 V tip=cam.screen(left+up*(.083f*w)+side*(.039f*w));
 stroke(q,tip,rr*.96f,rr*.686f,c*.83f,c*1.31f);
 dot(q,rr*.86f,c*.84f);
 if(rr>1.5f){
 V top=cam.screen(left+(up+side*.51f)*(.043f*w));
 stroke(q-Z*.005f,top-Z*.005f,.64f*rr,rr*.52f,c*.69f,c*1.32f);
 dot(q-Z*.002f,rr*.44f,C(215,164,126),.362f);
 }
 }}
void stem(V base,V top,F rad,F phase,C hue,bool leaves=true){
 int count=top.z-cam.pos.z>6?3:6;V prev=base;
 C a=hue*.4f;
 for(int i=1;i<=count;i++){
 F u=i/float(count);
 V d=top-base;V p=base+V{d.x*u*(.3f+.7f*u),u*d.y,d.z*u} +V{sinf(phase),0,cosf(phase)}*(.121f*u*(1-u));
 C b=hue*(.37f+.83f*u);
 twig(prev,p,rad,rad*.82f,a,b);
 if(leaves&&i<count&&i%2==1){
 V q=p+V{cosf(phase+i*4.6f)*.137f,.091f,sinf(phase+i*4.6f)*.117f};
 V half=mix(p,q,.58f)+up*.015f;
 twig(p,half,.002f,.0083f,b*.73f,b*1.05f);twig(half,q,.0083f,.0006f,b*1.05f,b*.81f);
 }
 prev=p;a=b;
 }}
void featured(){
 V root={.483f,earth(.483f,4.54f),4.54f};
 F force=breeze(root.x,root.z,T);
 V p=root+V{.072f+.57f*force,1.045f-.3f*force*force+.015f*sinf(T*3),-.106f+.095f*force};
 V n=V{-.224f+.92f*force,.327f+.184f*sinf(T*4),-.85f}.norm();
 stem(root,p,.0048f,2,C(143,131,43));
 poppy({p,n,.093f,3780231,C(247,45,30)},.52f+.71f*force,true);
}
void meadow(){
 for(int j=int((cam.pos.z-.92f)*5);j<169;j++){
 F depth=j*.2f-cam.pos.z;
 if(depth>23)break;
 for(int i=int(-11-6.45f*depth);i<=int(11+6.45f*depth);i++){
 U id=key(i+6343,j);
 Rng r{id};F x=.2f*(i+r()),z=.2f*(j+r());
 F right=cam.rt.dot({x-cam.pos.x,0,z-cam.pos.z});
 if(abs(right)>1.05f+.92f*max(0.f,depth))continue;
 F patch=noise(x*1.12f,z*1.31f);
 F frequency=.53f+.23f*patch;
 if(r()>frequency||depth>15+r()*9)continue;
 F y=earth(x,z);
 V base={x,y,z};
 F amp=breeze(x,z,T),phase=tau*r(),rnd=r();
 F species=r()*.68f+.32f*noise(x*1.63f+7,z*1.59f);
 F force=amp*(.49f+.47f*r())+.045f*sinf(T*4.4f+phase);
 F growth=.72f+.36f*r()+.094f*(patch-.41f);
 F xz=.134f*r.s()+force;
 F front=.173f*r.s()+.039f*sinf(phase+T*2.47f);
 F alpha=1-.37f*force*force;
 V tip=base+V{xz,growth*alpha,front};
 V normal=V{r.s()*.935f+force,.27f+.69f*r(),-.56f+.79f*r()}.norm();
 F light=(.67f+.57f*r())*(.78f+.38f*rainshadow(x,z));
 F clear=ss(.62f,.21f,abs(x-.5f))*ss(1.97f,.24f,abs(z-3.49f));
 growth*=1-.39f*clear;
 tip.y=base.y+growth*alpha;

 C hue=C(76,82,28)*light;
 stem(base,tip,.00246f,phase,hue,depth<8.8f);
 if(species<.189f){
 V axis=V{xz*.84f+force*.66f,1,front}.norm();
 lupine(tip,axis,.204f+.178f*r(),mix(C(67,47,117),C(152,101,186),rnd)*light,id);
 }else if(species>.716f){
 C c=mix(C(161,16,23),C(248,51,22),rnd)*light;
 poppy({tip,normal,.034f+.036f*r(),id,c},phase+force*.71f);
 }else{
 bool butter=species<.426f;
 C c=(butter?C(255,148,17):C(251,239,199))*light;
 F size=.021f+.025f*r();
 chamomile({tip,normal,size,id,c},butter);
 if(rnd>.42f&&depth<12){
 V fork=tip+V{.112f*r.s(),-.101f*r(),.109f*r.s()};
 twig(mix(base,tip,.73f),fork,.0015f,.001f,hue*.71f,hue);
 chamomile({fork,(normal+X*r.s()*.59f).norm(),size*.73f,id+6,c},butter);
 }}
 }}
 featured();
}
}
