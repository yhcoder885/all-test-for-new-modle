// 自然冰层中的裂缝、成串析出的气泡和早前的短程冰刀磨痕。场景只使用一张米制映射。
// 本程序没有图库依赖。运行时脚下新刀痕由实际脚踝位置写入独立通道。
#include "map.inc"
int W=2048,H=1536;float zoom=128;
Pic field;
unsigned sampleId=2179051;
float rng(float a=0,float b=1){return lerp(a,b,random01(++sampleId));}
struct XZ{float x,z;};
void dot(XZ p,float radius,float value,int layer,int bubble=0){
 float x=W*.5f+p.x*zoom,y=H*.5f+p.z*zoom;
 float r=radius*zoom,s=r+.57f,ex=1;
 float fade=min(1.f,r*1.91f);
 if(bubble)ex=.75f;
 int x0=max(0,(int)floorf(x-s)),x1=min(W-1,(int)ceilf(x+s));
 int y0=max(0,(int)floorf(y-s)),y1=min(H-1,(int)ceilf(y+s));
 for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){
  float d=len(i+.5f-x,(j+.5f-y)/ex);
  float f=unit(r+.57f-d)*fade;
  if(bubble)f*=.47f+.4f*ease(.54f,1.f,d/max(.01f,r))+.25f*unit((j-y)/r);
  V &v=field[j*W+i];float &ch=layer==0?v.x:layer==1?v.y:v.z;
  ch=max(ch,value*f);
 }
}
void stroke(XZ a,XZ b,float r,float val,int layer){
 float dx=b.x-a.x,dz=b.z-a.z;
 int n=max(2,(int)ceilf(zoom*len(dx,dz)*2));
 for(int k=0;k<=n;k++){
  float t=float(k)/n;
  dot({a.x+t*dx,a.z+t*dz},r,val,layer);
 }
}
void seam(XZ start,float distance,float ang,float width,float energy,int depth){
 float path=0;XZ a=start;
 float dir=ang,slip=0;
 while(path<distance){
  const float ds=rng(.016,.108),p=path/distance;
  path+=ds;
  dir=dir*.95f+ang*.05f+rng(-.074f,.074f);
  if(rng()<.073)dir+=rng(-.29,.29);
  XZ b{a.x+ds*cosf(dir),a.z+ds*sinf(dir)};
  float force=energy*(.72f+.28f*rng())*(1.f-ease(.72f,1.f,p));
  float radius=width*(.89f-.49f*p)*rng(.64,1.15);
  stroke(a,b,radius,force,0);
  if(rng()<.76)stroke(a,b,radius*2.96f,.17f*force,0);
  if(rng()<.82){
   slip=.73f*slip+rng(-.023,.023);
   XZ c{b.x+sinf(dir)*slip,b.z-cosf(dir)*slip};
   stroke(a,c,radius*.41f,.41f*force,0);
  }
  if(depth>0&&rng()<.041)seam(a,distance*rng(.056,.262),dir+rng(.41,1.12)*(rng()>.5?1:-1),width*.41f,energy*rng(.37,.88),depth-1);
  a=b;
 }
}
int main(int argc,char**argv){
 if(argc<2)return 1;
 if(argc>2){W=atoi(argv[2]);H=W*3/4;zoom=W/16.f;}
 field.resize(W*H);
 // 大的压力裂隙多在湖边。细线在横向裂隙附近结束，中心保持连贯的厚冰。
 for(int i=0;i<27;i++){
  float a=2*PI*(i+rng(-.36,.36))/27;
  XZ p{8*cosf(a),6*sinf(a)};
  seam(p,rng(1.12,5.3),a+PI+rng(-1.1,1.1),rng(.004,.018),rng(.33,.82),2);
 }
 seam({-6.8f,3.2f},12.4f,-.443f,.0071f,.53f,2);
 seam({6.84f,1.3f},5.3f,-2.353f,.0091f,.64f,2);
 for(int i=0;i<94;i++){
  XZ p{rng(-8.,8.),rng(-6,6)};
  seam(p,rng(.53,2.94),rng(0,6.283),rng(.0018,.0068),rng(.11,.49),1);
 }
 for(int i=0;i<420;i++){
  XZ a{rng(-8.,8.),rng(-6,6)};
  float scale=rng(.011,.185),intensity=rng(.148,.89);
  int n=4+int(rng(0.,rng(18,65)));
  for(int j=0;j<n;j++){
   float b=rng(0,6.283),d=scale*rng(.08,1.83);
   XZ p{a.x+cosf(b)*d,a.z+sinf(b)*d};
   float r=.0016f+.023f*powf(rng(),6.f)*(.31f+scale*3.79f);
   dot(p,r,intensity*rng(.39,1.),1,1);
  }
 }
 for(int j=0;j<6700;j++)dot({rng(-8.,8.),rng(-6,6)},rng(.001,.0056),rng(.11,.67),1);
 for(int i=0;i<227;i++){
  const float r=rng(2.67,5.16),ry=rng(2.27,3.31);
  float a=rng(0,6.283),dist=rng(.47,3.65),b=a+dist/max(r,ry),sx=rng(-.78,.78),sy=rng(-.37,.37),f=rng(.078,.63);
  int n=ceilf(dist*22);
  XZ p;
  for(int j=0;j<=n;j++){
   float t=float(j)/n,u=lerp(a,b,t);
   XZ m{(r+.27f*sinf(u*3+i))*sinf(u)+sx,ry*cosf(u)+sy};
   float e=f*ease(0,.047,t)*(1.-ease(.84,1.,t))*rng(.71f,1.0f);
   if(j>0){
    stroke(p,m,.00241f,e,2);
    if(rng()<.46f){
     float k=rng(-.019,.016);
     dot({m.x+sinf(u)*k,m.z+cosf(u)*k},rng(.002,.008),e*.42,2);
    }
   }
   p=m;
  }
 }
 save(argv[1],field,W,H);
}
