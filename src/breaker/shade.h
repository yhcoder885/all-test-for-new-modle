#pragma once
#include "camera.h"

constexpr V white(1.f,.982f,.932f);
constexpr V zenith(.056f,.102f,.127f);
constexpr V haze(.151f,.237f,.248f);
constexpr V bright(.87f,.936f,.887f);
constexpr V deep(.0038f,.017f,.021f);
constexpr V glint(1.f,.414f,.109f);
constexpr V glowlamp(1.f,.268f,.048f);
const V sun=unit(V(-.632f,.476f,.771f));

inline float exposure(float g){return .94f+.12f*smooth(-.2f,1.7f,g)-.17f*smooth(7.f,13.f,g);}
inline float fifth(float t){return sq(t)*sq(t)*t;}
inline float fresnel(float ct,float f0){return f0+(1-f0)*fifth(1-ct);}
inline float ridge(float x){return 1.f-fabsf(x);}
inline float pulse(float x,float w){return expf(-sq(x/w));}
inline V channelTone(V x){
 x=vmax(x,0.f);float u=luma(x);
 float f=1.f/(1+.89f*u);
 V c=x*f;
 float l=sat(luma(c));
 c=mix(c,V(l),.09f+.45f*smooth(.37f,1.0f,l));
 // Preserve the toe of negative stock while rolling the lantern core to ivory.
 return c;
}
inline float display(float f){f=sat(f);return f<.0031308f?12.92f*f:1.055f*powf(f,1.f/2.4f)-.055f;}
inline float cloudShadow(V p,float g){
 return .53f+.24f*fb(p.x*.014f+g*.041f+p.y*.001f,p.z*.017f+p.y*.011f,3)+.22f*bell((p.x+p.z*.12f-41.f+g*8.f)/65.f);
}
inline V clearSky(V d){
 float t=max(.0f,d.y),near=bell(t/.43f);
 float lobe=powf(sat(dot(d,sun)),5.f);
 return (zenith*mix(.72f,1.8f,near)+bright*lobe*.32f);
}
inline V bounceApprox(V p,V d,float g){
 float u=sat(d.y);
 float lobe=dot(d,sun);
 V mid=mix(V(.021f,.049f,.061f),V(.143f,.227f,.246f),smooth(.024f,.83f,u));
 float light=sq(sq(sat(lobe))),shaft=bell((d.x+.51f)/.47f);
 float edge=1-.74f*smooth(.2f,.92f,((d.z*1.7f)-d.y)*(.93f+.21f*smooth(3.f,9.f,g)));
 return mid*(.71f+.29f*edge)+bright*(light*edge*.26f+shaft*sq(u)*.08f);
}
// Cloud base with a ragged lit rim and a moving core of virga. Wind from frame right.
V sky(V d,float g){
 float y=max(d.y+.15f,.056f);
 V p=d*(2.49f/y)+V(g*.085f+7.98f,138.f,-9.16f);
 float n=fb(p.x*.375f,p.z*.337f,4);
 float w=fb(p.x*.68f+1.47f*n,p.z*.49f-.92f*n,5);
 float s=fb(p.x*1.56f+w*.77f,p.z*1.57f+n*.68f,5);
 float fine=fb(p.x*6.2f+w*1.73f,p.z*6.3f+s*.73f,4);
 float mass=.49f*n+.31f*w+.17f*s+.068f*fine;
 float light=bell((d.x+.6f)*2.51f)*bell((d.y-.54f)*3.3f);
 float reverb=bell((d.y-.27f)*7.f),hole=light*.91f+.17f*reverb+.78f*mass;
 float a=smooth(-.57f,.81f,hole);
 V cloud=mix(V(.011f,.025f,.033f),V(.27f,.397f,.407f),a*a);
 cloud+=bright*max(0.f,hole-.52f)*1.87f;
 cloud=mix(cloud,V(.122f,.187f,.196f),.37f*bell((d.y+.03f)*4.f));
 float silver=smooth(.13f,.65f,s)*light*bell((hole-.51f)*3.9f);
 return cloud+bright*(silver*.46f);
}
inline V roughNormal(V n,V p,float scale,float amount,float hf){
 // A small set of irregular detail directions avoids blueprint-like triplanar seams.
 V v=p*scale;
 float x=v.x+.61f*v.z,y=v.y-.77f*v.z,u=v.x-1.13f*v.z-.21f*v.y;
 float nx=fb(x,y,3)+hf*(noise(5.33f*x+4.8f,y*5.43f)+.61f*noise(v.z*17,v.x*18));
 float ny=fb(y,u,3)+hf*(noise(5.6f*y,v.z*6.11f)+.68f*noise(v.x*13,v.y*17));
 float nz=fb(u,x,3)+hf*(noise(v.z*6.93f,x*4.51f)+.6f*noise(y*15,u*15));
 V d(nx,ny,nz);
 return unit(n+(d-n*dot(d,n))*amount);
}
inline float seaCells(float x,float y,float len){
 x*=len;y*=len;int ix=int(floorf(x)),iy=int(floorf(y));float best=8.f,second=9.f;
 for(int i=ix-1;i<=ix+1;i++)for(int j=iy-1;j<=iy+1;j++){
  uint h=i*3456493u+j*1484721u;
  float dx=x-i-.5f-.85f*(h01(h)-.5f),dy=y-j-.5f-.85f*(h01(h+317987)-.5f);
  float d=dx*dx+dy*dy;
  second=min(second,max(best,d));best=min(best,d);
 }
 return sqrtf(second)-sqrtf(best);
}

