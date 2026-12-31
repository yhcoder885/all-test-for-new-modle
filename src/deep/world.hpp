#pragma once
#include "light.hpp"
static int shot,w,h,fps,quality;
static float T;    // seconds relative to cut into the water
static float local;
static v sun=unit(v(-.28f,.235f,1.0f));
static float heightAt(float x,float z) {
 float val=-9.7f+1.1f*fb(x*.13f,z*.14f,4)+.36f*fb(x*.52f,z*.6f,3);
 return val+4.4f*bell(x*.18f+.1f*sinf(z*.6f));
}
static float islet(float x,float z) {
 float X0=x-5,Z0=z-91;
 float rad=sqrtf(sq((X0+Z0*.46f)/29)+sq(Z0/10.5f));
 float grit=fb(x*.167f,z*.193f,5);
 float m=step(1.2f,.1f,rad);
 float hill=(1.2f+6.2f*bell((x+5)/12)+1.65f*bell((x-19)/6));
 return -3.15f+3.8f*step(1.64f,.92f,rad)+hill*m+.98f*grit+.3f*fb(x*.82f,z,4)-.5f*abs(grit);
}
static float topSurface(float t,float x,float z){
 return .020f*sinf(x*1.9f+z*1.16f+t*1.48f)+.037f*sinf(x*.71f-z*1.5f+t*1.31f-.42f*sinf(x))+
 .0125f*sinf(x*3.4f+z*3.98f+t*2.45f+sin(.36f*z))+.006f*sinf(x*6.29f-z*6.41f-t*3.22f)
 +.034f*sn(x*.64f+t*.5f,z*.76f-t*.31f);
}
static v choppiness(float t,float x,float z,float lod){
 float r=x*1.9f+z*1.16f+t*1.48f,s=x*.71f-z*1.5f+t*1.31f-.42f*sinf(x),u=x*3.4f+z*3.98f+t*2.45f+sinf(.36f*z);
 float a=.02f*cosf(r),b=.037f*cosf(s),c=.0125f*cosf(u)*step(1.8f,.25f,lod);
 float d=.006f*cosf(x*6.29f-z*6.41f-t*3.22f)*step(.96f,.08f,lod);
 float f=sn(x*.67f+.55f*t,z*.73f-.29f*t);
 float gx=1.9f*a+b*(.71f-.42f*cosf(x))+c*3.4f+d*6.29f+.022f*f,gz=1.16f*a-1.5f*b+c*3.98f-d*6.41f+.03f*sn(z*.9f,x*.84f+.35f*t);
 if(lod<.54f){
  float amp=step(.54f,.03f,lod),q=x*2.8f+z*.73f+.57f*t,w=z*4.57f-.3f*t+f;
  float m=sn(q,w),n=sn(69.f-q,w+7);gx+=amp*(.03f*m+.014f*n);gz+=amp*(.065f*n+.026f*m);
  if(lod<.21f){
   float p=step(.144f,.019f,lod);
   gx+=p*(.037f*sn(x*7.f+f+.61f*t,z*8.1f-t*1.06f)+.02f*sn(x*13-t*.79f,z*27+t*1.2f));
   gz+=p*(.048f*sn(x*6.1f+t,z*14.3f-t*1.28f)+.042f*sn(x*21.f+f,z*33.f+t*2.17f));
  }
 }
 return unit(v(-gx,1,-gz));
}
static Camera lensAt(int id,float t) {
 Camera a;v o,q;float bank,fov,focus,iris;
 if(id==0){
  float b=step(-.5f,2.12f,t);
  o=v(-.9f+1.33f*b,-.74f-2.55f*b+.08f*sinf(t*5),-4.f+t*1.43f);
  q=o+v(-.53f+1.04f*b,.23f-1.05f*step(.19f,1.47f,t)+.071f*cosf(4.35f*t),.91f+.24f*b);
  bank=64-112*b-2.13f*sinf(6*t);fov=88+6*b;focus=.57f+.76f*b;iris=.002f;
 }else if(id==1){
  float b=step(-.55f,5.55f,t),m=step(.1f,3.7f,t),e=step(1.92f,5.45f,t);
  o=v(-2.61f+1.47f*b-.11f*t,-2.68f-.42f*sin(pi*b)+.97f*b,-2.82f+1.19f*t-.051f*t*t);
  q=o+v(.54f-.41f*b,-.32f+.35f*m+.675f*e,1);
  bank=-13+16*step(-.5f,3.85f,t)-4*e;fov=74+6*e;focus=4.f+3.8f*b;iris=.006f;
 }else if(id==2){
  float b=step(-.4f,4.45f,t),m=step(1.11f,2.56f,t);
  o=v(-1.02f+.26f*t+.2f*b,-2.08f+2.92f*step(-.46f,4.32f,t)+.045f*cosf(5.7f*t),4.19f+1.165f*t);
  q=o+v(.315f-.103f*b,1.07f-.21f*b-.781f*m,1.14f);
  bank=5.1f-10.f*b+2.2f*sinf(3*t+.57f);fov=84-12*m;focus=4;iris=.004f;
 }else{
  float m=step(-.3f,5.05f,t),a0=step(-1,9,t);
  o=v(.02f+2.19f*m+.221f*t,.66f+.635f*a0+.022f*sinf(t*1.9f)+.018f*sinf(3.3f*t),9.32f+1.68f*t-.075f*t*t);
  q=o+v(.134f-.096f*m,.011f+.228f*step(-.33f,7.36f,t)+.0018f*cosf(t*3.4f),1);
  bank=-1.71f+1.83f*m-.42f*sinf(t*1.66f);fov=58+24.7f*m+6.6f*a0;focus=8+80*m;iris=.008f;
 }
 a.setup(o,q,fov,bank,w,h,focus,iris);return a;
}
inline void cabling(Scene &s,v a,v b,float sag,float amp,float radius,Mat mat,int segments=22){
 v last=a;
 for(int i=1;i<=segments;i++){
  float f=i/float(segments),bend=4*f*(1-f);
  v p=ler(a,b,f)+v(amp,-sag,0)*bend;
  s.rod(last,p,radius,radius,mat,6);last=p;
 }
}
inline void utility(Scene&s){
 Rng r(100313);v heads[3]{};v base{};
 for(int j=-2;j<10;j++){
  float z=-.4f+9.82f*j,x=2.56f+.085f*z+1.7f*sinf(.11f*z+.025f);
  if(j==1)x=1.67f;if(j==2) x=-2.03f;
  if(j>=3) x=-3.53f+(j-3)*1.12f+.41f*cosf(1.2f*j);
  float lift=j<0?-2.f:j==0?-.53f:j==1?2.3f:j==2?2.12f:j==3?1.7f:j<=7?3.35f:5.6f;
  v b=v(x,-9.4f,z),top=v(x+r(-.67f,.41f),lift,z+r.s()*.31f);
  if(j==0)top.x=2.1f;
  if(j==1){top=v(-1.75f,2.31f,12.74f);b={-1.54f,-9.4f,12.39f};}
  if(j==2){top.x=-5.49f;b.x=-5.86f;}
  v n=unit(top-b),u=unit(cross(n,Z+X*(.19f*r.s()))),w=unit(cross(u,n));
  Mat timber={STUMP,r(1,30),v(.114f,.085f,.064f)*r(.5f,1.2f)},steel={IRON,r(0,7),v(.12f,.11f,.09f)},ins={ICE,2,v(.31f,.39f,.365f)};
  s.rod(b,top,.164f,.095f,timber,15,true);
  v level=top-n*.29f;
  s.box(level+w*.11f,u*1.24f,n*.054f,w*.052f,timber);
  for(int side:{-1,1}){
   v t1=level+u*(.75f*side)+w*.061f,t2=level-n*.47f+w*.061f;
   s.rod(t1,t2,.014f,.014f,steel,5);
   v t=t1+w*.06f;
   s.rod(t,t+w*.07f,.023f,.023f,steel,8,true);
  }
  for(int k=0;k<3;k++){
   v peg=level+u*((k==0?-1.03f:k==1?-.33f:1.02f))+w*.11f,pp=peg+n*.2f;
   s.rod(peg,pp,.017f,.019f,steel,6);
   s.rod(pp-n*.07f,pp+n*.021f,.044f,.029f,ins,9,true);
   for(int a=0;a<3;a++)s.rod(pp-n*(.082f-.026f*a),pp-n*(.066f-.026f*a),.051f,.029f,ins,9,true);
   if(j>-2)cabling(s,heads[k],pp,.475f+.089f*k,.055f*(k+1),j<3?.0095f:.019f,{LINE,1,v(.026f,.029f,.026f)},j<3?34:17);
   heads[k]=pp;
  }
  for(int k=0;k<3;k++){
   float sh=.68f+k*.058f;s.rod(top-n*sh,top-n*(sh+.023f),.109f,.109f,steel,14);
  }
  if(j==1||j==2||j==3){
   v q=level-n*1.02f-w*.112f;
   s.box(q,u*.083f,n*.118f,w*.008f,{APRON,float(j),v(.44f,.385f,.257f)});
   for(int k=0;k<3;k++)s.box(q+w*(-.012f)+n*(.053f-.033f*k),u*(.05f-.005f*k),n*.0042f,w*.002f,steel);
   for(int k=0;k<5;k++)s.rod(top-n*(k*.42f+1.66f),top-n*(k*.42f+1.66f)+u*((k&1)?.222f:-.222f),.015f,.014f,steel,6,true);
  }
  base=top;
 }
}
void rock(Scene&,v,v,int,Mat,int,int);
void brokenwalk(Scene&s){
 Rng rng(735);
 for(int i=-9;i<=32;i++){
  float z=i*1.57f,xc=.6f*sinf(z*.21f)-.42f,height=-4.19f+.39f*cosf(z*.39f)+.02f*z;
  Mat d{PLANK,i+.21f,v(.12f,.098f,.064f)*rng(.46f,1.1f)};
  for(int k:{-1,1}){
   v b=v(xc+.72f*k,-10,z);
   float elev=rng(.1f,.78f);
   if(rng()>.9f)elev+=1.3f;
   v t=b+v(rng.s()*.17f,10+height+elev,rng.s()*.12f);
   s.rod(b,t,.159f,.082f,d,12,true);
   s.box(v(xc+k*.541f,height-.12f,z+.753f),v(.062f,.114f,.867f),d);
   for(int j=0;j<13;j++){
    float k=tau*(j/13.f);v q=t+cyl(k)*.067f;
    float br=rand01(cell(i,493,int(t.x*100))); v b1=q+Y*rng(.01f,.122f)*(.11f+1.26f*br)+cyl(k)*rng(-.024f,.016f);
    s.rod(q-Y*.04f,b1,rng(.012f,.023f),.0021f,d,4);
   }
   v d0=unit(t-b);for(int j=0;j<18;j++){
    float angle=rng()*tau;v org=t-d0*rng(.06f,elev+.33f)+cyl(angle)*.08f;
    float length=rng(.018f,.054f);
    rock(s,org,v(length,length*1.35f,.7f*length),i*13+j,{STONE,4,v(.24f,.25f,.177f)},5,3);
   }
  }
  for(int j=0;j<8;j++){
   if(rng()>.82f)continue;
   float f=j/8.f,zz=z+f*1.57f;
   v c=v(xc+rng.s()*.02f,height+rng.s()*.023f,zz);
   v u=unit(v(1,rng.s()*.093f,rng.s()*.078f)),a=unit(cross(Z,u));float tilt=rng()>.925f?rng.s():0;
   a=rotate(a,u,tilt);
   s.box(c,u*rng(.63f,.706f),a*.028f,cross(u,a)*.087f,{PLANK,rng()*42,v(.108f,.087f,.059f)*rng(.48f,.99f)});
   for(int k:{-1,1})s.rod(c+u*(.542f*k),c+u*(.542f*k)+a*.035f,.009f,.008f,{NAIL,1,v(.136f,.117f,.064f)},6,true);
  }
 }
}
void rock(Scene&s,v center,v size,int k,Mat m,int slices=9,int rings=5){
 Rng r(k);v ofs=r.rnd()*90;float a=r()*tau;
 s.grid(slices,rings,m,[&](int i,int j){
  float p=tau*i/slices+a,b=(float(j)/rings-.5f)*pi;
  v radial=cyl(p)*cosf(b)+Y*sinf(b);
  float factor=1+.31f*sn(radial*1.23f+ofs)+.17f*sn(radial*3.12f+ofs);
  radial.x+=.138f*radial.y;
  v n=unit((radial+.093f*v(sn(radial*2.5f+ofs),sn(radial*3.1f-ofs),sn(radial*2.f-ofs)))/size);
  s.vertex(center+size*radial*factor,n,.81f+.27f*sn(radial*3.65f+ofs)+.18f*radial.y);
 },false);
}
void oldtree(Scene&s,v root,float size,u32 seed,int limit=5){
 Rng r(seed);
 function<void(v,v,float,float,int)> limb=[&](v start,v n,float L,float thick,int depth){
  int pieces=depth<2?7:4;
  Mat d{BARK,r()*16,v(.072f,.056f,.031f)*r(.6f,1.f)};
  for(int i=1;i<=pieces;i++){
   float f=float(i)/pieces,rb=thick*(1-.63f*f),ra=rb+thick*.63f/pieces;
   n=unit(n+r.rnd()*(depth?.26f:.12f)+Y*.086f);
   v q=start+n*(L/pieces);s.rod(start-n*(rb*.12f),q+n*(rb*.19f),ra,rb,d,depth<2?9:5);
   if(depth<limit&&i>=pieces-2){
    float a=r(0,tau);
    v b=unit(n*.49f+cyl(a)*r(.57f,1.21f)+Y*r(-.23f,.78f));
    limb(q,b,L*r(.41f,.79f),rb*r(.59f,.94f),depth+1);
   }
   start=q;
  }
 };
 limb(root,unit(Y+v(r.s(),0,r.s())*.24f),size*.44f,size*.037f,0);
}
void siltyBed(Scene&s){
 Rng r(3471);int n=230;
 s.grid(n,n,{SILT,0,v(.189f,.188f,.131f)},[&](int i,int j){float x=(i-n*.5f)*.17f,z=-17+j*.215f;float a=heightAt(x,z);
 s.vertex(v(x,a,z),v(),1.f+.44f*fb(x,z));});
 for(int i=0;i<1800;i++){
  float x=r(-15,15),z=r(-8,29),l=r(.04f,.5f),g=heightAt(x,z);
  rock(s,v(x,g,z),v(l,l*r(.46f,1.f),l*.76f),i*311,{STONE,r()*6,v(.177f,.157f,.139f)}, l>.28f?13:8,l>.28f?8:5);
 }
 // Pebbles, mussel beds and waterlogged offcuts around the old landing.
 Rng b(1395);
 for(int i=0;i<13600;i++){
  float x=b(-6.f,5.4f),z=b(-6.5f,13.7f);
  float bank=sn(x*.46f,z*.51f)+.45f*sn(x*1.9f,z*2.7f);
  if(bank<-.14f&&i%6)continue;
  float k=.008f+.089f*sq(b()),y=heightAt(x,z)-k*.24f;
  v tint=ler(v(.115f,.114f,.097f),v(.413f,.387f,.246f),sq(b()));
  rock(s,v(x,y,z),v(k,k*b(.51f,.91f),k*.71f),i+1319,{SILT,b(),tint},5,3);
 }
 for(int i=0;i<436;i++){
  float x=b(-5.6f,6.2f),z=b(-3.7f,18.4f);float level=heightAt(x,z);
  if(abs(x)<1.f&&i%7)continue;
  float l=b(.082f,.613f);
  for(int j=0;j<9;j++){
   v root=v(x,level-.047f,z)+v(b.s(),0,b.s())*.107f;
   float a=b()*tau,height=l*b(.38f,1.31f);
   v bend=cyl(a)*height*.61f;
   v along=unit(cross(Y,bend));
   Mat m{MOSS,1,v(.112f,.229f,.104f)*b(.21f,1.f)};
   v prev=root;
   for(int k=1;k<=3;k++){
    float t=k/3.f;
    v curr=root+t*Y*height+sq(t)*(bend+.17f*Z*height)+X*(sq(t)*.16f);
    v line=along*(.018f*step(1.29f,.34f,t));
    s.rect(prev-line,prev+line,curr+line*.63f,curr-line*.63f,m);prev=curr;
   }
  }
 }
 brokenwalk(s);
 for(int i=0;i<18;i++){
  float x=r(4.1f,21)*(i%2?1:-1),z=r(-6,42);
  if(i==0){x=-4.4f;z=4.f;} if(i==1){x=5.3f;z=9;}
  float g=heightAt(x,z);
  oldtree(s,v(x,g-.55f,z),-g+r(-.77f,3.3f),i*31117+19,4);
 }
}


