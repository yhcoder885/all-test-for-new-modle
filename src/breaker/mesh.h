#pragma once
#include "common.h"
#include <embree4/rtcore.h>

enum Mat:uint {
 OPEN=0, WATER, FOAM, BASALT, STAIR, ROCK, WALL, ROUGH, METAL, RED, BLACK, COPPER, ROPE, WOOD, GLASS, FLAME, SILL, PIER
};
struct Tri {uint a,b,c;};
struct Face {Mat mat; float shade;};
struct Vertex {V p,n,k;};
struct Hit {
 Mat mat=OPEN;
 float dist=1.e9f,shade=1;
 V n,k;
};
struct Mesh{
 vector<Vertex> v;
 vector<Tri> f;
 vector<Face> fa;
 uint pt(V p,V n=V(0),V k=V(0)){v.push_back({p,n,k});return v.size()-1;}
 void face(uint a,uint b,uint c,Mat m,float shade=1){f.push_back({a,b,c});fa.push_back({m,shade});}
 void quad(uint a,uint b,uint c,uint d,Mat m,float sh=1){face(a,b,c,m,sh);face(c,d,a,m,sh);}
 void wall(V a,V b,V c,V d,Mat m,float sh=1){uint id=v.size();pt(a);pt(b);pt(c);pt(d);quad(id,id+1,id+2,id+3,m,sh);}
 void block(V p,V r,V u,V z,Mat m,float sh=1){
  uint id=v.size();for(int i=0;i<8;i++)pt(p+(i&1?r:-r)+(i&2?u:-u)+(i&4?z:-z));
  for(int i:{1,2,4}){
   int j=i==4?1:2*i,k=j==4?1:2*j;
   quad(id,id+j,id+j+k,id+k,m,sh);
   quad(id+i,id+i+k,id+i+j+k,id+i+j,m,sh);
  }
 }
 void box(V p,V r,Mat m,float sh=1){block(p,X*r.x,U*r.y,Z*r.z,m,sh);}
 void rod(V a,V b,float ra,float rb,Mat m,int sub=10,float sh=1,bool cap=true,float ang=0){
  V dir=unit(b-a),right=unit(cross(dir,fabsf(dir.y)>.9f?Z:U)),deep=cross(dir,right);
  V slope=dir*((ra-rb)/(len(b-a)+1e-7f));uint id=v.size();
  for(int i=0;i<sub;i++){
   float t=ang+tau*i/sub;V r=right*sinf(t)+deep*cosf(t);
   V n=(m==WALL||m==ROUGH||m==PIER)?V(0):unit(r+slope);
   pt(a+r*ra,n);pt(b+r*rb,n);
  }
  for(int i=0;i<sub;i++){
   uint k=id+2*i,j=id+2*((i+1)%sub);quad(k,k+1,j+1,j,m,sh);
   if(cap&&i>0&&i<sub-1){face(id,k,j,m,sh);face(id+1,j+1,k+1,m,sh);}
  }
 }
 void seam(V a,V b,float r,Mat m=METAL,int sub=7,float sh=1){rod(a,b,r,r,m,sub,sh,false);}
 template <typename F> void grid(int nx,int ny,F fun,Mat mat,float sh=1){
  uint i=v.size();
  v.resize(i+(nx+1)*(ny+1));uint fid=f.size();
  f.resize(fid+nx*ny*2);fa.resize(fid+nx*ny*2,{mat,sh});
  #pragma omp parallel for if(nx*ny>25000) schedule(static)
  for(int y=0;y<=ny;y++){
   for(int x=0;x<=nx;x++){
    int j=i+(nx+1)*y+x;v[j]=fun(x,y);
    if(x<nx&&y<ny){
     int k=fid+2*(y*nx+x);uint a=j,b=j+1,c=j+nx+2,d=j+nx+1;
     f[k]={a,b,c};f[k+1]={c,d,a};
    }
   }
  }
 }
 void normals(int start,int nx,int ny,float strength=1){
  int r=nx+1;
  #pragma omp parallel for if(nx*ny>25000) schedule(static)
  for(int y=0;y<=ny;y++)for(int x=0;x<=nx;x++){
   int i=start+y*r+x;
   V a=v[i+int(x<nx)].p-v[i-int(x>0)].p,b=v[i+r*int(y<ny)].p-v[i-r*int(y>0)].p;
   V n=unit(cross(b,a));
   v[i].n=unit(mix(v[i].n,n,strength));
  }
 }
};
struct Scene{
 RTCDevice dev{};
 RTCScene scene{};
 Mesh* meshes[16]{};
 Scene(RTCDevice d):dev(d){scene=rtcNewScene(d);rtcSetSceneBuildQuality(scene,RTC_BUILD_QUALITY_LOW);rtcSetSceneFlags(scene,RTC_SCENE_FLAG_DYNAMIC);}
 void add(Mesh& mesh,uint mask){
  if(mesh.f.empty())return;
  RTCGeometry geom=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);
  rtcSetGeometryBuildQuality(geom,RTC_BUILD_QUALITY_LOW);
  rtcSetGeometryMask(geom,mask);
  rtcSetSharedGeometryBuffer(geom,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,mesh.v.data(),0,sizeof(Vertex),mesh.v.size());
  rtcSetSharedGeometryBuffer(geom,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,mesh.f.data(),0,sizeof(Tri),mesh.f.size());
  rtcCommitGeometry(geom);uint i=rtcAttachGeometry(scene,geom);meshes[i]=&mesh;rtcReleaseGeometry(geom);
 }
 void build(){rtcCommitScene(scene);}
 ~Scene(){rtcReleaseScene(scene);}
 static RTCRay ray(V p,V d,float t,uint mask){
  return RTCRay{p.x,p.y,p.z,.015f,d.x,d.y,d.z,0,t,mask,0,0};
 }
 inline bool blocked(V p,V d,float t,uint mask=~0u)const{
  RTCRay r=ray(p,d,t,mask);rtcOccluded1(scene,&r);return r.tfar<0;
 }
 inline bool hit(V p,V d,Hit& h,uint mask=~0u)const{
  RTCRayHit r;r.ray=ray(p,d,h.dist,mask);r.hit.geomID=RTC_INVALID_GEOMETRY_ID;
  rtcIntersect1(scene,&r);
  if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;
  Mesh& m=*meshes[r.hit.geomID];Tri f=m.f[r.hit.primID];Face fa=m.fa[r.hit.primID];
  auto &a=m.v[f.a],&b=m.v[f.b],&c=m.v[f.c];float u=r.hit.u,v=r.hit.v,w=1-u-v;
  V n=a.n*w+b.n*u+c.n*v;
  if(len2(n)<.01f)n=V(r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z);
  h.n=unit(n);h.k=a.k*w+b.k*u+c.k*v;h.shade=fa.shade;h.mat=fa.mat;h.dist=r.ray.tfar;return true;
 }
};