struct Paint{
 const Film& f;
 const Scene& scene;
 const Surge& surge;
 float g;
 const Spectra& sp;
 const Camera& cam;
 Paint(const Film& F,const Scene& world,const Surge& wave):f(F),scene(world),surge(wave),g(f.g),sp(wave.sp),cam(f.cam){}
 float lantern(V d)const{
  V v=unit(V(d.x,0,d.z));
  return .15f+.85f*powf(sat(dot(v,yaw(lampAngle(g)))),67.f);
 }
 V surface(Hit h,V p,V d)const{
  V n=h.n;
  if(dot(n,d)>0)n=-n;
  float pix=h.dist/cam.f;
  bool isRock=h.mat==BASALT||h.mat==ROCK||h.mat==STAIR;
  bool isWall=h.mat==PIER||h.mat==WALL||h.mat==ROUGH;
  if(h.mat==FLAME){
   // Parallax through the dark recess, gathered curtain and internal sill.
   float u=(p.x-LBASE.x)-.61f*d.x;
   float v=p.y-.61f*d.y;
   float sy=p.y>16.f?22.3f:p.y>10.f?13.1f:8.28f;
   float a=(v-sy);
   float curtain=.21f+.79f*smooth(.48f,.16f,fabsf(u+.15f*noise(a*.84f,8.24f)));
   float wall=.45f+.19f*fb(u*3.76f,v*.78f,3)+.22f*sin(u*31.46f+.32f*v);
   float warm=(.18f+.64f*curtain+wall*.6f)*(.064f+.93f*bell((a-.039f)/.79f));
   if(p.y>16.f)warm*=.16f+.84f*smooth(-.18f,.11f,a-.13f*noise(9.8f*u,13.64f));
   if(p.y<10.f)warm*=.21f+.29f*bell((u+.31f)*5.4f);
   if(p.y>10.f&&p.y<16.f)warm*=.84f+.85f*bell((u+.09f)*5.73f)*bell((a-.297f)*4.f);
   float wet=fb(p.x*81.4f,p.y*16.4f,3);
   return mix(glowlamp,glint,.74f*sat(warm))*(warm*(.82f+wet*.13f))+.007f*haze;
  }
  if(h.mat==GLASS){
   V v=unit(V(p.x-LBASE.x,0,p.z-LBASE.z));
   float a=lampAngle(g);
   float y=p.y-LAMP.y;
   float offset=atan2f(v.x,-v.z)-.161f;
   float optic=dot(v,yaw(a));
   float lens=expf(-sq((y+.11f)*1.34f)-sq((offset-.13f*sinf(a))/.64f));
   float hot=bell((y+.02f)*3.7f)*bell((offset+.06f)*5.6f);
   float fresnelRings=.76f+.24f*cosf(y*79.3f+.29f*noise(offset*11.f,y*3.4f));
   float interior=(.38f+.62f*sq(optic))*fresnelRings;
   float k=lantern(-d);
   float gleam=bell((offset+.937f)*4.3f)*bell((y-.55f)*1.2f);
   V glass=(haze*.046f+bright*gleam*.33f)*(.88f+.18f*fb(p.x*17.1f,p.y*3.72f,2));
   return glass+glowlamp*(.113f+.46f*interior)*lens+glint*(.168f+24.1f*k)*(lens*.347f+hot);
  }
  float grain=fb3(p*2.23f,4,.54f);
  float damp=.87f,shine=1,weather=0;
  V albedo;
  if(isRock){
   float fold=fb3(p*V(.93f,1.12f,.73f),4);
   float y=p.y+.24f*p.x+.17f*p.z;
   float crack=fb(p.z*1.91f+p.x*.71f,5.13f*y+grain*.7f,4);
   float rd=ridge(grain*.73f+.27f*crack);
   float ooze=bell((rd-.976f)*28.f);
   float small=fb3(p*17.43f,3);
   float black=.71f+.314f*fold+.32f*grain+.26f*small-.34f*ooze;
   albedo=mix(V(.019f,.024f,.029f),V(.123f,.108f,.079f),smooth(.16f,.98f,fold)*.81f)*max(.14f,black);
   if(h.mat==STAIR)albedo=albedo*1.86f+V(.007f,.009f,.008f);
   if(p.y<4.f){
    float salt=smooth(1.22f,4.21f,p.y-.73f*grain)*smooth(6.58f,1.82f,p.y+fold);
    albedo+=V(.048f,.054f,.047f)*salt;
   }
   float b=smooth(.75f,-.05f,pix*8.f);
   if(f.shot==0||(f.shot==1&&h.dist<10.f)){
    float bins=fb3(p*38.f,3);
    float salt=bell((fold-.18f*grain+.14f*bins-.21f)/.17f);
    float pit=bell((grain-.11f*small)/.071f);
    float shell=powf(sat(.42f+bins*.46f+.37f*salt),6.f);
    float algae=smooth(.15f,.85f,fold+.46f*bins+.33f*small);
    albedo=mix(albedo,V(.033f,.048f,.022f),algae*.41f);
    albedo+=V(.066f,.071f,.054f)*(shell*.47f+salt*.074f);
    albedo*=.88f+.25f*bins-.43f*pit;
   }
   float pond=smooth(.66f,1.05f,n.y)*smooth(.74f,-.08f,grain);
   damp=mix(.64f,1.f,pond);
   n=roughNormal(n,p,6.2f,.32f-.237f*pond,b);
   if(f.shot==0||(f.shot==1&&h.dist<10.f))n=roughNormal(n,p,72.7f,.15f-.078f*pond,.32f);
   shine=.75f+.18f*crack+.56f*pond;
  }else if(isWall){
   float seam=0,dirt=.17f*grain;
   V o=p-LBASE;
   float s=atan2f(o.x,-o.z);
   float sy=2.27f*p.y+grain*.034f;
   float sx=s*(h.mat==PIER?6.68f:4.35f)+.5f*(int(floorf(sy))&1)+grain*.026f;
   float course=h01(int(floorf(sy))*991u+int(floorf(sx))*7147u);
   seam=max(smooth(.89f,.99f,fract(sy)),smooth(.94f,.98f,fract(sx)));
   float stains=fb(s*13.2f,p.y*.17f,4);
   weather=smooth(-.12f,.69f,stains+dirt);
   float edge=fb(s*53.f,p.y*8.6f,3);
   float stain=bell((fract(s*2.38f+p.y*.0014f+.005f*grain)-.5f)*16.f);
   float tone=(h.mat==ROUGH?.46f:h.mat==PIER?.24f:.55f)*(.83f+.21f*edge-.31f*stain);
   dirt+=.18f*fb3(p*6.46f,3);
   albedo=mix(V(.52f,.493f,.41f),V(.135f,.104f,.068f),weather*.81f)*tone*(.86f+dirt+.34f*course-.51f*seam);
   n=roughNormal(n,p,4.79f,.15f,.52f);
   damp=.48f;shine=.54f;
  }else if(h.mat==RED){albedo=V(.18f,.032f,.008f)*(.86f+.23f*grain);damp=.6f;}
  else if(h.mat==METAL||h.mat==BLACK){albedo=V(.016f,.019f,.018f);damp=.86f;}
  else if(h.mat==COPPER){albedo=V(.017f,.055f,.049f);damp=.64f;}
  else if(h.mat==WOOD||h.mat==ROPE){albedo=V(.095f,.071f,.042f)*(.75f+.17f*grain);shine=.43f;}
  else albedo=V(.14f,.131f,.128f);
  if(f.shot==0||(f.shot==1&&h.dist<10.f)){
   if(h.mat==ROPE){
    float grain=fb(p.z*108.f+p.x*31.f,p.y*147.f-p.x*288.f,3);
    albedo=mix(V(.046f,.038f,.03f),V(.23f,.171f,.112f),smooth(-.27f,.82f,grain));
    n=roughNormal(n,p,153.f,.31f,.38f);
    damp=.61f;shine=.72f;
   }
   if(h.mat==METAL||h.mat==COPPER){
    float oxidation=fb3(p*V(14.f,6.7f,13.8f),4);
    float rust=smooth(-.14f,.79f,oxidation+.37f*fb3(p*37.f,3));
    albedo=mix(V(.012f,.028f,.028f),V(.167f,.052f,.014f),rust);
    n=roughNormal(n,p,29.f,.18f+.15f*rust,.29f);
    damp=.93f;shine=1.1f;
   }
  }
  albedo*=h.shade;
  float light=sat(dot(n,sun));
  float ao=1.f,occ=1;
  V r=refl(d,n);
  if(light>.001f&&scene.blocked(p+n*.015f,sun,80,1))light=0;
  if(f.quality||h.dist<9){
   if(scene.blocked(p+n*.014f,unit(n+U),min(4.51f,h.dist*.61f),1))ao*=.44f;
   if(scene.blocked(p+n*.014f,r,22,1))occ=.32f;
  }
  float k=cloudShadow(p,g);
  float skyLight=mix(.14f,.51f,sat(n.y*.61f+.48f));
  V env=V(.77f,.908f,.995f)*(skyLight*ao);
  V c=albedo*(env+white*(light*k*1.07f));
  if(isWall){
   c*=.69f+.31f*smooth(0.f,.67f,-dot(d,n));
   float recess=smooth(24.03f,22.34f,p.y);
   if(p.y<24.12f)c*=.44f+.56f*recess;
   float skyEdge=powf(1.f-sat(-dot(n,d)),2.27f)*sat(-n.x+.21f);
   c+=bright*(.107f*skyEdge);
  }
  float fre=fresnel(sat(-dot(d,n)),.054f)*shine*damp;
  float sheen=sat(dot(r,sun));
  V spec=bounceApprox(p,r,g)*(.23f+1.49f*sat(r.y*2.f+.1f))+bright*(powf(sheen,49.f)*.9f+1.2f*powf(sheen,293.f))*k;
  c+=spec*(fre*occ);
  if(f.shot==0||(f.shot==1&&h.dist<10.f)){
   // Large soft skylight over the cleft, liquid edge highlight and dark runoff.
   float cut=smooth(.71f,.19f,fabsf(r.x-.18f*r.z));
   float gloss=bell((r.z-.58f)/.58f)*smooth(-.05f,.43f,r.y);
   float width=bell((r.x+.11f)/.36f);
   float wet=powf(sat(.21f+.62f*grain+.47f*sat(n.y)),1.35f);
   float specMask=(.09f+.288f*wet)*(.33f+.54f*smooth(-.18f,.11f,grain));
   c+=V(.76f,.915f,.95f)*(cut*gloss*(.12f+.58f*width)*specMask*occ);
   if(h.mat==STAIR||h.mat==BASALT){
    float glints=powf(sat(dot(r,unit(V(-.19f,.78f,.64f)))),111.f);
    c+=bright*(glints*.27f*occ);
    c*=.67f+.51f*sat(n.y+.24f);
   }
  }
  if(len2(p-LAMP)<250.f){
   V dir=unit(LAMP-p);
   float diffuse=dot(n,dir);
   float lit=.17f+.83f*sat(diffuse);
   c+=glint*albedo*(4.f*lit/(1+len2(LAMP-p)))*lantern(-dir);
  }
  return c;
 }
 V waterOnSteps(Hit h,V p,V d)const{
  auto b=sp.ripple.get(p.x+g*1.47f,p.z+.78f*g);
  V n=unit(h.n+V(b.sl.x,0,b.sl.z)*.55f);
  if(dot(n,d)>0)n=-n;
  float c=sat(-dot(n,d)),F=fresnel(c,.023f);
  V r=refl(d,n);
  V ray=unit(d*.718f-n*(sqrtf(.484f+.516f*c*c)-.718f*c));
  Hit ground;ground.dist=1.5f;
  bool visible=scene.hit(p,ray,ground,1);
  float dist=visible?ground.dist:.61f;
  V q=p+ray*dist;
  float contact=1-smooth(.023f,.127f,dist);
  float front=h.k.z;
  float deep=smooth(.06f,.55f,dist);
  float patch=.47f+.26f*fb(q.x*2.61f,q.z*3.94f,4)+.23f*fb(q.x*14.f,q.z*16.f,3);
  float normal=visible?sat(ground.n.y):.51f;
  V groundLight=V(.018f,.024f,.024f)*max(.11f,patch)*(.56f+normal);
  V color=mix(groundLight,V(.007f,.039f,.047f),.17f+.48f*deep);
  V sky=mix(V(.041f,.069f,.077f),V(.61f,.773f,.783f),smooth(.024f,.49f,r.y));
  float openness=smooth(.76f,.42f,fabsf(r.x-.21f*r.z));
  float occ=scene.blocked(p+n*.013f,r,9.f,1)?.117f:1.f;
  float sunlit=bell((r.x+.16f)/.38f)*bell((r.z-.67f)/.39f);
  V reflected=(sky*(.38f+1.21f*openness)+bright*(sunlit*1.43f+sq(sunlit)*2.45f))*occ;
  color=mix(color,reflected,min(.87f,F+.015f));
  float foam=h.k.y+.31f*b.foam+front*.48f+.27f*contact;
  float x=(p.x+1.54f*g)*6.7f,y=(p.z+1.12f*g)*9.21f+.47f*x;
  float flow=fb(x*.46f,y*.45f,3);
  float curl=fb(x+flow*.82f,y+flow*1.27f,3);
  float tide=fb(x*2.77f+curl*1.31f,y*2.42f+flow*.89f,4);
  float film=foam+.29f*flow+.31f*curl+.29f*tide;
  float mask=smooth(.35f,.97f,film);
  float edge=contact*smooth(.21f,.63f,.51f+.43f*flow+.22f*curl);
  float thin=seaCells(x+curl*.41f,y+flow*.42f,3.61f);
  float grains=fb(x*6.37f,y*5.34f+curl*.31f,3,.61f);
  float air=smooth(.24f,.03f,thin)*(.32f+.63f*smooth(-.11f,.71f,grains));
  float patches=smooth(.22f,.8f,film*.61f+air*.19f+.32f*grains+front*.31f);
  float whitecaps=sat(mask*(.53f+.46f*air+.25f*grains)+patches*.56f+edge*(.19f+.37f*air+.19f*tide));
  V foamC=mix(V(.071f,.133f,.149f),V(.61f,.727f,.737f),sat(.37f+.31f*dot(n,sun)+.28f*tide+.23f*grains));
  foamC*=.43f+.53f*sat(n.y+.21f)+.19f*sunlit;
  return mix(color,foamC,whitecaps);
 }
 V water(Hit h,V p,V d)const{
  if(h.k.x< -2.49f)return waterOnSteps(h,p,d);
  bool wall=h.k.x>-.48f;
  float s=h.k.x,pix=h.dist/cam.f;
  float u=p.x, v=p.z;
  float drift=g*1.24f;
  if(wall){u+=g*.81f;v=-p.y+g*6.12f+p.z*.16f;}
  else {u+=.42f*drift;v+=drift;}
  V n=h.n;
  float foam=h.k.y, surge=h.k.z;
  float thickness=0,cream=0;
  if(wall){
   float ripples=.91f+1.31f*smooth(.5f,1.f,s);
   auto a=sp.chop.get(u*.78f,v*.68f);
   auto b=sp.capillary.get(u*.76f,v*.82f);
   float l=smooth(1.13f,.11f,pix);
   V p1=(a.sl-U*a.sl.y)*(1.32f*ripples)+V(b.sl.x,0,b.sl.z)*(.7f*l);
   n=unit(n+V(p1.x,-p1.z,0));
   foam=.47f*foam+.48f*a.foam+.2f*b.foam*l;
   thickness=smooth(.23f,.91f,s);
   float gaps=fb(u*.032f,v*.021f,4);
   cream=smooth(.745f+.093f*gaps,.964f+.063f*gaps,s);
   foam+=.48f*cream+.13f*thickness;
  }else{
   auto b=sp.capillary.get(u,v);
   auto c=sp.ripple.get(u,v);
   float a=smooth(.153f,.018f,pix);
   float q=smooth(.56f,.04f,pix);
   V bump=V(b.sl.x,0,b.sl.z)*(q*.68f)+V(c.sl.x,0,c.sl.z)*(.84f*a);
   n=unit(n+bump);
   foam+=.23f*b.foam*q+.108f*c.foam*a+.41f*surge;
  }
  if(dot(n,d)>0)n=-n;
  float N=sat(-dot(n,d)),light=sat(dot(n,sun));
  V r=refl(d,n);
  float F=fresnel(N,.026f);
  F=min(.83f,F);
  float sunDot=sat(dot(sun,r));
  float shadow=cloudShadow(p,g);
  float height=wall?smooth(-.01f,.95f,s):smooth(-2.5f,3.6f,p.y);
  float submerged=.5f+.5f*smooth(-.51f,.62f,n.y);
  V c;
  if(wall){
   float path=fb(u*.024f+.012f*v,v*.018f,4,.6f);
   float thread=fb(.18f*u,.076f*v+.021f*u,4);
   float bloom=smooth(.29f,.91f,s+path*.11f+.052f*thread);
   float rim=smooth(.72f,.95f,s+path*.047f);
   float dim=.78f+.47f*path+.22f*thread;
   V core=mix(V(.001f,.005f,.008f),V(.0048f,.038f,.043f),bloom);
   core+=V(.016f,.064f,.069f)*(rim*rim);
   float trans=.51f+.48f*submerged+.51f*max(0.f,light);
   float curl2=fb(u*.0161f+path*.12f,-v*.021f,4);
   float back=bell((s-.746f-path*.072f)/.146f)*smooth(-.35f,.64f,curl2);
   core+=V(.0046f,.042f,.039f)*back;
   c=core*max(.14f,dim)*trans;
  }else{
   float veil=smooth(-1.8f,3.f,p.y+.91f*h.k.y);
   c=mix(V(.0022f,.012f,.016f),V(.0094f,.074f,.081f),veil*.73f)*(.44f+.88f*submerged);
  }
  V reflection=bounceApprox(p,r,g);
  if(!wall){
   float tower=dot(unit(LAMP-p),r);
   float reflect=powf(sat(tower),145.f);
   if(r.z>.2f&&r.y>.01f&&reflect>.027f)reflection+=glint*(reflect*1.98f*lantern(p-LAMP));
  }
  float spec=powf(sunDot,62.f)*.99f+powf(sunDot,383.f)*1.57f;
  c=mix(c,reflection+bright*(spec*shadow),F);
  float scale=wall?.72f:2.f;
  float hx=u*scale,hy=v*scale;
  float grain=fb(hx*.57f,hy*.62f,3,.61f);
  float churn=fb(hx*.84f+1.32f*grain,hy*.72f+grain,3,.57f);
  float bubbles=fb(hx*2.28f+.59f*grain,hy*2.11f+.73f*churn,3);
  float froth=foam+.156f*grain+.109f*churn+.105f*bubbles;
  float foamMask=smooth(.194f,.71f,froth);
  float streak=smooth(.29f,.84f,foam*1.15f+.31f*churn+.24f*grain);
  if(wall)foamMask*=mix(.043f+.23f*thickness,.83f,smooth(.54f,.89f,s));
  if(wall){
   float ribbon=fb(hx*.16f+.31f*grain+hy*.026f,hy*.061f-.17f*churn,4);
   float curtain=fb(hx*.42f+1.04f*ribbon+hy*.054f,hy*.102f-.26f*churn,3);
   float fiber=smooth(.25f,1.11f,.56f*ribbon+.64f*curtain+.22f*churn+.31f*bubbles);
   float wet=smooth(.39f,.81f,s+.2f*ribbon+.11f*curtain-.17f*grain);
   foamMask=max(foamMask,cream*(.46f+.36f*churn+.18f*grain));
   foamMask=max(foamMask,fiber*wet*(.39f+.44f*cream));
  }
  else foamMask=max(foamMask,surge*(.72f+.36f*churn+.23f*grain));
  if(!wall&&foamMask>.07f&&pix*scale<.37f){
   float thin=seaCells(hx+grain*.39f,hy*.79f+churn*.31f,1.98f);
   float thread=1-smooth(.018f,.2f,thin);
   foamMask=foamMask*(.71f+.4f*thread)+thread*(.07f+.13f*streak)*smooth(.09f,.22f,foamMask);
  }
  float occ=sat(.38f+.49f*light+.21f*sat(n.y)+.12f*bubbles+.105f*churn+.1f*height);
  V foamC=mix(V(.069f,.124f,.14f),V(.62f,.702f,.689f),sq(occ))*shadow;
  if(wall)foamC*=.14f+.82f*cream+.21f*thickness;
  else foamC*=.83f+.17f*height;
  c=mix(c,foamC,sat(foamMask));
  return c;
 }
 V mist(V c,V p,V d,float distance,Hit h)const{
  float lit=sq(sat(dot(d,sun)));
  float height=sat((p.y-cam.p.y)/124.f);
  float far=1-expf(-min(1200.f,distance)*(.00122f-.00079f*height));
  float fog=bell((p.y-1.3f)/11.1f)*smooth(8.f,127.f,distance);
  float drag=.6f+.26f*fb(p.x*.028f+g*.138f,p.z*.019f+p.y*.09f,3);
  float m=sat(fog*drag*.49f);
  float a=far*.69f+m;
  V col=mix(V(.061f,.115f,.134f),V(.231f,.346f,.342f),.71f*lit+.68f*m);
  col+=V(.12f,.191f,.207f)*smooth(11.72f,14.49f,g)*m;
  return mix(c,col,sat(a*.78f));
 }
 V shade(float sx,float sy,float& depth)const{
  V d=cam.dir(sx,sy);
  Hit h;
  if(!scene.hit(cam.p,d,h)){depth=10240;return sky(d,g);}
  V p=cam.p+d*h.dist;
  depth=h.dist*dot(d,cam.front);
  V c=h.mat==WATER?water(h,p,d):surface(h,p,d);
  return mist(c,p,d,h.dist,h);
 }
};
