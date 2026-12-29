#pragma once
#include <bits/stdc++.h>
using namespace std;
using F=float;
using U=uint32_t;
constexpr F pi=3.14159265359f, tau=2*pi, rad=pi/180;
constexpr int W=1920,H=804,N=W*H;
inline F sq(F a){return a*a;}
inline F sat(F a){return min(1.f,max(a,0.f));}
inline F herm(F v){return v*v*(3-2*v);}
inline F ss(F l,F r,F v){return herm(sat((v-l)/(r-l)));}
inline F bell(F v){return expf(-v*v);}
template<class A> inline A mix(A a,A b,F v){return a+(b-a)*v;}
inline F frac(F a){return a-floorf(a);}
inline F wrap(F a,F d){return d*frac(a/d);}
inline U hash32(U a){a^=a>>16;a*=0x7feb352d;a^=a>>15;a*=0x846ca68b;a^=a>>16;return a;}
inline F unit(U a){return (a>>8)*(1.f/16777216.f);}
inline U key(int x,int y){return hash32(U(x)*1597334677u+U(y)*3812015801u+452779);}
struct Rng{
 U seed;
 F operator()(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return unit(seed);}
 F s(){return (*this)()*2-1;}
};
struct V{
 F x=0,y=0,z=0;
 constexpr V()=default;
 constexpr V(F a,F b,F c):x(a),y(b),z(c){}
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
 V operator*(F f)const{return {x*f,y*f,z*f};}
 V operator/(F f)const{return *this*(1/f);}
 V operator-()const{return {-x,-y,-z};}
 void operator+=(V b){*this=*this+b;}
 F dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 F len()const{return sqrtf(dot(*this));}
 V norm()const{return *this/(.00000001f+len());}
};
using C=V;
constexpr V up={0,1,0},X={1,0,0},Z={0,0,1},one={1,1,1};
constexpr C white={255,255,255};
inline F lum(C a){return a.dot({.261f,.652f,.087f});}
struct Table{
 F f[256][256];
 Table(){Rng r{0x54ace};for(auto &row:f)for(F &x:row)x=r();}
 F operator()(F x,F y)const{
  F fx=floorf(x),fy=floorf(y),a=herm(x-fx),b=herm(y-fy);
  int i=int(fx)&255,j=int(fy)&255,k=(i+1)&255,l=(j+1)&255;
  return mix(mix(f[j][i],f[j][k],a),mix(f[l][i],f[l][k],a),b);
 }
} noise;
inline F detail(F x,F z,int count=4){
 F a=.536f,s=0;for(int i=0;i<count;++i){
 s+=a*noise(x,z);F t=x*1.728f+z*1.137f;z=z*1.728f-x*1.137f;x=t;a*=.51f;}return s;
}
inline F plume(V p){
 F z=floorf(p.z),k=z*37;
 return mix(noise(p.x+k,p.y-k),noise(p.x+k+37,p.y-k-37),herm(p.z-z));
}
struct Camera{
 V pos,fw,rt,top;F focal;
 Camera()=default;
 Camera(V p,V a,F lens):pos(p),focal(lens){
 F yaw=a.x*rad,pitch=-a.y*rad,roll=a.z*rad;
 V r{cosf(yaw),0,-sinf(yaw)};
 fw=V{sinf(yaw)*cosf(pitch),sinf(pitch),cosf(yaw)*cosf(pitch)};
 rt=r*cosf(roll)+fw.cross(r)*sinf(roll);
 top=fw.cross(rt);
 }
 V local(V p)const{p=p-pos;return {p.dot(rt),p.dot(top),p.dot(fw)};}
 V project(V v)const{F f=focal/max(v.z,.023f);return {W*.5f+v.x*f,H*.5f-v.y*f,v.z};}
 V screen(V p)const{return project(local(p));}
 V ray(F x,F y)const{return fw+rt*((x-W*.5f)/focal)+top*((H*.5f-y)/focal);}
} cam,nextCam;
F T;
struct Pixel{C col;F z;};
Pixel field[N];
C result[N],tmp[N],temp2[N];
unsigned char bytes[N*3];
inline bool inside(V a,F margin=0){return a.x>=-margin&&a.x<W+margin&&a.y>=-margin&&a.y<H+margin&&a.z>.025f;}
inline C sample(const C *buf,F x,F y){
 x=clamp(x,0.f,W-1.01f);y=clamp(y,0.f,H-1.01f);int i=x,j=y;const C *a=buf+j*W+i;
 return mix(mix(a[0],a[1],x-i),mix(a[W],a[W+1],x-i),y-j);
}
inline void clear(C c){fill_n(field,N,Pixel{c,500.f});}
inline void over(C &base,C light,F w){base=mix(base,light,w);}
inline void put(int n,F z,C c,F a){
 Pixel& p=field[n]; if(p.z<z||a<=0)return;
 if(a>.995f)p={c,z};else {p.col=mix(p.col,c,a);if(a>.38f)p.z=z;}
}
inline void dot(V v,F r,C c,F alpha=1,int mode=0){
 if(!inside(v,r+1)||r<.001f)return;
 int lo=max(0,int(v.x-r-1)),hi=min(W-1,int(v.x+r+1));
 F inv=1.f/(r+.5f);
 for(int y=max(0,int(v.y-r-1));y<=min(H-1,int(v.y+r+1));y++)for(int x=lo;x<=hi;x++){
 F d=sq(x-v.x)+sq(y-v.y);if(d>sq(r+.5f))continue;
 int n=y*W+x;
 F a=alpha*(mode?sq(1-d*inv*inv):min(1.f,min(2*r,r+.5f-sqrtf(d))));
 if(mode==2){if(v.z<field[n].z)over(result[n],c,a);}
 else put(n,v.z,c,a);
 }}
