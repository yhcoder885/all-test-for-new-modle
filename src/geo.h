#pragma once
#include "base.h"
namespace film {
enum class Kind : uint8_t{
 plain,terracotta,ceramic,concrete,enamel,plaster,chrome,iron,grip,glass,light,rubber,wood,
 paper,drop,whale,fin,fish,plastic,bronze,brass,foam
};
struct Mat{
 Kind type; C base; F rough;
 Mat(Kind m=Kind::plain,C a=C(.5f),F r=.72f):type(m),base(a),rough(r){}
 Mat tint(F s)const{return {type,base*s,rough};}
};
struct Patch{
 V p,u,v,n;int w,h,index;V warp;
};
struct I3{U a,b,c;};
struct Tri {
 V n1,n2,n3; Mat mat;int patch;bool second;
};
struct Mesh{
 vector<V> p;vector<I3> index;vector<Tri> data;
 void clear(){p.clear();index.clear();data.clear();}
 void tri(V a,V b,V c,V p1,V p2,V p3,Mat m,int patch=-1,bool second=false){
  U i=p.size();
  p.emplace_back(a);p.emplace_back(b);p.emplace_back(c);
  index.push_back({i,i+1,i+2});data.push_back({p1,p2,p3,m,patch,second});
 }
};
Mesh building,moving;
Mesh* mesh=&building;
vector<Patch> patches;
int countSamples=0;
F texel=.16f;
bool doubleFaces=false;
void triangle(V a,V b,V c,Mat m){
 V n=norm(cross(b-a,c-a));
 mesh->tri(a,b,c,n,n,n,m);
}
void surface(V a,V b,V c,V d,Mat m){
 triangle(a,b,c,m);triangle(c,d,a,m);
}
// Parallelogram, front side given by U x V. Also used to generate per-quad radiosity charts.
void plane(V a,V u,V v,Mat m,bool bake=true){
 V n=norm(cross(u,v));int id=-1;
 if(mesh==&building && bake && texel>0 && m.type!=Kind::light){
  F sx=length(u),sy=length(v);
  if(sx*sy>.16f&&min(sx,sy)>.055f){
   int w=min(600,int(ceilf(sx/texel))+1),h=min(700,int(ceilf(sy/texel))+1);
   id=patches.size();
   patches.push_back({a,u,v,n,w,h,countSamples});
   countSamples+=w*h;
  }
 }
 mesh->tri(a,a+u,a+u+v,n,n,n,m,id,false);
 mesh->tri(a,a+u+v,a+v,n,n,n,m,id,true);
}
// Quads on the extrados are planar trapezoids. Include their bilinear
// position correction when evaluating the bounce probes at the haunches.
void panel(V a,V b,V c,V d,Mat m){
 V u=b-a,v=d-a,warp=c-b-v;
 V n=norm(cross(u,v));int id=-1;
 if(texel>0&&mesh==&building){
  F sx=.5f*(length(u)+length(c-d)),sy=.5f*(length(v)+length(c-b));
  if(sx*sy>.024f){
   int w=int(ceilf(sx/texel))+1,h=int(ceilf(sy/texel))+1;
   id=patches.size();patches.push_back({a,u,v,n,w,h,countSamples,warp});countSamples+=w*h;
  }
 }
 mesh->tri(a,b,c,n,n,n,m,id,false);
 mesh->tri(a,c,d,n,n,n,m,id,true);
}
// Basis vectors describe half dimensions.
void obox(V p,V u,V v,V w,Mat m,bool bake=true){
 V a=p-u-v-w,b=p+u+v+w;
 if(dot(cross(u,v),w)<0){swap(v,w);}
 plane(a,2*v,2*u,m,bake);plane(a,2*u,2*w,m,bake);plane(a,2*w,2*v,m,bake);
 plane(b,-2*u,-2*v,m,bake);plane(b,-2*w,-2*u,m,bake);plane(b,-2*v,-2*w,m,bake);
}
void box(V p,V dim,Mat m,bool bake=true){obox(p,X*(.5f*dim.x),Y*(.5f*dim.y),Z*(.5f*dim.z),m,bake);}
void beam(V a,V b,F w,F h,Mat m,V along=Y){
 V q=norm(b-a);V u=abs(dot(q,along))>.999f?perp(q):norm(cross(q,along));
 obox((a+b)*.5f,u*(.5f*w),cross(q,u)*(.5f*h),(b-a)*.5f,m,false);
}
void pipe2(V a,V b,F ra,F rb,Mat mat,int sides=12,bool caps=true){
 V axis=norm(b-a),u=perp(axis),v=cross(axis,u);
 V l=u;
 for(int i=0;i<sides;i++){
  F angle=(i+1)*tau/sides;
  V n=u*cosf(angle)+v*sinf(angle);
  V p=a+l*ra,q=a+n*ra,r=b+n*rb,s=b+l*rb;
  mesh->tri(p,q,r,l,n,n,mat);mesh->tri(r,s,p,n,l,l,mat);
  if(caps){triangle(a,q,p,mat);triangle(b,s,r,mat);}
  l=n;
 }
}
void pipe(V a,V b,F r,Mat mat,int sides=12){pipe2(a,b,r,r,mat,sides);}
template<class Func> void tube(Func fn,F radius,Mat m,int steps=24,int sides=12){
 vector<V> prev(sides),pn(sides);
 V up=Y;
 for(int i=0;i<=steps;i++){
  F f=i/F(steps);V a=fn(f);
  V d=norm(fn(min(1.f,f+.0002f))-fn(max(0.f,f-.0002f)));
  if(i==0)up=perp(d);
  V v=norm(cross(d,up));up=cross(v,d);
  vector<V> next(sides),nn(sides);
  for(int j=0;j<sides;j++){
   F theta=j*tau/sides;V n=up*cosf(theta)+v*sinf(theta);
   nn[j]=n;next[j]=a+n*radius;
  }
  if(i)for(int j=0;j<sides;j++){
   int k=(j+1)%sides;
   mesh->tri(prev[j],prev[k],next[k],pn[j],pn[k],nn[k],m);
   mesh->tri(next[k],next[j],prev[j],nn[k],nn[j],pn[j],m);
  }
  prev.swap(next);pn.swap(nn);
 }
}
void ring(V p,V u,V v,F r,Mat m,int steps=40,int sides=8){
 tube([&](F t){return p+u*cosf(t*tau)+v*sinf(t*tau);},r,m,steps,sides);
}
void oval(V p,V u,V v,V w,Mat m,int seg=16,int rows=10){
 auto vertex=[&](int i,int j){
  F a=i*tau/seg,b=(j/F(rows)-.5f)*pi;
  V n={cosf(a)*cosf(b),sinf(b),sinf(a)*cosf(b)};
  V d=u*n.x+v*n.y+w*n.z;
  V s=norm(u*(n.x/length2(u))+v*(n.y/length2(v))+w*(n.z/length2(w)));
  return pair<V,V>{p+d,s};
 };
 for(int i=0;i<seg;i++)for(int j=0;j<rows;j++){
  auto [a,l]=vertex(i,j);auto [b,r]=vertex(i+1,j);
  auto [c,x]=vertex(i+1,j+1);auto [d,y]=vertex(i,j+1);
  mesh->tri(a,b,c,l,r,x,m);mesh->tri(c,d,a,x,y,l,m);
 }
}
struct Hit {
 V p,n,gn;
 F dist,u,v;
 const Tri* tri;
 bool dyn;
};
namespace rt {
RTCDevice device=nullptr;
RTCScene world=nullptr;
unsigned dynamicId=RTC_INVALID_GEOMETRY_ID;
void init(){
 device=rtcNewDevice("threads=1");
 if(!device){fprintf(stderr,"Embree device unavailable\n");exit(2);}
}
void attach(Mesh& m,U id){
 if(m.data.empty())return;
 auto geo=rtcNewGeometry(device,RTC_GEOMETRY_TYPE_TRIANGLE);
 // Embree's shared vertex buffers require padding after the last element.
 if(m.p.size()==m.p.capacity())m.p.reserve(m.p.size()+1);
 rtcSetSharedGeometryBuffer(geo,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,m.p.data(),0,sizeof(V),m.p.size());
 rtcSetSharedGeometryBuffer(geo,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,m.index.data(),0,sizeof(I3),m.index.size());
 rtcSetGeometryBuildQuality(geo,id==0?RTC_BUILD_QUALITY_HIGH:RTC_BUILD_QUALITY_LOW);
 rtcCommitGeometry(geo);
 rtcAttachGeometryByID(world,geo,id);
 rtcReleaseGeometry(geo);
}
void setup(){
 if(world)rtcReleaseScene(world);
 world=rtcNewScene(device);
 rtcSetSceneFlags(world,RTC_SCENE_FLAG_DYNAMIC);
 rtcSetSceneBuildQuality(world,RTC_BUILD_QUALITY_LOW);
 attach(building,0);rtcCommitScene(world);dynamicId=RTC_INVALID_GEOMETRY_ID;
}
void detach(){
 if(dynamicId!=RTC_INVALID_GEOMETRY_ID){rtcDetachGeometry(world,dynamicId);dynamicId=RTC_INVALID_GEOMETRY_ID;}
 moving.clear();mesh=&moving;
}
void update(){
 if(!moving.data.empty()){attach(moving,1);dynamicId=1;}
 rtcCommitScene(world);
}
inline bool trace(V o,V d,Hit &h,F maxLen=far,F near=eps){
 RTCRayHit hit;
 hit.ray={o.x,o.y,o.z,near,d.x,d.y,d.z,0,maxLen,0xffffffffu,0,0};
 hit.hit.geomID=RTC_INVALID_GEOMETRY_ID;
 rtcIntersect1(world,&hit);
 if(hit.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;
 bool dyn=hit.hit.geomID==1;
 const Tri& tr=(dyn?moving:building).data[hit.hit.primID];
 const F u=hit.hit.u,v=hit.hit.v;
 V n=tr.n1+(tr.n2-tr.n1)*u+(tr.n3-tr.n1)*v;
 V g=norm({hit.hit.Ng_x,hit.hit.Ng_y,hit.hit.Ng_z});
 F dist=hit.ray.tfar;
 h={o+d*dist,flip(norm(n),d),flip(g,d),dist,u,v,&tr,dyn};
 return true;
}
inline bool blocked(V o,V d,F maxLen=far){
 RTCRay a={o.x,o.y,o.z,.0015f,d.x,d.y,d.z,0,maxLen,0xffffffffu,0,0};
 rtcOccluded1(world,&a);
 return a.tfar<0;
}
}
}
