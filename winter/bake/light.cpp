// 以游戏实际静态原型和实例变换为输入。输出地表照度、积雪状态和供活动物体采样的辐照度格。
// 编译依赖 Embree 4 和 zlib。程序不依赖在线服务。
#include <embree4/rtcore.h>
#include "map.inc"
template<class T>void read(ifstream &f,T*dst,size_t n){f.read((char*)dst,n*sizeof(T));if(!f)throw runtime_error("scene data truncated");}
RTCDevice device;
RTCScene scene;
vector<Light> lamps;
vector<int> regions[36*36];
// 房间地坪 55.5mm。不让室外雪层穿过地板，墙内过渡带也禁止二次堆雪。
struct Floor{float x,z,c,s,w,d;};vector<Floor> floors;
void clearFloors(float x,float z,float&h,float&loose){
 for(auto f:floors){
   float dx=x-f.x,dz=z-f.z;
   if(abs(dx)>7.1f||abs(dz)>7.1f)continue;
   float gap=max(abs(f.c*dx-f.s*dz)-f.w,abs(f.s*dx+f.c*dz)-f.d);
   float ice=ease(-.07f,.095f,gap);
   h=lerp(min(.023f,h),h,ice);loose*=.25f+.75f*ice;
 }
}
void load(string file){
 {ifstream rooms(file+".house",ios::binary); Floor f;
  while(rooms.read((char*)&f,sizeof(f)))floors.push_back(f);
  if(floors.size()<1)throw runtime_error("缺少房屋边界，请重新导出场景");
 }
 device=rtcNewDevice("threads=2");scene=rtcNewScene(device);
 ifstream f(file,ios::binary);uint32_t header[3];read(f,header,3);
 if(header[0]!=0x4156454e||header[1]>40000||header[2]>4096)throw runtime_error("scene format");
 lamps.resize(header[2]);read(f,lamps.data(),lamps.size());
 for(int z=0;z<36;z++)for(int x=0;x<36;x++){
  for(int i=0;i<int(lamps.size());i++){
   auto l=lamps[i];
   float d=len(x*2-35-l.center.x,z*2-35-l.center.z);
   if(d<(l.w>0?9.6f:12.5f))regions[z*36+x].push_back(i);
  }
 }
 vector<V> vertices;
 vector<array<unsigned,3>> tris;
 for(unsigned k=0;k<header[1];k++){
  uint32_t code[4];read(f,code,4);
  auto [role,n,ic,count]=code;
  vector<V> p(n);vector<unsigned> idx(ic);vector<Inst> items(count);
  read(f,p.data(),p.size());read(f,idx.data(),idx.size());read(f,items.data(),items.size());
  if(role==7||role==6)continue;
  for(auto&ins:items){
   unsigned offset=vertices.size();
   for(auto&v:p)vertices.push_back(ins.pt(v));
   for(unsigned i=0;i<ic;i+=3){
    unsigned a=offset+idx[i],b=offset+idx[i+1],c=offset+idx[i+2];
    if(a==b||a==c||c==b)continue;
    if(max(vertices[a].y,max(vertices[b].y,vertices[c].y))<.012f)continue;
    if(min(vertices[a].y,min(vertices[b].y,vertices[c].y))>30.f)continue;
    tris.push_back({a,b,c});
   }
  }
 }
 RTCGeometry mesh=rtcNewGeometry(device,RTC_GEOMETRY_TYPE_TRIANGLE);
 void *p=rtcSetNewGeometryBuffer(mesh,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,sizeof(V),vertices.size());
 void *i=rtcSetNewGeometryBuffer(mesh,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,sizeof(tris[0]),tris.size());
 memcpy(p,vertices.data(),vertices.size()*sizeof(V));memcpy(i,tris.data(),tris.size()*sizeof(tris[0]));
 rtcCommitGeometry(mesh);rtcAttachGeometry(scene,mesh);rtcReleaseGeometry(mesh);rtcCommitScene(scene);
 if(auto error=rtcGetDeviceError(device);error!=RTC_ERROR_NONE)throw runtime_error("Embree geometry error");
 cout<<lamps.size()<<" emitters, "<<tris.size()<<" opaque triangles"<<endl;
}
inline float trace(V o,V d,float reach){
 RTCRayHit rh{};
 rh.ray.org_x=o.x;rh.ray.org_y=o.y;rh.ray.org_z=o.z;
 rh.ray.dir_x=d.x;rh.ray.dir_y=d.y;rh.ray.dir_z=d.z;
 rh.ray.tnear=.006f;rh.ray.tfar=reach;rh.ray.mask=-1;
 rh.hit.geomID=RTC_INVALID_GEOMETRY_ID;
 rtcIntersect1(scene,&rh);
 return rh.ray.tfar;
}
inline bool clearLine(V o,V d,float reach){
 RTCRay r{};
 r.org_x=o.x;r.org_y=o.y;r.org_z=o.z;r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;
 r.tnear=.005f;r.tfar=reach;r.mask=-1;
 rtcOccluded1(scene,&r);
 return r.tfar>=0;
}
// 道面法线沿 y。沿实际通行路径压实，店门和外摆有分支，路缘受风堆积。
V cover(V pt,float warm,float openness){
 float x=pt.x,z=pt.z,r=len(x,z);
 float low=noise(x*.61f,z*.51f);
 float mid=noise(x*2.1f+52,z*1.38f);
 float grain=noise(x*5.5f,z*5.8f);
 float detail=noise(14*x+71,10*z-15);
 float ripple=.13f*low+.081f*mid+.037f*grain+.015f*detail;
 float wind=.43f*sin(15.f*noise(.153f*x,.167f*z)+x*1.3f+z*3.6f)+.86f*noise(x*.673f-.478f*z+.89f,1.08f*z+.69f*x+6);
 float ax=abs(x+.16f*sinf(z*.41f)+.12f*low);
 float wheel=gauss((ax-1.04f-.06f*wind)/.103f)+.62f*gauss((ax-1.36f+.059f*wind)/.163f);
 float road=max(ax-2.66f+.22f*wind,abs(z-16.3f)-14.55f);
 float ring=max(r-6.6f,1.86f-r);
 float side=min(seg(x,z,-4.25f,2.12f,-9.2f,1.9f)-1.16f,seg(x,z,4.1f,1.1f,12.5f,-1.64f)-1.21f);
 float back=seg(x,z,2.1f,-2.9f,4.7f,-7.5f)-1.07f;
 float steps=40;
 for(int sign:{-1,1})for(int k=0;k<3;k++){
  float door=10.9f+7.4f*k;
  steps=min(steps,seg(x,z,sign*1.73f,door+.33f,sign*4.9f,door)-.94f);
 }
 float plaza=min(min(ring,road),min(steps,min(side,back)))+.51f*low+.291f*mid+.096f*grain+.048f*detail;
 float entry=min(1.f-ease(-.94f,.86f,steps),1.f-ease(-1.f,.56f,side));
 float plowed=1-ease(-.47f,.32f,plaza);
 float pass=(1-ease(-1.38f,.02f,road))*.85f;
 float circles=gauss((r-4.69f-.34f*wind-.63f*low)/.86f);
 float wheelMarks=unit((1-ease(-.85f,.39f,road))*wheel);
 float foot=unit(.14f*plowed+max(max(pass*.68f+.34f*wheelMarks,circles*.801f),entry*.741f)
              +.23f*gauss((ax-1.93f)/.27f)*(1-ease(-.58f,.26f,road)));
 float ice=1-ease(.931f,1.f,len((x+17)/8,z/6));
 float drift=gauss((plaza-.33f+.15f*wind)/.36f)*(.76f+.6f*low+.25f*mid);
 float voids=.07f+.091f*noise(.57f*x+.52f*z,1.4f*z)+.046f*noise(3*x,2*z)+.025f*wind;
 float melt=unit((.021f+.093f*warm+.035f*(1-openness))*(.59f+.8f*foot));
 float soft=unit(.80f-.41f*plowed-.45f*foot+.27f*drift+.255f*low+.173f*mid+.119f*grain+.046f*detail-melt);
 float bare=unit((foot*.715f+plowed*.23f+.237f*wheelMarks+voids+melt+.29f*mid+.19f*grain+.071f*detail+.43f*low-.395f)*1.17f);
 float loose=unit(soft*(1-bare*.77f)+.145f*drift);
 float h=.002f+.033f*loose+.038f*drift+(.068f*ripple+.005f*wind+.003f*noise(7*x+z*4,z*9))*loose
      -.0062f*wheelMarks-.012f*bare-.004f*foot;
 h=lerp(h,-.066f,ice);
 h*=1.f-ease(30.65f,32.f,r);
 clearFloors(x,z,h,loose);
 return {unit((h+.075f)*5),loose,bare};
}
const V moon=V{-.32f,.44f,-1.f}.norm();
struct Radiation{float sky,sun,power,cafe;};
Radiation field(V p,int samples,unsigned seed,bool volume){
 // 天空项采用余弦加权半球，近遮挡比远处的山体更暗。固定方位序列并在像素内旋转。
 float sky=0,sun=0,power=0,cafe=0,phase=random01(seed)*2*PI;
 int n=samples;
 for(int i=0;i<n;i++){
  float ay=(i+.5f)/n,phi=phase+2.39996323f*i;
  float y=volume?ay:sqrtf(ay),s=sqrtf(1.f-y*y);
  V d={s*cosf(phi),y,s*sinf(phi)};
  float t=trace(p,d,17.f);
  sky+=.37f*ease(.012f,.66f,t)+.37f*ease(.11f,5.2f,t)+.26f*ease(.53f,14.8f,t);
 }
 sky/=n;
 if(!volume){
  int ns=max(3,samples/4);
  for(int i=0;i<ns;i++){
   float phi=phase+2.39996323f*i,s=sqrtf((i+.5f)/ns)*.043f;
   V d=moon+V{s*cosf(phi),s*sinf(phi),0};
   if(clearLine(p,d,49))sun+=1.f/ns;
  }
 }
 int iz=clamp(int((p.z+36)*.5f),0,35),ix=clamp(int((p.x+36)*.5f),0,35);
 for(int id:regions[iz*36+ix]){
  auto& l=lamps[id];V L=l.center-p;
  float rr=L.dot(L),r=sqrtf(rr);bool pane=l.w>.001f;
  if(rr>(pane?63.f:118.f))continue;
  float inc=volume?.54f:unit((L.y+.029f)/max(r,.001f));
  float soft=1-ease(pane?4.f:6.1f,pane?7.9f:10.8f,r);
  float spread=pane?(-l.nx*L.x-l.nz*L.z):r;
  if(pane&&spread<.008f)continue;
  // 点灯和窗子都是有尺寸的面光源。窗光分为灯罩下的直接光与墙地反弹的较宽光。
  float flux=l.watt*(.043f+inc)*soft/(.39f+rr);
  if(pane)flux*=l.w*l.h*1.43f*unit(spread/(r+.04f));
  else flux*=1.84f;
  if(flux<.0003f)continue;
  int m=flux>.024f?max(3,n/3):(flux>.003f?2:1);
  float visible=0;
  for(int i=0;i<m;i++){
   float a=random01(seed*347u+id*417u+i*18238u)-.5f,b=random01(seed*58781u+id*827u+i*317u)-.5f;
   V delta;
   if(pane){
    float t=i%3==0?.148f:.854f;
    float side=a*l.w*t,dy=i%3==0?.45f+.12f*b:b*l.h*.86f,into=i%3==0?1.06f:.112f;
    delta=V{side*l.nz-l.nx*into,dy,-l.nx*side-l.nz*into};
   }else delta=V{a*.22f,b*.164f,.21f*(random01(seed+i*2671u+id)-.5f)};
   V ray=L+delta;
   float length=ray.dist();if(length<=.08f)continue;
   float end=pane?.023f:(l.watt>3?.354f:.255f);
   if(length<end||clearLine(p,ray*(1.f/length),length-end))visible+=1.f/m;
  }
  flux*=.061f+.939f*visible;
  if(l.cafe)cafe+=flux;else power+=flux;
 }
 return {sky,sun,power,cafe};
}
Pic filter(const Pic&in,int w,int h,int begin=0){
 Pic out(w*h);
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){
  auto idx=j*w+i;
  V sum={};float sw=0;
  for(int q=-1;q<=1;q++)for(int p=-1;p<=1;p++){
   auto n=clamp(j+q,0,h-1)*w+clamp(i+p,0,w-1);
   float weight=(q?1:2)*(p?1:2);
   auto v=in[n+begin];
   weight/=1.f+7.f*abs(v.y-in[idx+begin].y)+4.f*abs(v.x-in[idx+begin].x)+4.f*abs(v.z-in[idx+begin].z);
   sw+=weight;sum=sum+v*weight;
  }
  out[idx]=sum*(1.f/sw);
 }
 return out;
}
#include "precise.inc"
int main(int argc,char**argv){
 if(argc<4){cerr<<"light scene.bin output_dir size [samples] [volume grid width]\n";return 1;}
 auto now=chrono::steady_clock::now();
 load(argv[1]);string path=string(argv[2])+"/";
 int w=atoi(argv[3]),n=argc>4?atoi(argv[4]):24,res=argc>5?atoi(argv[5]):96;
 moonAtlas(path,argc>6?max(128,atoi(argv[6])):2048);
 pointContact(argv[1],path);
 if(w==0){rtcReleaseScene(scene);rtcReleaseDevice(device);return 0;}
 int h=w;Pic light(w*h),state(w*h),cafe((w/4)*(w/4));
 vector<float> ridge;
 ifstream crest(string(argv[1])+".ridge",ios::binary);
 if(crest){ridge.resize(640*512);read(crest,ridge.data(),ridge.size());}
 // 单独保存咖啡馆的可开关灯，边长十六米，中心 (4,11)。
 #pragma omp parallel for schedule(dynamic,4) num_threads(2)
 for(int j=0;j<h;j++){
  for(int i=0;i<w;i++){
   float x=((i+.5f)/w-.5f)*64.f,z=((j+.5f)/h-.5f)*64.f;
   V p{x,.05f,z};
   V rough=cover(p,0,1);
   p.y=rough.x*.2f-.075f+.016f;
   if(!ridge.empty()&&x>=-27.f&&x<-7.f&&z>=-8.f&&z<8.f){
    p.y=max(p.y,.039f+ridge[int((x+27)*32)+640*int((z+8)*32)]);
   }
   auto L=field(p,n,mix32(j*w+i+9135u),false);
   light[j*w+i]={L.sky,sqrtf(unit(.73f*L.power)),L.sun};
   int cx=i-w*7/16,cz=j-w*35/64;
   if(cx>=0&&cx<w/4&&cz>=0&&cz<w/4)cafe[cz*(w/4)+cx]={sqrtf(unit(.65f*L.cafe)),0,0};
   state[j*w+i]=cover(p,L.power+L.cafe,L.sky);
  }
  if(j%max(1,w/8)==0)cout<<j<<" of "<<h<<", "<<chrono::duration<double>(chrono::steady_clock::now()-now).count()<<"s"<<endl;
 }
 auto filt=filter(light,w,h);
 save(path+"ground.png",filt,w,h);save(path+"relief.png",state,w,h);
 save(path+"cafe.png",filter(cafe,w/4,w/4),w/4,w/4);
 // 地面和屋面至天顶的遮挡。用于风雪和脚步扬粉。树冠可能透雪，保留微小缝隙。
 int cells=min(768,w);
 Pic shelter(cells*cells);
 #pragma omp parallel for schedule(dynamic,8) num_threads(2)
 for(int z=0;z<cells;z++)for(int x=0;x<cells;x++){
  float px=((x+.5f)/cells-.5f)*80.f,pz=((z+.5f)/cells-.5f)*80.f;
  V A{px,31.25f,pz};
  float top=31.25f-trace(A,{0,-1,0},31.25f);
  float safe=0;
  for(int i=0;i<4;i++){
   V loc{px+(i%2-.5f)*.206f,31.25f,pz+((i/2)-.5f)*.206f};
   safe+=.25f*(31.25f-trace(loc,{0,-1,0},31.25f));
  }
  shelter[z*cells+x]={unit(top/31.25f),unit(safe/31.25f),unit((top-.062f)*1.154f)};
 }
 save(path+"shelter.png",shelter,cells,cells);
 int sz=res;
 if(res>0){
  Pic fieldData(sz*sz*24);
  #pragma omp parallel for schedule(dynamic) num_threads(2)
  for(int k=0;k<24;k++)for(int j=0;j<sz;j++)for(int i=0;i<sz;i++){
   V p{((i+.5f)/sz-.5f)*64.f,.165f+.5f*k,((j+.5f)/sz-.5f)*64.f};
   auto l=field(p,max(8,n/2),mix32((k*sz+j)*sz+i),true);
   fieldData[(j+(k/6)*sz)*sz*6+i+(k%6)*sz]={l.sky,sqrtf(unit(.5f*l.power)),sqrtf(unit(.5f*l.cafe))};
  }
  save(path+"volume.png",fieldData,6*sz,4*sz);
 }
 cout<<"complete, "<<chrono::duration<double>(chrono::steady_clock::now()-now).count()<<"s"<<endl;
 rtcReleaseScene(scene);rtcReleaseDevice(device);
}