// Tapered, subpixel-filtered ribbons. Cross-blade falloff and edge reflections stay attached to the plant.
template<bool post=false,bool vein=false>
inline void stroke(V a,V b,F ra,F rb,C ca,C cb,F opacity=1){
 if(min(a.z,b.z)<.018f||max(a.x,b.x)<-max(ra,rb)-2||max(a.y,b.y)<-max(ra,rb)-2||min(a.x,b.x)>W+max(ra,rb)+2||min(a.y,b.y)>H+max(ra,rb)+2)return;
 bool sw=abs(a.y-b.y)>abs(a.x-b.x);if(sw){swap(a.x,a.y);swap(b.x,b.y);}
 if(a.x>b.x){swap(a,b);swap(ra,rb);swap(ca,cb);}
 int w=sw?H:W,h=sw?W:H;F dx=b.x-a.x;
 F inv=1.f/max(.001f,dx),s=(b.y-a.y)*inv,m=sqrtf(1+s*s);
 int i0=max(0,int(ceilf(a.x-.5f))),i1=min(w-1,int(b.x+.5f));
 for(int i=i0;i<=i1;i++){
 F t=sat((i-a.x)*inv),y=mix(a.y,b.y,t),z=mix(a.z,b.z,t),r=mix(ra,rb,t)*m;
 F op=opacity*sat(min(i-a.x+.5f,b.x-i+.5f));if(op<=.002f)continue;
 C c=mix(ca,cb,t);
 int j0=max(0,int(y-r-.5f)),j1=min(h-1,int(y+r+.5f));F ri=1.f/(r+.05f);
 for(int j=j0;j<=j1;j++){
 int n=sw?i*W+j:j*W+i;if(z>field[n].z)continue;
 F dist=j-y,d=abs(dist);F cov=op*min(min(1.f,r*2),r+.5f-d);if(cov<=0)continue;
 if constexpr(post)over(result[n],c,cov);
 else if constexpr(vein){
 F u=dist*ri,v=abs(u);
 F fac=.94f+.23f*u+.19f*sat(1-8*v)+.1f*sat(1-abs(v-.56f)*9)+.24f*ss(.79f,.96f,v);
 put(n,z,c*fac,cov);
 }else put(n,z,c,cov);
 }}}
inline void line(V a,V b,F r,F s,C x,C y,F op=1){
 constexpr F plane=.034f;
 if(max(a.z,b.z)<=plane)return;
 if(a.z<plane){F f=(plane-a.z)/(b.z-a.z);a=mix(a,b,f);x=mix(x,y,f);r=mix(r,s,f);}
 if(b.z<plane){F f=(plane-b.z)/(a.z-b.z);b=mix(b,a,f);y=mix(y,x,f);s=mix(s,r,f);}
 stroke(cam.project(a),cam.project(b),cam.focal*r/a.z,cam.focal*s/b.z,x,y,op);
}
inline void twig(V a,V b,F r,F s,C x,C y,F op=1){line(cam.local(a),cam.local(b),r,s,x,y,op);}
struct Node{V p; C c;};
inline void tri(Node a,Node b,Node c){
 if(min({a.p.z,b.p.z,c.p.z})<.016f)return;
 if(a.p.y>b.p.y)swap(a,b);if(b.p.y>c.p.y)swap(b,c);if(a.p.y>b.p.y)swap(a,b);
 int i0=max(0,int(ceilf(a.p.y))),i1=min(H,int(ceilf(c.p.y)));
 if(i0>=i1)return;
 F u=1/max(1e-6f,c.p.y-a.p.y),v=1/max(1e-6f,b.p.y-a.p.y),w=1/max(1e-6f,c.p.y-b.p.y);
 for(int i=i0;i<i1;i++){
 F t=(i-a.p.y)*u;V l=mix(a.p,c.p,t);C x=mix(a.c,c.c,t);
 F k=i<b.p.y?(i-a.p.y)*v:(i-b.p.y)*w;
 V r=i<b.p.y?mix(a.p,b.p,k):mix(b.p,c.p,k);
 C y=i<b.p.y?mix(a.c,b.c,k):mix(b.c,c.c,k);
 if(l.x>r.x){swap(l,r);swap(x,y);}
 int start=max(0,int(ceilf(l.x))),end=min(W,int(ceilf(r.x)));if(end<=start)continue;
 F inv=1/max(1e-6f,r.x-l.x);
 for(int j=start;j<end;j++){
 F b=(j-l.x)*inv,z=mix(l.z,r.z,b);
 auto &p=field[i*W+j];if(z<p.z)p={mix(x,y,b),z};
 }}}
