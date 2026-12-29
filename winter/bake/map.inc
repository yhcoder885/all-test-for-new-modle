// 公用向量运算和无色彩转换的 PNG 数据图写入。
#include <zlib.h>
#include <iostream>
#include <cstdint>
#include <vector>
#include <string>
#include <algorithm>
#include <cmath>
#include <fstream>
#include <cstring>
#include <chrono>
#include <array>

using namespace std;
constexpr float PI=3.141592653589793f;
inline float unit(float f){return max(0.f,min(f,1.f));}
inline float ease(float a,float b,float f){float k=unit((f-a)/(b-a));return k*k*(3.f-2.f*k);}
inline float sq(float f){return f*f;}
inline float gauss(float n){return expf(-sq(n));}
inline float lerp(float a,float b,float t){return a+(b-a)*t;}
inline float len(float a,float b){return sqrtf(a*a+b*b);}
inline float seg(float x,float z,float x1,float z1,float x2,float z2){
 float u=x2-x1,v=z2-z1;x-=x1;z-=z1;
 float d=unit((x*u+z*v)/(u*u+v*v));
 return len(x-u*d,z-v*d);
}
inline unsigned mix32(unsigned v){
 v^=v>>16;v*=0x7feb352du;v^=v>>15;v*=0x846ca68bu;v^=v>>16;return v;
}
inline float random01(unsigned v){return (mix32(v)>>8)*(1.f/16777216.f);}
inline float hash2(int x,int y){return random01(17239u*unsigned(x)+3259621u*unsigned(y));}
inline float noise(float x,float z){
 int i=floorf(x),j=floorf(z);float a=ease(0,1,x-i),b=ease(0,1,z-j);
 return lerp(lerp(hash2(i,j),hash2(i+1,j),a),lerp(hash2(i,j+1),hash2(i+1,j+1),a),b)-.5f;
}
struct V{
 float x=0,y=0,z=0;
 V operator+(V o)const{return {x+o.x,y+o.y,z+o.z};}
 V operator-(V o)const{return {x-o.x,y-o.y,z-o.z};}
 V operator*(float t)const{return {x*t,y*t,z*t};}
 float dist()const{return sqrtf(x*x+y*y+z*z);}
 float dot(V o)const{return x*o.x+y*o.y+z*o.z;}
 V norm()const{return *this*(1.f/max(1e-7f,dist()));}
};
struct Light{V center;float watt,nx,nz,w,h,cafe;};
struct Inst{
 float m[16],rgb[3];
 V pt(V a)const{return {a.x*m[0]+a.y*m[4]+a.z*m[8]+m[12],a.x*m[1]+a.y*m[5]+a.z*m[9]+m[13],a.x*m[2]+a.y*m[6]+a.z*m[10]+m[14]};}
};
using Pic=vector<V>;
using Byte=unsigned char;
void be32(vector<Byte>&p,uint32_t i){p.push_back(i>>24);p.push_back(i>>16);p.push_back(i>>8);p.push_back(i);}
void chunk(vector<Byte>&p,string name,const vector<Byte>&data){
 be32(p,data.size());size_t offset=p.size();
 p.insert(p.end(),name.begin(),name.end());p.insert(p.end(),data.begin(),data.end());
 uint32_t crc=crc32(0,p.data()+offset,4+data.size());
 be32(p,crc);
}
void save(string file,const Pic&m,int nx,int ny){
 vector<Byte> png={137,80,78,71,13,10,26,10},ihdr;be32(ihdr,nx);be32(ihdr,ny);
 ihdr.insert(ihdr.end(),{8,2,0,0,0});chunk(png,"IHDR",ihdr);
 vector<Byte> scan;
 for(int y=0;y<ny;y++){
  scan.push_back(4);
  for(int x=0;x<nx;x++)for(int c=0;c<3;c++){
   auto value=[&](int i,int j)->int{return i<0||j<0?0:lround(unit((&m[j*nx+i].x)[c])*255);};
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
