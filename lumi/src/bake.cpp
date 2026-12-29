// Bake a short-range diffuse occlusion value into each painted strand.
// Rest-space samples keep the penumbra consistent during turntable shots.
#include "bounds.cpp"
static inline V mul(V a,float q){return {a.x*q,a.y*q,a.z*q};}
static inline V unit(V a){return mul(a,1/std::sqrt(std::max(1.e-16f,a.dot(a))));}
struct Ray {
 V p,d,inv;float dist;
 bool clip(const Box &b)const{
  float t1=(b.lo.x-p.x)*inv.x,t2=(b.hi.x-p.x)*inv.x;
  float lo=std::max(std::min(t1,t2),0.f),hi=std::min(std::max(t1,t2),dist);
  for(int i=1;i<3;i++){
   t1=(b.lo[i]-p[i])*inv[i];t2=(b.hi[i]-p[i])*inv[i];
   lo=std::max(lo,std::min(t1,t2));hi=std::min(hi,std::max(t1,t2));
  }
  return hi>=lo;
 }
 void cast(Tree& a,int k){
  Node const& b=a.nodes[k];
  if(!clip(b.b))return;
  if(b.left>=0){cast(a,b.left);cast(a,b.right);return;}
  for(int i=b.start;i<b.start+b.n;i++){
   Tri t=a.triangles[i];
   V x=a.data[t.i],e=a.data[t.j]-x,f=a.data[t.k]-x;
   V h=d.cross(f);float det=e.dot(h);
   if(fabsf(det)<1.e-8f)continue;
   V q=p-x;float u=q.dot(h)/det;
   if(u<0||u>1)continue;
   V j=q.cross(e);float v=d.dot(j)/det;
   if(v<0||u+v>1)continue;
   float hit=f.dot(j)/det;
   if(hit>0.03f)dist=std::min(dist,hit);
  }
 }
};
extern "C" void occlusion(int n,V* xyz,V* normals,int nt,int* f,int count,float* result){
 auto idx=make(xyz,nt,f);Tree& a=trees[idx];
 for(int i=0;i<n;i++){
  V N=unit(normals[i]);
  if(N.dot(N)<.5f){result[i]=0;continue;}
  V U=unit((std::abs(N.z)<.82f?V{0,0,1}:V{1,0,0}).cross(N)),W=N.cross(U);
  V P=xyz[i]+mul(N,.19f);
  float occl=0,weight=0;
  for(int j=0;j<count;j++){
   float u=(.5f+j)/count,angle=2.39996323f*j+float((uint32_t(i)*2654435761u)>>20)*.0015339808f;
   V D=mul(U,std::cos(angle)*std::sqrt(u))+mul(W,std::sin(angle)*std::sqrt(u))+mul(N,std::sqrt(1-u));
   Ray ray{P,D,{1.f/(D.x+1.e-14f),1.f/(D.y+1.e-14f),1.f/(D.z+1.e-14f)},56.f};ray.cast(a,0);
   float x=std::max(0.f,1-ray.dist/56.f);
   float w=1+.44f*D.z-.17f*D.y;
   occl+=x*x*w;weight+=w;
  }
  result[i]=occl/weight;
 }
 trees.clear();
}
