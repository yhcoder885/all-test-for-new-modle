// 每家店在局部空间中追踪入射方向。接触暗化、三盏罩灯的可见率和两个前窗的天光分开保留。
#include <embree4/rtcore.h>
#include "../bake/map.inc"
struct Sample{V pos,norm;};
RTCDevice device;
RTCScene scene;
inline V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float ray(V o,V d,float range){
 RTCRayHit r{};
 r.ray.org_x=o.x;r.ray.org_y=o.y;r.ray.org_z=o.z;
 r.ray.dir_x=d.x;r.ray.dir_y=d.y;r.ray.dir_z=d.z;
 r.ray.tnear=.0006f;r.ray.tfar=range;r.ray.mask=~0;
 r.hit.geomID=RTC_INVALID_GEOMETRY_ID;
 rtcIntersect1(scene,&r);
 return r.ray.tfar;
}
inline float lit(V o,V dst){
 RTCRay r{};V d=dst-o;
 r.org_x=o.x;r.org_y=o.y;r.org_z=o.z;
 r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;
 r.tnear=.00065f;r.tfar=.999f;r.mask=~0;
 rtcOccluded1(scene,&r);
 return r.tfar<0?0.f:1.f;
}
constexpr int N=48,K=11;
V samples[N],globe[K],frame[K];
void offsets(){
 constexpr float phi=2.39996323f;
 for(int j=0;j<N;j++){
  float u=(j+.51f)/N,a=phi*j;
  samples[j]={sqrtf(u)*cosf(a),sqrtf(1-u),sqrtf(u)*sinf(a)};
 }
 for(int j=0;j<K;j++){
  float y=2.f*(j+.5f)/K-1.f,a=j*phi,r=sqrtf(1.f-y*y);
  globe[j]=V{r*cosf(a),y,r*sinf(a)};
  frame[j]=V{.063f*(j-5)*2,y*.67f,0};
  frame[j].x=.125f*((j*7)%K-5);
 }
}
V shade(Sample s,float ax){
 V n=s.norm.norm();
 V u=cross(n,abs(n.y)<.9f?V{0,1,0}:V{1,0,0}).norm(),v=cross(n,u);
 V p=s.pos+n*.0011f;
 const unsigned key=mix32(int(floor(701*p.x))*1619u+int(floor(759*p.y))*31281u+int(floor(989*p.z))*11939u);
 float phase=2*PI*random01(key),sa=sinf(phase),ca=cosf(phase);
 V x=u*ca+v*sa,z=v*ca-u*sa;
 float ao=0;
 for(auto a:samples){
  V d=x*a.x+n*a.y+z*a.z;
  float t=ray(p,d,.585f);
  ao+=.432f*unit(t*13.333f)+.568f*sqrtf(t/.585f);
 }
 float vis=.025f,weights=.025f,cool=0;
 auto lamp=[&](V L,float power,float spread){
  V d=L-p;
  float w=power*(.105f+.895f*max(0.f,n.dot(d.norm())))/(.36f+d.dot(d));
  if(w<.013f)return;
  int hits=0;
  for(auto q:globe)hits+=lit(p,L+q*spread);
  vis+=w*(float(hits)/K);weights+=w;
 };
 lamp({0,2.145f,.016f},2.96f,.106f);
 for(float side:{-1.f,1.f}){
  lamp({side*ax,2.084f,1.62f},1.75f,.073f);
  if(p.z<-1.75f)lamp({side*(ax-.315f),1.38f,-2.213f},2.5f,.063f);
  V mid={side*ax,1.547f,2.79f};
  for(V f:frame){
   V d=mid+f-p;
   float w=.83f*(.071f+.929f*max(0.f,n.dot(d.norm())))/(1.f+.61f*d.dot(d));
   if(w>.005f)cool+=lit(p,mid+f)*w;
  }
 }
 return V{unit(ao/N),unit(vis/weights),unit(cool/K)};
}
int main(int argc,char **argv){
 if(argc<3)return 1;
 offsets();
 ifstream f(argv[1],ios::binary);
 uint32_t sizes[3];float ax;f.read((char*)sizes,12);f.read((char*)&ax,4);
 if(!f||sizes[0]>1500000||sizes[1]>1500000||sizes[2]>4000000)return 2;
 device=rtcNewDevice("threads=2");scene=rtcNewScene(device);
 RTCGeometry mesh=rtcNewGeometry(device,RTC_GEOMETRY_TYPE_TRIANGLE);
 void *p=rtcSetNewGeometryBuffer(mesh,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,12,sizes[0]);
 void *i=rtcSetNewGeometryBuffer(mesh,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,12,sizes[1]);
 f.read((char*)p,sizes[0]*12);f.read((char*)i,sizes[1]*12);
 vector<Sample> q(sizes[2]);vector<V> color(sizes[2]);
 f.read((char*)q.data(),q.size()*sizeof(Sample));
 if(!f)return 3;
 rtcCommitGeometry(mesh);rtcAttachGeometry(scene,mesh);rtcReleaseGeometry(mesh);rtcCommitScene(scene);
 if(rtcGetDeviceError(device)!=RTC_ERROR_NONE)return 4;
 #pragma omp parallel for schedule(dynamic,256) num_threads(2)
 for(unsigned k=0;k<q.size();k++)color[k]=shade(q[k],ax);
 rtcReleaseScene(scene);rtcReleaseDevice(device);
 ofstream out(argv[2],ios::binary);out.write((char*)color.data(),color.size()*sizeof(V));
 return out?0:5;
}
