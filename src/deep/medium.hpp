#pragma once
#include "world.hpp"

static Scene* coast;
static Camera cam;
static v SEA_SUN=unit(v(-.334f,.755f,.37f));
static v surfaceSun;
inline float henyey(float q,float g){
 float c=1+g*g-2*g*q;return (1-g*g)/(c*sqrtf(c)+1e-7f);
}
static v raySky(v d){
 float a=max(.005f,d.y),c=sat(dot(d,sun)),k=1.f-c;
 float f=.11f/sqrtf(.02f+a);
 float u=(d.x+.059f*T)/(a+.081f),r=(d.z-.0041f*T)/(a+.081f);
 float m=.8f*fb(u*.817f,r*1.71f,6)+.38f*fb(u*2.83f+32,r*5.31f,4);
 float storm=step(-.31f,.39f,m);
 v atmospheric=ler(v(2.24f,1.88f,1.43f),v(.406f,.617f,.766f),step(-.06f,.72f,a));
 v vapour=ler(v(.96f,1.049f,1.05f),v(.42f,.53f,.61f),step(-.64f,.55f,m));
 v answer=ler(atmospheric,vapour,storm*.947f)+v(.36f,.42f,.451f)*f;
 float back=1.32f*expf(-7*k)+1.9f*expf(-74*k)+4.6f*expf(-1352*k)+26.f*expf(-22240*k);
 return answer+v(1,.781f,.587f)*back*(1.f-.64f*storm);
}
inline float waveFocus(float x,float z,float t) {
 // Caustic network advected in 3-space. Inverted slope Jacobian on two
 // wave trains, kept bounded where the traces of the folds meet.
 float ax=.31f*t,az=.48f*t;
 float a=.827f*sn(x*.73f+ax,z*.92f-az)+.174f*sn(x*2.2f-az,z*2.46f+ax);
 float b=.77f*sn(x*1.06f-az,z*.718f+ax)+.28f*sn(x*2.64f+ax,z*2.67f-az);
 float k=sn(x*1.32f+a,b+z*1.78f-.24f*t);
 float j=sn(a+.12f*t-z*2.02f,x*1.68f-.31f*t+.67f*b);
 float ca=1.f/(1.f+64*sq(k)),cb=1.f/(1.f+81*sq(j));
 return .32f+.16f*k+.197f*b+.91f*ca+.75f*cb+.75f*ca*cb;
}
inline float rippleLight(v p,float t){
 float up=-p.y/SEA_SUN.y;
 float x=p.x+up*SEA_SUN.x,z=p.z+up*SEA_SUN.z;
 return waveFocus(x*.81f,z*.81f,t);
}
inline v seaHaze(v d,float depth) {
 float up=step(-.36f,.95f,d.y);
 float grazing=1-sq(min(1.f,abs(d.y)*1.6f));
 float fall=expf(-.11f*depth);
 return v(.023f,.108f,.157f)*(fall*(.27f+.66f*up+.096f*grazing)+.011f);
}
inline v absorbWater(float d) {
 return ex(v(-.453f,-.172f,-.151f)*d);
}
inline v removeHaze(v c,v d,float dist) {
 float tau=expf(-.0044f*dist);
 return c*tau+v(.226f,.317f,.338f)*(1-tau);
}
inline v attenuate(v c,v origin,v d,float dist,bool wet){
 if(wet){
  v tr=absorbWater(dist);
  float sceneDepth=max(0.f,-origin.y-d.y*min(4.f,dist)*.5f);
  return tr*c+seaHaze(d,sceneDepth)*(1.f-tr);
 }
 return removeHaze(c,d,dist);
}
struct VolSample {
 v illum;
 float depth;
 v haze;
};
static vector<VolSample> scat;
static int nx,ny,nz;
inline v ambient(v pos,v dir) {
 float hl=step(-.2f,.64f,dir.y);
 return v(.028f,.079f,.108f)*(.4f+.77f*hl)*expf(min(0.f,pos.y*.138f));
}
inline float waterToSurface(v ori,v d,float l){
 float v0=topSurface(T,ori.x+d.x*l,ori.z+d.z*l);
 float a=(v0-ori.y)/d.y;
 float e=(topSurface(T,ori.x+d.x*a,ori.z+d.z*a)-ori.y)/d.y;
 return max(0.f,ler(.41f*a+.59f*e,l,step(.179f,.03f,abs(d.y))));
}
inline void firstCloud(v p,v d,float stride,float phase,v &thr,v &glow,float& ext){
 float tt=T;
 float depth=-p.y;
 float mid=step(-.65f,1.12f,depth);
 v sunDir=SEA_SUN;
 float x=p.x-depth*.441f,z=p.z+depth*.491f;
 float k=fb(x*.527f-.115f*tt,z*.607f-.072f*tt,3);
 float l=.094f+1.62f*step(.22f,.896f,k+.29f)+.23f*sn(x*2.45f-.25f*tt,z*1.81f+.45f*tt);
 float beam=.18f+1.51f*step(-.57f,.88f,sn(x*.81f-.061f*tt,z*1.26f-.17f*tt)+.337f*sn(x*3.97f,z*4.24f));
 l*=beam;
 float coeff=(shot==0?1.05f:.66f)*step(4.83f,.23f,T)*step(-4.25f,-.78f,p.y);
 float a=sn(p*.8f+v(-.42f,1.03f,.71f)*T),b=sn(p*2.24f+v(.22f,.6f,-.21f)*T);
 float air=.47f*coeff*step(-.41f,.57f,a+.39f*b+.16f*k);
 float den=.074f+.016f*k+.007f*b+.213f*air;
 float upper=1.f+.18f*step(.8f,0.f,depth);
 float lit=(l*(.36f+.29f*rippleLight(p,tt))+.04f)*expf(-.17f*depth)*upper;
 if(lit>.06f&&depth>.2f&&coast->dark(p,sunDir,depth/.755f))lit*=.07f;
 v litColor=ler(v(.104f,.32f,.45f),v(.107f,.326f,.449f),mid);
 v diff=ambient(p,d)*(.23f+.15f*phase)+litColor*(lit*(.6f+.66f*phase));
 diff+=v(.41f,.68f,.76f)*(.68f*air*(.47f+.47f*d.y));
 float tr=expf(-stride*den);
 glow+=thr*diff*(1.f-tr);
 thr*=ex((v(.144f,.032f,.014f)+den)*(-stride));ext+=stride*(den-.072f);
}
inline void aerial(v p,v d,float len0,float phase,v&thr,v&glow,float&ext) {
 float alt=max(0.f,p.y);
 float tt=T;
 float k=sn(.040f*p.x-.031f*tt,.051f*p.z+.071f*alt);
 float n=sn(p*v(.16f,.29f,.061f)-X*(.28f*tt));
 float f=expf(-.47f*max(0.f,alt+.72f*n+.86f*k));
 float mist=.51f+.49f*step(-.56f,.75f,k+.43f*n);
 float lightHeight=step(1,34,alt);
 float d0=(.00354f+.00092f*k+.00057f*n)*(.19f+.81f*step(16,163,p.z))+.0089f*f*mist;
 d0=max(.00023f,d0);
 bool occluded=coast->dark(p,surfaceSun,236.f,.02f);
 float qx=p.x-p.z*surfaceSun.x/surfaceSun.z,qy=p.y-p.z*surfaceSun.y/surfaceSun.z;
 float ph=sn(qx*.058f-.027f*tt,qy*.078f+1.756f)+.54f*sn(qx*.183f-.046f*tt,qy*.11f);
 float shafts=.51f+.98f*step(-.41f,.85f,ph);
 float a=step(-23,174,p.z);
 v hue=ler(v(.069f,.11f,.14f),v(.163f,.24f,.267f),a)*(1+1.37f*f*mist);
 float intensity=(occluded?.01f:step(26.f,143.f,p.z)*.74f)*shafts;
 v hit=ler(v(.994f,.884f,.699f),v(1,.682f,.382f),.48f*a);
 v target=hue*(.36f+.24f*lightHeight)+hit*(intensity*(.334f+phase)*(.97f+.144f*n));
 float tr=expf(-d0*len0);
 glow+=thr*target*(1-tr);thr*=tr;ext+=len0*d0;
}
static bool underwater;
static float upper,sqrtEnd;
static float lensClearance;
struct Fogmap {
 vector<VolSample> vox;
 float maxDepth;
 bool wet;
 int width,height,depth;
 v eye;
};
struct Waterline {
 float line;
 float width;
 float roll;
}; 
static bool crossing;
static Camera sourceLens;
static float centerSurface;
static Fogmap below,above;
static float waterline(float x){
 float f=x/w,t=T-9.5f;
 float p=.059f*sinf(5.01f*f+.739f+4.1f*t)+.016f*sinf(13.6f*f-5.0f*t);
 float r=.026f*sn(6.53f*f,t*2.7f)+.0083f*sn(17*f-.47f*t,7.03f*t);
 float a=.0035f*sn(63.f*f-.39f*t,t*13.76f);
 float y=.56f+3.26f*lensClearance+f*.0f-.135f*(f-.48f)+p+r+a;
 float rill=.0064f*sn(f*23.f-1.3f*t,6.37f*t)+.0042f*sn(43.f*f+2.19f*t,8.f*t);
 return (y+rill)*h;
}
inline void fogPass(bool wet){
 underwater=wet;
 nx=w/(quality?7:8)+2;ny=h/(quality?7:8)+2;nz=quality?43:29;
 upper=underwater?22.f:279.f;sqrtEnd=sqrtf(upper);
 scat.resize(size_t(nx)*ny*nz);
 #pragma omp parallel for schedule(static)
 for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){
  float px=i*w/float(nx-1),py=j*h/float(ny-1);
  v d=cam.dir(px,py),o=cam.eye,thr(1),col(0);
  float extinction=0,phase=underwater?(.126f+.22f*henyey(dot(d,SEA_SUN),.57f)):(.056f+.037f*henyey(dot(d,surfaceSun),.694f));
  float stop=upper;
  float prev=0;
  for(int k=0;k<nz;k++){
   float l=min(stop,upper*sq(float(k)/(nz-1)));
   if(l>prev+.00001f){
    float seed=rand01(cell(i,j,k));float f=ler(.435f,.565f,seed);
    v p=o+d*ler(prev,l,f);
    if(underwater)firstCloud(p,d,l-prev,phase,thr,col,extinction);
    else aerial(p,d,l-prev,phase,thr,col,extinction);
   }
   scat[(j*nx+i)*nz+k]={col,extinction,thr};prev=l;
  }
 }
}
inline VolSample interpM(const VolSample&a,const VolSample&b,float f){
 return {ler(a.illum,b.illum,f),ler(a.depth,b.depth,f),ler(a.haze,b.haze,f)};
}
inline VolSample atFog(float px,float py,float t){
 float x=sat(px/w)*(nx-1),y=sat(py/h)*(ny-1),z=sqrtf(sat(t/upper))*(nz-1);
 int a=min(nx-2,int(x)),b=min(ny-2,int(y)),c=min(nz-2,int(z));
 auto get=[&](int i,int j){auto *d=&scat[(j*nx+i)*nz+c];return interpM(*d,d[1],z-c);};
 return interpM(interpM(get(a,b),get(a+1,b),x-a),interpM(get(a,b+1),get(a+1,b+1),x-a),y-b);
}

