// Software inspection renderer. All inputs are evaluated Blender geometry, in linear RGB.
#include <vector>
#include <algorithm>
#include <cstdint>
#include <cmath>
using namespace std;
struct V{
 float x,y,z;
 V operator+(V q)const{return {x+q.x,y+q.y,z+q.z};}
 V operator-(V q)const{return {x-q.x,y-q.y,z-q.z};}
 V operator*(float t)const{return {x*t,y*t,z*t};}
};
static V lerp(V a,V b,float t){return a+(b-a)*clamp(t,0.f,1.f);}
struct Attr{V color;V uv;float w,warm;V gaze;};
struct Tri{int a,b,c;};
static vector<V> img;
static vector<float> depths;
static vector<int> ids;
static int size_;static V* sheet;static float s,c,sp,cp,z0,m,x0,blush,look;
static V proj(V p){
 float a=p.x*s-p.y*c;
 return V{size_*.5f+m*(p.x*c+p.y*s-x0),size_*.5f+m*(a*sp-(p.z-z0)*cp),a*cp+p.z*sp};
}
static V texture(float u,float v){
 float x=clamp(u*1774-.5f,0.f,1772.99f),y=clamp(v*887-.5f,0.f,885.99f);
 int i=int(x),j=int(y),a=j*1774+i;
 V l=lerp(sheet[a],sheet[a+1],x-i),r=lerp(sheet[a+1774],sheet[a+1775],x-i);
 return lerp(l,r,y-j);
}
extern "C" void start(int n,float* cfg,V* art){
 size_=n;sheet=art;
 m=n/cfg[0];z0=cfg[1];x0=cfg[2];s=sin(cfg[3]);c=cos(cfg[3]);sp=sin(cfg[4]);cp=cos(cfg[4]);blush=cfg[5];look=cfg[6];
 img.assign(n*n,V{1,1,1});depths.assign(n*n,-1e8f);ids.assign(n*n,-1);
 if(cfg[7]>0)for(int y=n*.70f;y<n;y++)for(int x=0;x<n;x++){
  float a=((x-n*.5f)/m+x0)/185,b=(z0-(y-n*.5f)/m)/12;
  img[y*n+x]=lerp(V{1,1,1},V{.62f,.56f,.75f},expf(-2.3f*(a*a+b*b)));
 }
}
extern "C" void paint(int nv,int nt,V* pos,V* norms,Tri* tris,Attr* att,float width,V* ink,int id){
 static vector<V> p;p.resize(nv);
 for(int pass=0;pass<1+(width>0);pass++){
  for(int i=0;i<nv;i++)p[i]=proj(pass?pos[i]+norms[i]*width:pos[i]);
  for(int f=0;f<nt;f++){
   Tri t=tris[f];V A=p[t.a],B=p[t.b],C=p[t.c];
   float u=B.x-A.x,v=B.y-A.y,g=C.x-A.x,h=C.y-A.y;
   float det=u*h-v*g;
   if(fabsf(det)<.000001f||(pass&&det<0))continue;
   int x0=max(0,int(ceilf(min({A.x,B.x,C.x})-.5f))),x1=min(size_-1,int(floorf(max({A.x,B.x,C.x})-.5f)));
   int y0=max(0,int(ceilf(min({A.y,B.y,C.y})-.5f))),y1=min(size_-1,int(floorf(max({A.y,B.y,C.y})-.5f)));
   if(x0>x1||y0>y1)continue;
   float iv=1/det;
   for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
    float X=x+.5f-A.x,Y=y+.5f-A.y;
    float b=(X*h-Y*g)*iv,d=(Y*u-X*v)*iv,a=1-b-d;
    if(min(a,min(b,d))<-.00003f)continue;
    int q=y*size_+x;float z=a*A.z+b*B.z+d*C.z;
    if(z<=depths[q])continue;depths[q]=z;ids[q]=id;
    if(pass){img[q]=*ink;continue;}
    const Attr &l=att[t.a],&r=att[t.b],&k=att[t.c];
    #define VAL(n) (l.n*a+r.n*b+k.n*d)
    V col=VAL(color);float w=VAL(w);
    if(w>0){V uv=VAL(uv)+VAL(gaze)*look;col=lerp(col,texture(uv.x,uv.y),w);}
    if(blush>0&&VAL(warm)>0)col=lerp(col,{1.f,.31855f,.26225f},blush*VAL(warm));
    img[q]=col;
   }
  }
 }
}
static int output(float x){return max(0,min(255,int(.5f+255*(x<.0031308?12.92f*x:1.055f*powf(x,1/2.4f)-.055f))));}
extern "C" void finish(uint8_t* out,int ss,int* mask){
 int r=size_/ss;float w=1.f/(ss*ss);
 for(int y=0;y<r;y++)for(int x=0;x<r;x++){
  V val{0,0,0};int a=(y*size_+x)*ss;
  for(int i=0;i<ss;i++)for(int j=0;j<ss;j++)val=val+img[a+i*size_+j];
  val=val*w;int k=y*r+x;
  out[3*k]=output(val.x);out[3*k+1]=output(val.y);out[3*k+2]=output(val.z);if(mask)mask[k]=ids[a];
 }
}
