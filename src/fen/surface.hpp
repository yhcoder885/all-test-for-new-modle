#pragma once
#include "air.hpp"
#include "world.hpp"
vector<V> waterBuffer;
inline V woodShade(V p,V c,V d){
 float x=p.x-pathX(p.z);
 float sl=(pathX(p.z+.075f)-pathX(p.z-.075f))/.15f;
 float u=x/sqrtf(1.f+sl*sl),v=p.z+x*sl/(1.f+sl*sl);
 float plank=floorf(v/.183f+.5f),seam=abs(fract(v/.183f+.5f)-.5f)*2.f;
 float flow=nf(u*5.63f,v*1.72f);
 float knotX=.29f*nf(plank*1.37f,34.71f);
 float knotY=plank*.183f+.063f*nf(11.72f,plank);
 float heart=sqrtf(sq((u-knotX)*.66f)+sq(v-knotY));
 float knot=sm(.079f,.016f,heart)*sm(-.45f,.26f,nf(plank*2.79f,11.91f));
 flow+=knot*.93f*sinf(heart*226.f);
 float w=v+flow*.0036f+nf(u*12,v*21)*.0015f;
 float veins=.34f*nf(u*6.f,w*117.f)+.27f*nf(u*12.f,w*259.f)+.14f*nf(u*32.f,w*461.f);
 float flaw=sm(.49f,.78f,abs(nf(u*2.13f,w*173.f)))*.45f;
 float scratch=sm(-.41f,.28f,nf(u*1.83f,v*146.f)+.3f*nf(u*13.16f,v*411.2f));
 float wet=sm(-.57f,.49f,nf(u*6.f,v*7.1f)+.53f*nf(u*12.f,w*27.f)+.119f*nf(u*33.4f,w*78.5f));
 float bounce=sm(.733f,.991f,seam)*(.43f+.57f*scratch);
 float slope=veins*.143f+flow*.019f+.03f*nf(u*56.f,v*43.f);
 float shine=pow4(sat(1.f+d.y+slope));
 float puddle=sm(.52f,.91f,wet)*sm(.57f,.21f,abs(u));
 float rim=sm(.438f,.52f,abs(u));
 float pool=sm(.38f,.96f,puddle);
 float moving=1.f+.24f*nf(u*3.17f+T*1.43f,v*2.23f)+.15f*nf(u*7.f+T*3.32f,v*4.91f);
 c=c*(.61f+veins*.97f+.146f*flow)*(1.f-flaw)*(1.f-.63f*knot);
 float glaze=(.029f+.62f*shine)*(.33f+wet*.56f)*max(.163f,1.f+1.04f*veins)+pool*(.058f+.029f*scratch);
 float silver=.086f*bounce+.038f*sm(.91f,.999f,scratch)*wet;
 float light=sm(.12f,.78f,.49f+.29f*nf(u*2.31f,v*1.72f)+.13f*nf(u*13.9f,w*31.f)+.11f*nf(u*41.f,w*51.f));
 c+=V(.54f,.655f,.681f)*((glaze+silver)*moving*(.68f+.62f*light));
 c*=.91f+.18f*scratch;
 c+=V(.023f,.044f,.018f)*rim*(.54f+.46f*nf(u*67.f,v*14.f));
 c*=1.f-rim*.44f;
 return c;
}
inline V stoneShade(V p,V c){
 float slope=sm(41.f,67.f,p.y);
 float x=p.z;
 float y=p.y+abs(p.x)*.43f*slope;
 float f=fb(x*.042f,y*.048f);
 float strata=nf(x*.14f+f*.57f,y*.02f)+.59f*nf(x*.43f,y*.061f);
 float run=sm(.06f,.97f,nf(x*.86f+strata*.34f,y*.07f)+.43f*nf(x*3.4f,y*.34f));
 float bands=sm(.465f,.50f,abs(fract((x+7.15f)/7.f)-.5f));
 float lift=sm(53.f,86.f,p.y)*sm(28.f,7.f,abs(p.x-crest(p.z)));
 float light=.84f+.32f*f+.17f*strata-.22f*run-.13f*bands+.22f*nf(x*3.21f,y*2.71f);
 c=c*max(.067f,light);
 float seam=fb(x*.77f,y*.31f)+.29f*fb(x*1.71f+f,y*1.36f);
 c+=V(.074f,.079f,.081f)*lift*max(.08f,1.f+.51f*strata+.48f*seam);
 float moss=sm(.36f,.97f,nf(x*.17f+1.01f*f,y*.13f+1.3f)+.41f*nf(x*1.17f,y*.61f)+.25f*seam);
 float drips=sm(.27f,.91f,nf(x*2.74f+f*.84f,y*.062f)+.18f*seam)*run;
 c=c*ler(V(1.f),V(.77f,1.15f,.59f),moss)+V(.012f,.026f,.011f)*(moss*.86f);
 c+=V(.028f,.037f,.036f)*drips*(.47f+.53f*lift);
 return c;
}
inline V shade(const Px &v,float px,float py,bool reflected){
 V ray=eye.ray(px,py),origin=eye.o;
 if(reflected){origin.y=-origin.y;ray.y=-ray.y;}
 V d=unit(ray);
 float z=v.w>0?1.f/v.w:530.f;
 V p=origin+ray*z;
 V c=v.col;
 bool outdoor=true;
 switch(v.m){
 case SKY:c=sky(d);outdoor=false;break;
 case EARTH:{
  float dirt=fb(p.x*3.41f,p.z*3.67f);
  c*=.72f+.27f*dirt+.23f*nf(p.x*31.f,p.z*31.f)+.09f*nf(p.x*127,p.z*117);
  if(p.y<.062f)c=c*.46f+V(.026f,.034f,.035f);
  break;}
 case LEAF:{
  V local=p-willow;
  float west=sm(1.47f,-3.31f,local.x);
  float leaflight=fb3(V((p.x+.67f*T)*.71f,p.y*.84f,p.z*1.14f));
  float crown=sm(.52f,3.21f,sqrtf(sq(local.x+.31f)+sq(local.y-4.22f)+sq(local.z)));
  float rim=sm(1.47f,3.69f,abs(local.x+.33f));
  c*=.29f+.39f*crown+.16f*west+.34f*sm(-.53f,.76f,leaflight);
  c+=V(.029f,.042f,.043f)*rim*sm(.37f,.85f,leaflight);
  break;}
 case HERB:case SPIRE:{
  c*=.84f+.22f*nf(p.x*5.71f,p.z*4.99f)+.18f*nf(p.z*15,p.y*7.3f);
  break;}
 case TIMBER:c=woodShade(p,c,d);break;
 case POST:case TRUNK:case NAIL:{
  float bark=.63f+.41f*nf((p.x+p.z)*37.f,p.y*5.9f)+.23f*nf(p.x*127.1f,p.y*41.7f)+.16f*n3(p*64.f);
  c*=max(.11f,bark);
  if(v.m==TRUNK){
   float x=p.x-willow.x,y=p.y-willow.y;
   float moss=sm(.93f,-.08f,y)*sm(-.49f,.31f,nf(x*16.3f,p.z*14.7f)+.57f*n3(p*5.f));
   float side=sm(.36f,-.23f,x-.21f*sinf(y*2.94f));
   float shining=sm(.5f,.93f,nf((x+p.z)*39.f,y*4.74f));
   c=c*V(1.26f,1.091f,.933f)*(.68f+side*1.4f)+V(.037f,.068f,.021f)*moss+V(.081f,.094f,.089f)*(side*shining*.52f);
  }
  break;}
 case WIN:c*=.87f+.13f*nf(p.x*13,p.y*2);outdoor=false;break;
 case ROOF:case CLAP:{
  c*=.73f+.23f*nf(p.x*1.23f,p.y*.92f)+.18f*nf(p.x*16.f,p.y*5.f);
  V r=p-(house+V(-1.72f,1.49f,-3.42f));
  c+=V(.259f,.098f,.029f)*expf(-sq(r.x*.73f)-sq(r.y*1.28f)-sq(r.z*.81f));
  break;}
 case STNL:case STNR:c=stoneShade(p,c);outdoor=false;break;
 default:break;
 }
 if(outdoor){
  float lit=.72f+.27f*nf(p.x*.132f+T*.31f,p.z*.13f)+.23f*nf(p.x*.32f+T*.91f,p.z*.39f);
  float tree=expf(-.071f*(sq(p.x-willow.x+1.1f)+sq(p.z-willow.z)));
  float edge=sm(.21f,1.5f,p.y);
  float sky=1.f-(v.m==TRUNK?.19f:.51f)*tree*sm(2.12f,.23f,p.y);
  c=c*(max(.16f,lit)*sky*(.73f+.41f*edge)+air.flash)*V(.924f,1.f,1.f);
 }
 Air a=(reflected?waterair:air).get(px,py,z);
 if(v.m==SKY&&d.y>.11f)a.tr=max(a.tr,.91f*sm(.11f,.83f,d.y)*sm(11.7f,14.4f,T));
 return c*a.tr+a.s;
}
void buildReflection(){
 if(!reflections)return;
 int n=mirror.nx,m=mirror.ny;
 waterair.build(true);
 waterBuffer.resize(m*n);
 #pragma omp parallel for schedule(dynamic,2)
 for(int y=0;y<m;y++)for(int x=0;x<n;x++){
  waterBuffer[y*n+x]=shade(mirror.buf[y*n+x],(x+.5f)/mirror.scale,(y+.5f)/mirror.scale,true);
 }
}
inline V reflectedColor(float u,float v){
 float x=min(mirror.nx-1.01f,max(0.f,u*mirror.scale)),y=min(mirror.ny-1.01f,max(0.f,v*mirror.scale));
 int a=int(x),b=int(y);
 x-=a;y-=b;
 const V *p=waterBuffer.data()+b*mirror.nx+a;
 return ler(ler(p[0],p[1],x),ler(p[mirror.nx],p[mirror.nx+1],x),y);
}
V river(V p,V d,float x,float y,float z){
 float px=p.x+T*.412f,pz=p.z-T*.127f;
 float longwave=fb(px*2.77f,pz*2.18f);
 float sx=longwave*.031f+.033f*nf(px*13.9f+T*1.17f,pz*4.9f)+.015f*nf(px*29.f,pz*14.3f);
 float sy=.043f*nf(px*4.64f,pz*9.69f+T*.97f)+.021f*nf(px*23.f,pz*26.f)+.019f*nf(px*47.3f,pz*61.7f);
 float drops=0,crests=0;
 for(int i=0;i<2;i++){
  float a=(p.x+.013f*longwave)*(i?6.28f:4.13f),b=(p.z+.009f*longwave)*(i?6.28f:4.13f);
  int u=floorf(a),v=floorf(b);
  float m=randf(coord(u,v)+i*7763u);
  float t=fract(T*(i?2.67f:1.93f)*(.74f+.51f*m)+m);
  float r=sqrtf(sq(a-u-.5f+.14f*sinf(m*124.f))+sq(b-v-.5f+.13f*cosf(m*91.f)));
  float ripple=sinf((44.3f+14.3f*m)*(r-t*.725f))*bell(r,t*.52f,.128f)*(1.f-t)*sm(.5f,.35f,r)*(.13f+.84f*sm(.11f,.79f,m));
  drops+=ripple;
  crests+=abs(ripple)*(.58f+.42f*nf(a,b));
  sy+=ripple*.072f;
  sx+=ripple*.032f;
 }
 float fresnel=sat(.036f+.851f*pow4(sat(1+d.y+sy)));
 V spec=reflectedColor(x+sx*eye.focal*.59f,y+sy*eye.focal*.74f);
 V dark(.011f,.026f,.024f);
 float cover=sm(.89f,.31f,fabsf(p.x-pathX(p.z)));
 V water=dark*(.78f+.51f*longwave)+spec*(.19f+.89f*fresnel);
 water+=V(.034f,.041f,.043f)*(drops*drops)+V(.027f,.033f,.032f)*crests;
 water*=1.f+.14f*nf(px*7.1f,pz*4.4f)+.091f*nf(px*23.f,pz*14.2f);
 water*=1-.53f*cover;
 Air a=air.get(x,y,z);
 return water*a.tr+a.s;
}

