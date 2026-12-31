// Hollow, a procedural chapter for 天低处. Geometry is in metres, +Y up.
#pragma once
#include <embree4/rtcore.h>
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <utility>
#include <vector>
#include <omp.h>
using std::max;
using std::min;
using std::vector;
using std::array;
using std::swap;
constexpr float pi=3.14159265f, tau=pi*2, rad=pi/180;
inline float sat(float a){return max(0.f,min(1.f,a));}
inline float sq(float a){return a*a;}
inline float cube(float a){return a*a*a;}
inline float mix(float a,float b,float t){return a+t*(b-a);}
inline float smooth(float a,float b,float t){ t=sat((t-a)/(b-a));return sq(t)*(3-2*t);}
inline float gauss(float x){return expf(-x*x);}
inline float fract(float t){return t-floorf(t);}
inline float hfall(float x){return sq(sq(1-sat(x)));}
inline float spow(float x,float a){return powf(max(0.f,x),a);}
inline unsigned hash32(unsigned x){
    x^=x>>16; x*=0x7feb352d; x^=x>>15; x*=0x846ca68b; x^=x>>16;return x;
}
inline float randf(unsigned seed){return float(hash32(seed)>>8)*(1.f/16777216.f);}
struct Rng{
    unsigned state; Rng(unsigned seed):state(seed){}
    float operator()(){return randf(state+=0x3b26ac59);}
    float operator()(float a,float b){return mix(a,b,(*this)());}
    float pm(){return (*this)()*2-1;}
};
struct V{
    float x=0,y=0,z=0;
    V()=default;
    constexpr V(float s):x(s),y(s),z(s){}
    constexpr V(float x,float y,float z):x(x),y(y),z(z){}
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator-()const{return {-x,-y,-z};}
    V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
    V operator*(float b)const{return {x*b,y*b,z*b};}
    V operator/(float b)const{return *this*(1/b);}
    V& operator+=(V b){return *this=*this+b;}
    V& operator-=(V b){return *this=*this-b;}
    V& operator*=(float b){return *this=*this*b;}
    V& operator*=(V b){return *this=*this*b;}
};
constexpr V X{1,0,0},Y{0,1,0},Z{0,0,1};
inline V operator*(float a,V b){return b*a;}
inline V mix(V a,V b,float t){return a+(b-a)*t;}
inline V clamp(V a,float lo,float hi){return {std::clamp(a.x,lo,hi),std::clamp(a.y,lo,hi),std::clamp(a.z,lo,hi)};}
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float length2(V a){return dot(a,a);}
inline float length(V a){return sqrtf(length2(a));}
inline V unit(V a){return a*(1.f/sqrtf(max(1e-25f,length2(a))));}
inline V onPlane(V n){return unit(cross((fabsf(n.y)>.94f?X:Y),n));}
inline V rotate(V v,V axis,float radians){
    float c=cosf(radians),s=sinf(radians);
    return v*c+cross(axis,v)*s+axis*(dot(axis,v)*(1-c));
}
inline float luma(V c){return .25f*c.x+.65f*c.y+.10f*c.z;}
struct Field{
    static constexpr unsigned M=1023;
    float a[1024*1024+2048];
    Field(){for(unsigned i=0;i<1024*1024+2048;i++)a[i]=randf(i&1048575u)-.5f;}
    inline float at(float x,float z)const{
        int i=int(floorf(x)),j=int(floorf(z));
        x-=i;z-=j; x=x*x*(3-2*x);z=z*z*(3-2*z);
        const float* row=a+((unsigned(j)*1024+unsigned(i))&1048575);
        return mix(mix(row[0],row[1],x),mix(row[1024],row[1025],x),z);
    }
    inline float at(V p)const{
        int k=int(floorf(p.y));float t=p.y-k;t=t*t*(3-2*t);
        float x=p.x+k*43,z=p.z+k*87;
        return mix(at(x,z),at(x+43,z+87),t);
    }
} noiseField;
inline float n2(float x,float z){return noiseField.at(x,z);}
inline float n3(V p){return noiseField.at(p);}
inline float fb(float x,float z,int oct=4){
    float a=1,r=0;
    for(int i=0;i<oct;i++){
        r+=n2(x,z)*a;
        float u=1.74f*x+1.09f*z+21; z=1.74f*z-1.09f*x+13;x=u;a*=.505f;
    }return r;
}
inline float fb3(V p,int oct=3){
    float a=1,r=0;
    for(int i=0;i<oct;i++){
        r+=n3(p)*a;
        p=V(1.9f*p.x+.57f*p.y,1.87f*p.y-.68f*p.z,.68f*p.x+2.01f*p.z)+V(13,16,48);a*=.52f;
    }return r;
}
struct Timer{
    std::chrono::steady_clock::time_point start=std::chrono::steady_clock::now();
    float time(){return std::chrono::duration<float>(std::chrono::steady_clock::now()-start).count();}
};
int shot,W,H,quality;
float fps,timecode,clocktime;
enum Mat {SAND, BASALT, SCORIA, REVEAL, CYPRESS, TWIG, STONE, TIMBER, BRONZE, SEDGE, BIRD, DUST, FISSURE, FEATHER, BEAK, EYE};
struct Vertex{V p,n;float ao, tint;};
struct Tri{int a,b,c,mat;};
struct Hit{float d;V n;float ao,tint;int mat;V indirect;float direct;int tri;float u,v;};
RTCDevice device;
struct Mesh{
    vector<Vertex> verts;
    vector<Tri> tris;
    vector<V> indirect;
    vector<float> direct;
    RTCScene scene=nullptr;
    int v(V p,V n=V{},float ao=1,float tint=1){int i=(int)verts.size();verts.push_back({p,n,ao,tint});return i;}
    void tri(int a,int b,int c,int mat){tris.push_back({a,b,c,mat});}
    void quad(int a,int b,int c,int d,int mat){tri(a,b,c,mat);tri(a,c,d,mat);}
    void joinGrid(int start,int nx,int nz,int mat,bool smoothN=true){
        int stride=nx+1;
        for(int j=0;j<nz;j++)for(int i=0;i<nx;i++){
            int k=start+i+j*stride;
            if((i+j)&1)quad(k+stride,k+stride+1,k+1,k,mat);
            else quad(k,k+stride,k+stride+1,k+1,mat);
        }
        if(smoothN)for(int j=0;j<=nz;j++)for(int i=0;i<=nx;i++){
            int k=start+i+j*stride;
            V u=verts[k+(i<nx)].p-verts[k-(i>0)].p,w=verts[k+stride*(j<nz)].p-verts[k-stride*(j>0)].p;
            verts[k].n=unit(cross(w,u));
        }
    }
    void stick(V a,V b,float r,float s,int sides,int mat,float tint=1){
        V dir=unit(b-a),u=onPlane(dir),w=cross(u,dir);
        int k=verts.size();
        for(int i=0;i<sides;i++){
            V n=u*cosf(i*tau/sides)+w*sinf(i*tau/sides);
            v(a+n*r,n,.92f,tint);v(b+n*s,n,1.f,tint);
        }
        for(int i=0;i<sides;i++){
            int j=(i+1)%sides;
            quad(k+i*2,k+j*2,k+j*2+1,k+i*2+1,mat);
        }
        for(int i=1;i<sides-1;i++){tri(k,k+2*i,k+2*i+2,mat);tri(k+1,k+2*i+3,k+2*i+1,mat);}
    }
    void reset(){
        if(scene){rtcReleaseScene(scene);scene=nullptr;}
        verts.clear();tris.clear();indirect.clear();direct.clear();
    }
    void commit(bool quick=false, const Mesh* end=nullptr){
        if(tris.empty())return;
        scene=rtcNewScene(device);
        if(quick)rtcSetSceneBuildQuality(scene,RTC_BUILD_QUALITY_LOW);
        RTCGeometry geom=rtcNewGeometry(device,RTC_GEOMETRY_TYPE_TRIANGLE);
        if(end){
            if(end->verts.size()!=verts.size()||end->tris.size()!=tris.size())std::abort();
            rtcSetGeometryTimeStepCount(geom,2);
            rtcSetSharedGeometryBuffer(geom,RTC_BUFFER_TYPE_VERTEX,1,RTC_FORMAT_FLOAT3,end->verts.data(),0,sizeof(Vertex),verts.size());
        }
        rtcSetSharedGeometryBuffer(geom,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,verts.data(),0,sizeof(Vertex),verts.size());
        rtcSetSharedGeometryBuffer(geom,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,tris.data(),0,sizeof(Tri),tris.size());
        rtcCommitGeometry(geom);rtcAttachGeometry(scene,geom);rtcReleaseGeometry(geom);rtcCommitScene(scene);
    }
    inline bool cast(V o,V d,Hit& hit,float t0=.001f,float time=0)const{
        RTCRayHit h;h.ray={o.x,o.y,o.z,t0,d.x,d.y,d.z,time,hit.d,~0u,0,0};
        h.hit.geomID=RTC_INVALID_GEOMETRY_ID;
        rtcIntersect1(scene,&h);
        if(h.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;
        hit.d=h.ray.tfar;
        const auto& tri=tris[h.hit.primID]; const auto &a=verts[tri.a],&b=verts[tri.b],&c=verts[tri.c];
        float y=h.hit.u,z=h.hit.v,x=1-y-z;
        hit.n=a.n*x+b.n*y+c.n*z;
        if(length2(hit.n)<.00001f)hit.n=V(h.hit.Ng_x,h.hit.Ng_y,h.hit.Ng_z);
        hit.n=unit(hit.n);if(dot(hit.n,d)>0)hit.n=-hit.n;
        hit.ao=a.ao*x+b.ao*y+c.ao*z;hit.tint=a.tint*x+b.tint*y+c.tint*z;hit.mat=tri.mat;
        hit.tri=h.hit.primID;hit.u=y;hit.v=z;
        if(!indirect.empty()){
            hit.indirect=indirect[tri.a]*x+indirect[tri.b]*y+indirect[tri.c]*z;
            hit.direct=direct[tri.a]*x+direct[tri.b]*y+direct[tri.c]*z;
        }
        return true;
    }
    inline bool blocked(V o,V d,float begin=.0015f,float end=2000.f)const{
        RTCRay ray{o.x,o.y,o.z,begin,d.x,d.y,d.z,0,end,~0u,0,0};
        rtcOccluded1(scene,&ray);
        return ray.tfar<0.f;
    }
} world,wings;
struct Cam{
    V eye,forward,right,up;
    float focal,focus,aperture,exposure;
    void setup(V p,float yawDeg,float pitchDeg,float rollDeg,float fovDegrees,float focusM=15,float radius=0,float ev=1){
        eye=p;
        V f=Z*cosf(yawDeg*rad)+X*sinf(yawDeg*rad);
        forward=unit(f*cosf(pitchDeg*rad)+Y*sinf(pitchDeg*rad));
        right=rotate(unit(cross(Y,forward)),forward,rollDeg*rad);
        up=cross(forward,right);
        focal=.5f*W/tanf(.5f*fovDegrees*rad); focus=focusM;aperture=radius;exposure=ev;
    }
    V ray(float x,float y)const{return unit(forward+right*((x-.5f*W)/focal)+up*((.5f*H-y)/focal));}
    V screen(V p)const{
        V s=p-eye;float z=dot(s,forward);
        return {.5f*W+focal*dot(s,right)/z,.5f*H-focal*dot(s,up)/z,z};
    }
};
V sun,side,top;
inline void setSun(V d){sun=unit(d);side=unit(cross(Y,sun));top=cross(sun,side);}

