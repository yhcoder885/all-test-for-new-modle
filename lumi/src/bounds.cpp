// Animated narrow-phase screening. Refit a fixed BVH for each evaluated part.
// Candidate pairs from this pass can also be inspected with Blender BVHTree
// via src/cross.py, which reports exact object names and world-space bounds.
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstdint>
#include <cassert>
struct V {
 float x,y,z;
 float operator[](int i)const{return i==0?x:i==1?y:z;}
 V operator+(V q)const{return {x+q.x,y+q.y,z+q.z};}
 V operator-(V q)const{return {x-q.x,y-q.y,z-q.z};}
 V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
};
struct Box{
 V lo,hi;
 void add(V v){
  lo.x=std::min(lo.x,v.x);lo.y=std::min(lo.y,v.y);lo.z=std::min(lo.z,v.z);
  hi.x=std::max(hi.x,v.x);hi.y=std::max(hi.y,v.y);hi.z=std::max(hi.z,v.z);
 }
 void join(const Box& b){add(b.lo);add(b.hi);}
 bool hit(const Box& b)const{
  return lo.x<=b.hi.x && hi.x>=b.lo.x && lo.y<=b.hi.y && hi.y>=b.lo.y && lo.z<=b.hi.z && hi.z>=b.lo.z;
 }
};
struct Tri{
 int i,j,k,id;
 bool shares(const Tri& b)const {
  return i==b.i||i==b.j||i==b.k||j==b.i||j==b.j||j==b.k||k==b.i||k==b.j||k==b.k;
 }
};
static inline bool separate(V axis,const V* a,const V* b){
 float na=axis.dot(axis);if(na<1.e-22f)return false;
 float x=a[1].dot(axis),y=a[2].dot(axis);
 float x0=std::min(0.f,std::min(x,y)),x1=std::max(0.f,std::max(x,y));
 float l=b[0].dot(axis),m=b[1].dot(axis),r=b[2].dot(axis);
 float y0=std::min(l,std::min(m,r)),y1=std::max(l,std::max(m,r));
 float d=std::max(y0-x1,x0-y1);
 return d>0 && d*d>1.e-12f*na;
}
bool touches(const V* pa,Tri p,const V* pb,Tri q){
 V a[]={{0,0,0},pa[p.j]-pa[p.i],pa[p.k]-pa[p.i]};
 V b[]={pb[q.i]-pa[p.i],pb[q.j]-pa[p.i],pb[q.k]-pa[p.i]};
 V na=a[1].cross(a[2]),nb=(b[1]-b[0]).cross(b[2]-b[0]);
 if(separate(na,a,b)||separate(nb,a,b))return false;
 for(int u=0;u<3;u++){
  V e=a[(u+1)%3]-a[u];
  for(int v=0;v<3;v++)if(separate(e.cross(b[(v+1)%3]-b[v]),a,b))return false;
  if(separate(e.cross(na),a,b)||separate((b[(u+1)%3]-b[u]).cross(nb),a,b))return false;
 }
 return true;
}
struct Node{Box b;int start,n,left,right;};
struct Tree{
 V* data=nullptr;std::vector<Tri> triangles;std::vector<Node> nodes;
 int add(int start,int k){
  int idx=nodes.size();nodes.emplace_back();
  nodes[idx].start=start;nodes[idx].n=k;nodes[idx].left=-1;
  if(k<=5)return idx;
  V v=data[triangles[start].i];Box b{v,v};
  for(int i=start;i<start+k;i++)b.add(data[triangles[i].i]);
  V size=b.hi-b.lo;int dir=size.x>=size.y&&size.x>=size.z?0:size.y>=size.z?1:2;
  auto p=triangles.begin()+start;
  auto center=[this,dir](Tri a){return data[a.i][dir]+data[a.j][dir]+data[a.k][dir];};
  std::nth_element(p,p+k/2,p+k,[&](Tri a,Tri b){return center(a)<center(b);});
  int l=add(start,k/2);int r=add(start+k/2,k-k/2);
  nodes[idx].left=l;nodes[idx].right=r;
  return idx;
 }
 void fit(){
  for(int n=(int)nodes.size()-1;n>=0;n--){
   Node& a=nodes[n];
   if(a.left<0){
    V v=data[triangles[a.start].i];a.b={v,v};
    for(int j=a.start;j<a.start+a.n;j++){
     Tri tri=triangles[j];a.b.add(data[tri.i]);a.b.add(data[tri.j]);a.b.add(data[tri.k]);
    }
   }else{
    a.b=nodes[a.left].b;a.b.join(nodes[a.right].b);
   }
  }
 }
};
static std::vector<Tree> trees;
extern "C" int make(V* data,int n,int* f){
 int id=trees.size();trees.emplace_back();Tree& t=trees.back();
 t.data=data;t.triangles.resize(n);t.nodes.reserve(n*2);
 for(int i=0;i<n;i++)t.triangles[i]={f[3*i],f[3*i+1],f[3*i+2],i};
 t.add(0,n);t.fit();return id;
}
extern "C" void refit(){for(Tree& t:trees)t.fit();}
static bool hit(Tree& a,Tree& b,int i,int j,int* out){
 Node const& A=a.nodes[i];Node const& B=b.nodes[j];
 if(!A.b.hit(B.b))return false;
 if(A.left<0 && B.left<0){
  for(int u=A.start;u<A.start+A.n;u++)for(int v=B.start;v<B.start+B.n;v++){
   Tri p=a.triangles[u],q=b.triangles[v];
   if(&a==&b&&p.shares(q))continue;
   if(touches(a.data,p,b.data,q)){out[0]=p.id;out[1]=q.id;return true;}
  }
  return false;
 }
 if(&a==&b && i==j)return hit(a,b,A.left,A.left,out)||hit(a,b,A.left,A.right,out)||hit(a,b,A.right,A.right,out);
 if(A.n>=B.n)return hit(a,b,A.left,j,out)||hit(a,b,A.right,j,out);
 return hit(a,b,i,B.left,out)||hit(a,b,i,B.right,out);
}
extern "C" void overlaps(int n,int* pairs,int* matches){
 for(int i=0;i<n;i++){
  matches[i*2]=matches[i*2+1]=-1;
  hit(trees[pairs[2*i]],trees[pairs[2*i+1]],0,0,matches+2*i);
 }
}
