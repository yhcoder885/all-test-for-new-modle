// 方向光与运行时的正交相机采用同一个基底。高低字节分开存，第三通道保留表面标记。
V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
void moonAtlas(string path,int pixels){
 Pic data(pixels*pixels);
 const V sun={-22.53f,30.97f,-70.4f};
 const V n=sun.norm(),u=cross({0,1,0},n).norm(),v=cross(n,u);
 #pragma omp parallel for schedule(dynamic,4) num_threads(2)
 for(int y=0;y<pixels;y++)for(int x=0;x<pixels;x++){
  V start=sun+u*(88.f*((x+.5f)/pixels-.5f))+v*(88.f*((y+.5f)/pixels-.5f));
  float d=trace(start,n*(-1.f),148.f);
  int z=lround(unit((d-1.f)/147.f)*65535);
  data[y*pixels+x]={(z>>8)/255.f,(z&255)/255.f,0};
 }
 save(path+"moon.png",data,pixels,pixels);
}
// 顶点周围的局部能见度。半径短于建筑间距，防止重复计算外部的天光衰减。
void pointContact(string file,string path){
 if(file.size()>=6&&file.substr(file.size()-6)==".scene")file.resize(file.size()-6);
 ifstream input(file+".points",ios::binary);
 if(!input)return;
 uint32_t n;read(input,&n,1);
 if(!n)return;
 struct Pair{V pos,n;};
 vector<Pair> verts(n);vector<Byte> out(n,255);
 read(input,verts.data(),verts.size());
 const unsigned samples=52;
 #pragma omp parallel for schedule(dynamic,256) num_threads(2)
 for(unsigned j=0;j<n;j++){
  V normal=verts[j].n.norm();
  if(normal.dist()<.6f)continue;
  V o=verts[j].pos+normal*.0028f;
  V a=cross(abs(normal.x)<.8f?V{1,0,0}:V{0,1,0},normal).norm(),b=cross(normal,a);
  float sum=0;
  for(unsigned k=0;k<samples;k++){
   float az=2.39996322973f*k+.84f;
   float l=(k+.5f)/samples;
   V ray=a*(cosf(az)*sqrtf(l))+b*(sinf(az)*sqrtf(l))+normal*sqrtf(1-l);
   float d=trace(o,ray,.232f);
   sum+=unit(d/(.058f+d))*1.25f;
  }
  float s=unit(sum/samples);
  out[j]=lround(unit(.135f+.865f*powf(s,1.52f))*255.f);
 }
 ofstream f(path+"contact.bin",ios::binary);f.write((char*)out.data(),out.size());
 cout<<out.size()<<" contact samples"<<endl;
}