inline void quad(Node a,Node b,Node c,Node d){tri(a,b,c);tri(c,d,a);}
inline Node nd(V p,C c){return {cam.screen(p),c};}
inline void face(V a,V b,V c,V d,C ca,C cb,C cc,C cd){quad(nd(a,ca),nd(b,cb),nd(c,cc),nd(d,cd));}
inline void blur(C *src,C *dst,int r){
 F inv=1.f/(2*r+1);
 for(int i=0;i<H;i++){
 C* a=src+i*W;C s=a[0]*(r+1);for(int j=1;j<=r;j++)s+=a[j];
 for(int j=0;j<W;j++){temp2[i*W+j]=s*inv;s+=a[min(W-1,j+r+1)]-a[max(0,j-r)];}}
 for(int j=0;j<W;j++){
 C* a=temp2+j;C s=a[0]*(r+1);for(int i=1;i<=r;i++)s+=a[i*W];
 for(int i=0;i<H;i++){dst[i*W+j]=s*inv;s+=a[min(H-1,i+r+1)*W]-a[max(0,i-r)*W];}}
}
void optics(F focus,F aperture,F shutter,F soften=.47f){
 // Thin lens circle of confusion, short shutter integration along camera velocity.
 for(int i=0;i<H;i++)for(int j=0;j<W;j++){
 int n=i*W+j;auto &px=field[n];F z=max(px.z,.14f);
 F r=min(17.f,aperture*abs(1/z-1/focus)+soften);
 V b=nextCam.screen(cam.pos+cam.ray(j,i)*z);
 F vx=clamp((b.x-j)*shutter,-18.f,18.f),vy=clamp((b.y-i)*shutter,-18.f,18.f);
 C q=px.col*2;F w=2;
 int count=r<1.55f?4:(r<4.f?9:18);
 constexpr F sx[]={-.245f,.167f,.386f,-.483f,.725f,-.33f,-.17f,.026f,.37f,-.677f,-.72f,.92f,-.17f,.61f,.57f,-.82f,.165f,.047f};
 constexpr F sy[]={.231f,-.52f,.398f,-.244f,-.08f,.745f,-.86f,.643f,-.24f,.263f,-.597f,.311f,-.254f,-.70f,.78f,.51f,.143f,-.945f};
 for(int k=0;k<count;k++){
 F t=(k+.5f)/count-.5f;
 F x=clamp(j+r*sx[k]+t*vx,0.f,W-1.01f),y=clamp(i+r*sy[k]+t*vy,0.f,H-1.01f);
 int ix=x,iy=y;Pixel *p=field+iy*W+ix;
 F a=(p->z<z*.6f&&r>1.8f)?.21f:1.f;
 q+=mix(mix(p[0].col,p[1].col,x-ix),mix(p[W].col,p[W+1].col,x-ix),y-iy)*a;
 w+=a;
 }
 result[n]=q/w;
 }
}
void bloom(F power,int r=14,F threshold=170){
 for(int k=0;k<N;k++){C c=result[k];tmp[k]=c*ss(threshold,threshold+122,lum(c));}
 blur(tmp,tmp,r);blur(tmp,tmp,r+7);
 for(int k=0;k<N;k++)result[k]+=tmp[k]*power;
}
inline unsigned char filmcurve(F a){if(a>221)a=221.f+34.f*(a-221)/(a-187);return (unsigned char)max(a+.5f,0.f);}
void finish(int frame,F grain,F vignette,F fade=0,F gain=1){
 Rng r{hash32(frame+7100)};
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
 int i=y*W+x;
 F radius=sq((x-W*.5f)/(W*.5f))+.48f*sq((y-H*.5f)/(H*.5f));
 C c=result[i]*((1-vignette*radius)*gain);
 F n=(r()+r()+r()-1.5f)*grain;
 c=mix(c,C{264,266,268},fade)+one*n;
 bytes[3*i]=filmcurve(c.x);bytes[3*i+1]=filmcurve(c.y);bytes[3*i+2]=filmcurve(c.z);
 }}
void render(int f);
#ifndef NO_MAIN
int main(int argc,char **argv){
 if(argc<2)return 1;
 int first=atoi(argv[1]),last=argc>=3?atoi(argv[2]):first+1,step=argc>=4?atoi(argv[3]):1;
 for(int f=first;f<last;f+=step){
 T=f/60.f;auto a=clock();render(f);
 if(argc==2)printf("P6\n%d %d\n255\n",W,H);
 if(fwrite(bytes,1,sizeof bytes,stdout)!=sizeof bytes)return 1;
 if(argc==2||f%60==0||f==first)fprintf(stderr,"frame %d %.3fs CPU\n",f,(clock()-a)/double(CLOCKS_PER_SEC));
 }
}
#endif
