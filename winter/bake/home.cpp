// 离线求室内光线可见率，保留三路独立光源。运行中明暗随焰体真实节奏和距离变化，未烤进颜色。
#include <embree4/rtcore.h>
#include "map.inc"
struct Vertex{V p,n;float kind;};
struct Emitter{V p;float w;};
struct RGBA{float value[4];};
struct Domain{int base,end;bool room;};
vector<Vertex> verts;
vector<Domain> parts;
vector<array<unsigned,3>> tris;
const Emitter spots[3]={{{-345,-13,-366},1.f},{{315,121,-497},1.f},{{-413,97,449},1.f}};
Emitter flames[3];
RTCDevice device;
RTCScene scene;
template<class T>void read(ifstream&f,T*dst,size_t n){f.read((char*)dst,n*sizeof(T));if(!f)throw runtime_error("incomplete room");}
void loadRoom(string path){
 ifstream f(path+".den",ios::binary);
 unsigned h[2];read(f,h,2);if(h[0]!=0x5345474c||h[1]>10000)throw runtime_error("unknown layout");
 read(f,flames,3);
 for(auto& lamp:flames)lamp.p.y+=.37f;
 for(unsigned id=0;id<h[1];id++){
  unsigned code[3];read(f,code,3);
  auto [num,index,room]=code;
  size_t start=verts.size();
  if(num>4000000||index>num*12||index%3)throw runtime_error("implausible layout");
  parts.push_back({(int)start,int(start+num),!!room});
  verts.resize(start+num);read(f,verts.data()+start,num);
  vector<unsigned> idx(index);read(f,idx.data(),index);
  for(unsigned a=0;a<index;a+=3){
   unsigned i=idx[a]+start,j=idx[a+1]+start,k=idx[a+2]+start;
   if(i>=verts.size()||j>=verts.size()||k>=verts.size())throw runtime_error("invalid index");
   int mat=int(verts[i].kind+.5f);
   if(mat==18||mat==19||mat==20||mat==31)continue;
   tris.push_back({i,j,k});
  }
 }
 device=rtcNewDevice("threads=2");scene=rtcNewScene(device);
 auto mesh=rtcNewGeometry(device,RTC_GEOMETRY_TYPE_TRIANGLE);
 rtcSetSharedGeometryBuffer(mesh,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,verts.data(),0,sizeof(Vertex),verts.size());
 rtcSetSharedGeometryBuffer(mesh,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,tris.data(),0,sizeof(tris[0]),tris.size());
 rtcCommitGeometry(mesh);rtcAttachGeometry(scene,mesh);rtcReleaseGeometry(mesh);rtcCommitScene(scene);
 if(rtcGetDeviceError(device)!=RTC_ERROR_NONE)throw runtime_error("geometry load failed");
 cout<<verts.size()<<" vertices, "<<tris.size()<<" polygons, "<<parts.size()<<" objects"<<endl;
}
inline RTCRayHit cast(V o,V d,float reach,float bias=.016f){
 RTCRayHit h{};
 h.ray.org_x=o.x;h.ray.org_y=o.y;h.ray.org_z=o.z;
 h.ray.dir_x=d.x;h.ray.dir_y=d.y;h.ray.dir_z=d.z;
 h.ray.tnear=bias;h.ray.tfar=reach;h.ray.mask=~0u;
 h.hit.geomID=RTC_INVALID_GEOMETRY_ID;
 rtcIntersect1(scene,&h);return h;
}
inline float openTo(V o,V p,unsigned k,bool room){
 auto diff=p-o;
 float dist=diff.dist();
 auto res=cast(o,diff*(1.f/max(.001f,dist)),dist-.08f);
 if(res.hit.geomID==RTC_INVALID_GEOMETRY_ID)return 1.f;
 if(!room){
  const int m=int(.5f+verts[tris[res.hit.primID][0]].kind);
  if(m==6+int(k)||m==9+int(k)){
   // 半透明烛体会截掉直射亮斑，但向近处散出一片较宽的漫射光。
   return .11f+.26f*ease(0.f,1.f,res.ray.tfar/dist);
  }
  if(m==14)return .23f;
 }
 return .0f;
}
inline V cross(V a,V b){return {a.y*b.z-b.y*a.z,a.z*b.x-b.z*a.x,a.x*b.y-a.y*b.x};}
vector<V> hemi,disc;
void hemisphere(int count){
 for(int i=0;i<count;i++){
  float a=i*2.3999632f,t=(i+.5f)/count,d=sqrtf(t);
  hemi.push_back({sinf(a)*d,sqrtf(1.f-t),cosf(a)*d});
 }
 for(int i=0;i<197;i++){
  float t=i*2.3999632f,a=(i+.5f)/197.f;
  disc.push_back({cosf(t)*sqrtf(a),2.f*random01(793u*i)-1.f,sinf(t)*sqrtf(a)});
 }
}
RGBA occlusion(Vertex q,unsigned id,bool room,int aoCount,int taps,bool table){
 auto p=q.p,n=q.n;
 RGBA out{{1,1,1,1}};
 int kind=int(q.kind+.5f);
 if(n.dot(n)<.16f)n={0,1,0};
 const bool thin=kind==14||kind==25||kind==16||kind==23;
 float bias=table?.011f:room?.38f:kind==5?.018f:.044f;
 for(unsigned j=0;j<3;j++){
  V lamp=(room?spots:flames)[j].p;
  bool back=n.dot(lamp-p)<.0f;
  V pt=p+n*(back?-bias:bias);
  float value=0;
  unsigned shift=mix32(id*341313u+j*8311331u)%197;
  for(int k=0;k<taps;k++){
   V offset=disc[(shift+k*41)%197];
   if(room){
     offset=offset*(j==0?43.f:j==1?129.f:47.f);
     if(j==1){offset.z=0.f;offset.y*=1.117f;}
   }else{
     offset.x*=.861f;offset.y*=1.337f;offset.z*=.861f;
   }
   value+=openTo(pt,lamp+offset,j,room);
  }
  out.value[j]=value/taps;
 }
 V a=fabs(n.x)>.731f?V{.0f,0,1}:V{1,0,0};
 V axis=cross(a,n).norm(),side=cross(n,axis).norm();
 float phi=random01(id*347981u+83971u)*2.f*PI,co=cosf(phi),si=sinf(phi);
 V u=axis*co+side*si,v=side*co-axis*si;
 float radius=room?94.f:table?36.f:16.f;
 float clear=0;
 for(int k=0;k<aoCount;k++){
  auto h=hemi[k];
  int s=thin&&(k&1)?-1:1;
  V d=u*h.x+v*h.z+n*(s*h.y);
  float dist=cast(p+n*(s*bias),d,radius).ray.tfar;
  clear+=1.f-sq(1.f-unit(dist/radius));
 }
 float lit=clear/float(aoCount);
 out.value[3]=(.13f+.87f*lit)*(.68f+.32f*lit);
 return out;
}
void smoothDesk(vector<RGBA>&table,int w,int h){
 auto src=table;
 for(int step:{1,w}){
  #pragma omp parallel for schedule(static)
  for(int i=0;i<w*h;i++){
   auto value=src[i];
   int a=step==1?i%w:i/w,span=step==1?w:h;
   for(int k=0;k<4;k++){
    float sum=value.value[k],weight=1.f;
    for(int d:{-3,-2,-1,1,2,3}){
     if(a+d<0||a+d>=span)continue;
     float s=src[i+step*d].value[k],delta=abs(s-value.value[k]);
     float z=gauss(d*.49f)*gauss(delta*(k==3?2.7f:2.1f));
     sum+=s*z;weight+=z;
    }
    table[i].value[k]=sum/weight;
   }
  }
  src=table;
 }
}
void save(string file,const vector<RGBA>&m,int nx,int ny){
 vector<Byte> png={137,80,78,71,13,10,26,10},ihdr;be32(ihdr,nx);be32(ihdr,ny);
 ihdr.insert(ihdr.end(),{8,6,0,0,0});chunk(png,"IHDR",ihdr);
 vector<Byte> scan;
 for(int y=0;y<ny;y++){
  scan.push_back(4);
  for(int x=0;x<nx;x++)for(int c=0;c<4;c++){
   auto value=[&](int i,int j)->int{return i<0||j<0?0:2*lround(unit(m[j*nx+i].value[c])*127);};
   int a=value(x-1,y),b=value(x,y-1),d=value(x-1,y-1);
   int p=a+b-d,pa=abs(p-a),pb=abs(p-b),pc=abs(p-d);
   int estimate=pa<=pb&&pa<=pc?a:pb<=pc?b:d;
   scan.push_back((value(x,y)-estimate)&255);
  }
 }
 uLongf n=compressBound(scan.size());vector<Byte> buf(n);compress2(buf.data(),&n,scan.data(),scan.size(),7);
 buf.resize(n);chunk(png,"IDAT",buf);chunk(png,"IEND",{});
 ofstream f(file,ios::binary);f.write((char*)png.data(),png.size());
 cout<<file<<" "<<nx<<"x"<<ny<<", "<<png.size()<<" bytes"<<endl;
}
int main(int argc,char**argv){
 if(argc<4){cerr<<"home 场景前缀 输出文件夹 桌面宽度 [环境光采样 直接光采样]"<<endl;return 1;}
 string out=string(argv[2])+"/";
 loadRoom(argv[1]);
 int width=atoi(argv[3]),height=width*2/3,ao=argc>4?atoi(argv[4]):36,direct=argc>5?atoi(argv[5]):13;
 if(ao<=0||direct<=0||width<3)throw runtime_error("invalid settings");
 hemisphere(ao);
 vector<Byte> light(verts.size()*4);
 for(auto [start,end,room]:parts){
  #pragma omp parallel for schedule(dynamic,284)
  for(int i=start;i<end;i++){
   auto result=occlusion(verts[i],i,room,ao,direct,false);
   for(int k=0;k<4;k++)light[4*i+k]=lround(unit(result.value[k])*255.f);
  }
 }
 {ofstream f(out+"home.bin",ios::binary);f.write((char*)light.data(),light.size());}
 cout<<"illumination complete"<<endl;
 vector<RGBA> table(width*height);
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<height;y++)for(int x=0;x<width;x++){
  const int i=x+y*width;
  V pt={342.f*(x+.5f)/width-171.f,-11.86f,228.f*(y+.5f)/height-114.f};
  if(sq(pt.x)+sq(pt.z)<sq(50.01f))table[i]={{0,0,0,.11f}};
  else table[i]=occlusion({pt,{0,1,0},0},i,false,ao,direct,true);
 }
 smoothDesk(table,width,height);
 save(out+"desk.png",table,width,height);
 rtcReleaseScene(scene);rtcReleaseDevice(device);
}