// A low line of trees and a lived-in, single-storey house. Dimensions in metres.
void cypress(Scene&s,v foot,float h,float w,int seed,bool small=false){
 Rng r(seed);v n=unit(Y+X*r(-.073f,.038f)+Z*(r.s()*.087f));
 Mat bark{BARK,r(),v(.038f,.026f,.022f)};
 s.rod(foot,foot+n*h,.023f*h,.0016f*h,bark,7);
 int tiers=small?14:42;
 float sweep=r(-.27f,.91f);
 float gap=r(-.28f,.69f),g2=r(.42f,.85f);
 float vary=r(.213f,.434f);
 float xo=r(-.83f,1.21f);
 v crown=foot+n*h;
 for(int e=0;e<tiers;e++){
  float f=(e+r(.12f,.95f))/tiers;
  float p=.13f+.87f*f;
  v b=foot+n*h*p+X*(.127f*w*sinf(f*6.43f+xo)-sweep*w*p*p);
  float size=w*(.27f*step(.94f,.37f,f)+.79f*powf(sat(sinf((f+.012f)*3.12f)),.52f))*(.77f+.44f*r());
  size*=1.0f-.246f*bell((gap-f)*10.f)-.131f*bell((g2-f)*18.f)+.109f*sn(xo*19.61f,f*7.f);
  v base=v(.073f,.093f,.052f)*r(.47f,1.15f);
  int count=small?4:9;
  for(int k=0;k<count;k++){
   float phi=(e*.32f+k*.94f+r.s()*.32f)*2.39996f;
   v dir=cyl(phi),side=cyl(phi+1.571f);
   v pos=b+dir*(size*r(.53f,1.038f))+n*(size*r(.32f,.91f));
   if(k%3==2)pos+=dir*size*(vary*.53f*r());
   float mod=.65f+.31f*dir.x+.36f*r();
   Mat m{NEEDLES,xo,base*mod};
   s.rod(b,pos,size*.029f,.012f,m,3);
   for(int a=0;a<(small?2:9);a++){
    float span=r(.069f,.295f);
    v tip=pos+size*(side*r.s()*.23f+dir*r(-.1f,.19f)+n*r(.21f,.61f));
    v l=ler(b,pos,.54f)+v(r.s(),r.s(),r.s())*(.19f*size);
    int f1=s.vertex(l,-dir,.49f),f2=s.vertex(pos+side*span*size,dir,.93f),f3=s.vertex(tip,unit(dir+n),1.3f);
    int f4=s.vertex(pos-side*span*size,dir,.71f);
    s.quad(f1,f2,f3,f4,m);
    if(!small && a%2==1){
     v strand=ler(pos,tip,r(.18f,.7f));
     v needle=strand+dir*size*(r(.04f,.45f))+n*(r(.063f,.383f)*size)+side*(r(-.16f,.16f)*size);
     s.face(s.vertex(strand,dir),s.vertex(strand+n*size*.049f,dir),s.vertex(needle,n),m);
    }
   }
  }
 }
}
#include "house.hpp"
static float arcProfile(float angle,float z) {
 float q=fb(angle*3.96f+17.45f,z*.016f,5);
 float band=sn(angle*27.35f+z*.019f,4)+.42f*sn(angle*96.14f,z*.034f);
 float a=sin(angle);
 float m=.75f+.23f*sn(angle*6.17f,z*.005f);
 float f=step(178,138,z);
 return 1.07f+.125f*q+.032f*band+.08f*m+f*(.038f+q*.165f)+.14f*step(-.9f,-.24f,a)*f;
}
static v shellPoint(float a,float z,float inset=0){
 float scale=arcProfile(a,z);
 float hz=1.28f-step(72.f,181.f,z)*.61f+step(181.f,255.f,z)*.15f;
 float rx=hz*104*scale,ry=hz*109*scale;
 float edge=8.8f*step(.6f,0.f,abs((z-179.f)/29));
 return v(10.4f+.072f*z+(rx-inset-edge)*cosf(a),-13.5f+(ry-inset-edge)*sinf(a),z);
}
static void grotto(Scene&s) {
 // Irregular karst overhang carved into a great flooded amphitheatre.
 Rng r(45);
 int nx=672,nz=286;
 s.grid(nx,nz,{STONE,1,v(.091f,.089f,.093f)},[&](int i,int j){
  float a=pi*(i/float(nx)*1.18f-.09f),z=-23+269.f*j/nz;
  v p=shellPoint(a,z);
  float k=fb(p*.037f,6),q=sn(p*.74f);
  p-=v(cosf(a),sinf(a),0)*(max(0.f,k)*8.15f+2.48f*q+.79f*sn(p*.29f));
  s.vertex(p,v(),.68f+.72f*k+.13f*q);
 });
 // Broken, almost regular ribs are submerged in geology at either end.
 for(int j=0;j<9;j++){
  int nx=225;float z=j<4?16+31*j:153+(j-4)*6.3f;
  float dep=j>=4?1.3f:3.26f;
  float shift=r(-.15f,.1f);
  v prior1,prior2,prior3,prior4;
  for(int i=0;i<=nx;i++){
   float a=pi*(i/float(nx)*1.2f-.1f);
   float sc=(1.28f-step(72.f,181.f,z)*.61f+step(181.f,255.f,z)*.15f)*1.085f;
   v c=v(10.4f+.072f*z,-13.5f,z);
   v outward(cosf(a),sinf(a)*1.02f,0);
   float span=102.57f*sc-7.07f*step(135,175,z)+.81f*sn(a*34.8f,j*.77f);
   v inner=c+outward*span+Z*(shift*94*cosf(a)),outer=inner+outward*(j<4?17:12);
   v a1=inner+Z*dep,b1=inner-Z*dep,c1=outer-Z*dep,d1=outer+Z*dep;
   Mat m{APRON,float(j),v(.132f,.153f,.15f)*r(.89f,1.03f)};
   if(i&&sn(a*4.3f,j*3.16f)>-.38f){
    s.rect(prior1,prior2,b1,a1,m);s.rect(prior2,prior3,c1,b1,m);s.rect(prior4,prior1,a1,d1,m);
   } prior1=a1;prior2=b1;prior3=c1;prior4=d1;
  }
 }
 // Broad vertical fracture planes, huge old basalt prisms.
 for(int i=0;i<149;i++){
  int side=i%2?1:-1;
  float z=r(30,225),x=side*(40+.23f*z+r(-5.03f,31.f))+12.f;
  if(z>145)x=side*r(51,80)+14.f;
  float elev=r(14.f,97.f)*(.66f+.74f*step(56,146,abs(x)));
  v root=v(x,-7,z),up=unit(Y+v(-side*r(-.04f,.22f),0,r(-.05f,.105f)));
  float rad=r(2,7);
  v sideX=unit(cross(up,v(.08f*r.s(),0,1))),sideZ=cross(sideX,up);
  float yaw=r.s()*.49f;sideX=rotate(sideX,up,yaw);sideZ=rotate(sideZ,up,yaw);
  float scale=r(.13f,.41f);
  Mat d{STONE,r(),v(.217f,.216f,.199f)*scale};
  for(int j=0;j<5;j++){
   float ll=r(.16f,.33f)*elev;
   v next=root+up*ll;
   s.box((root+next)*.5f,sideX*rad*r(.72f,1.f),up*(.51f*ll),sideZ*r(.5f,.98f)*rad,d);
   root=next;
   if(!j&&i%3==0)rock(s,root-up*ll,v(rad*1.65f,rad*1.6f,rad*2),i,d,17,9);
  }
 }
 // Limestone curtains close the fractures beside the gate.
 for(int side : {-1,1}){
  s.grid(93,53,{STONE,3,v(.057f,.071f,.062f)},[&](int i,int j){
   float x=side*(63.f+i*2.8f)+14.f;
   float h=-12.f+j*2.4f;
   float z=218.f+7.f*fb(x*.019f,h*.011f,6)+3.5f*sn(x*.08f,h*.021f);
   s.vertex(v(x+.67f*sn(h*.15f,x),h,z),v(),.76f+.28f*sn(x*.014f,h*.018f));
  });
 }
 // Occluded knuckles along the outer rock wall.
 for(int j=0;j<18;j++){
  v base=v(-77.4f+r(-7.f,15.f),j*5.f-8,131.f+r(-2.f,8.f));
  rock(s,base,v(9.89f,12.4f,7.18f),j*7+22,{STONE,11,v(.089f,.098f,.111f)},35,27);
 }
 // Distant eroded mountains seen through the opening. No painted backdrop.
 for(int k=0;k<4;k++){
  int m=350,n=45;float depth=301.f+95.f*k;
  s.grid(m,n,{STONE,4.f+k,v(.109f,.147f,.148f)},[&](int i,int j){
   float x=(i*1.f/m-.5f)*depth*1.8f,d=float(j)/n;
   float height=(13+7*k+37*fb(x*.0065f,7.39f*k+.1f,7)+12*fb(x*.028f,21*k,4));
   height+=56*abs(x/depth-.22f);
   float z=depth+.24f*x+34*d;
   float e=-8+abs(height)*d+3.4f*fb(x*.067f,z*.144f,5);
   s.vertex(v(x,e,z),v(),.8f+.18f*sn(x*.09f,z*.07f));
  });
 }
}
void island(Scene&s){
 Rng r(3245);
 int nx=289,nz=122;
 s.grid(nx,nz,{MOSS,0,v(.106f,.132f,.056f)},[&](int i,int j){
  float z=73+.29f*j,x=5.f+(i-.5f*nx)*.32f;
  s.vertex(v(x,islet(x,z),z),v(),.95f+.26f*sn(x*1.57f,z*2.04f));
 });
 cabin(s);
 for(int i=0;i<29;i++){
  float x=r(-20,3.8f),z=r(85.64f,95.71f),sl=islet(x,z);
  if(sl<.92f)continue;
  float scale=.6f+.22f*cosf((x+6.36f)*.50f)+r(-.16f,.21f);if(i%5==3)scale*=1.35f;
  cypress(s,v(x,sl-.46f,z),r(9.5f,18.6f)*scale,r(.75f,1.54f)*scale,8482*i+132);
 }
 for(int i=0;i<680;i++){
  float x=r(-38.f,42.f),z=r(75,105),g=islet(x,z);if(g<-.91f||g>1.95f)continue;
  float k=r(.114f,1.19f)*r(.61f,1.8f);
  rock(s,v(x,g-.23f,z),v(k*1.2f,k*.78f,k),i*3213,{STONE,r()*3,v(.103f,.109f,.106f)},7,4);
 }
 for(int i=0;i<451;i++){
  float x=r(-30.f,36.f),z=r(76.f,97.f),g=islet(x,z);
  if(g<.08f||(g>1.03f&&abs(x-10.f)<6.f))continue;
  v c=v(x,g,z);
  for(int j=0;j<16;j++){
   v p=c+v(r.s(),-.16f,r.s())*.62f;
   v top=p+v(-.29f,r(.33f,.95f),.12f*r.s());
   s.rod(p,top,.041f,.002f,{MOSS,1,v(.128f,.16f,.065f)*r(.52f,1.26f)},3);
  }
 }
 // A half-sunk mooring that casts the window's light out across the lake.
 for(int j=0;j<11;j++){
  float t=j*1.21f;v c=v(5.84f+.16f*t,.38f+.054f*t,69.f+t);
  for(int k=0;k<6;k++)s.box(c+Z*(.2f*k),v(.93f,.053f,.091f),{PLANK,0,v(.091f,.069f,.054f)});
  for(int side:{-1,1})s.rod(c+X*(.871f*side)-Y*4,c+X*(.874f*side)+Y*r(.22f,1.f),.113f,.096f,{STUMP,r(),v(.092f,.078f,.065f)},7);
 }
 for(int i=0;i<19;i++){
  float x=r(-21,18),z=r(97,106);
  cypress(s,v(x,-1,z),r(3.f,8.f),r(.58f,.89f),i*114u,true);
 }
}
void populate(Scene &s){
 utility(s);
 if(shot<=2)siltyBed(s);
 if(shot>=2){island(s);grotto(s);}
 s.finish();fprintf(stderr,"geo vertices=%zu tris=%zu\n",s.p.size(),s.tri.size());
}
