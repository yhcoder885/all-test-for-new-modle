#pragma once
#include "strait.h"
#include "shade.h"
#include "spindles.h"

namespace film::strait {
using dawn::star;
inline C vapour(V d,F dist){
 F f=sat(dot(d,star));
 F halo=sq(sq(sq(f)));
 F gold=bell(length(d-star)*4.19f);
 return C(.074f,.097f,.147f)+C(.243f,.083f,.021f)*halo+C(.563f,.259f,.125f)*gold;
}
inline C airlight(C c,V d,F z){
 F dust=1-expf(-.0137f*z-.000082f*z*z);
 return mix(c,vapour(d,z),dust);
}
inline C exteriorSolid(const Hit& h,V d,F spread,bool mirror){
 auto m=h.tri->mat;
 if(m.type==K::light)return m.base;
 V p=h.p;
 Relief a=material(h,d,spread*h.dist,mirror);
 V n=a.n,r=reflection(d,n);
 F cosine=sat(-dot(n,d)),sun=sat(dot(n,star));
 F facing=sq(sat(dot(d,star)));
 F metallic=m.type==K::chrome?.84f:(m.type==K::brass||m.type==K::bronze?.58f:0.f);
 F k=tail(1-cosine),gloss=a.spec+(1-a.spec)*k;
 // Light transmitted through the paper differs from reflected light on old enamel.
 C sky=mix(C(.092f,.101f,.135f),C(.167f,.227f,.328f),.5f+.5f*n.y);
 C ground=V(.037f,.026f,.021f)+V(.118f,.041f,.011f)*ss(1.67f,.041f,min(p.y,highTide-p.y));
 C diffuse=sky+ground;
 C warm=C(2.647f,1.333f,.399f);
 F illum=1.f;
 if(sun>.015f&&rt::blocked(p+h.gn*.0036f,star,68))illum=.194f;
 diffuse+=warm*(illum*sun);
 Rng rng{677};
 diffuse+=bulbs(p+h.gn*.014f,n,false,rng)*.56f;
 if(m.type==K::paper){
  F back=sat(-dot(n,star));
  V u=ship.local(p);
  F fiber=.5f+.5f*ss(-.009f,.078f,u.y);
  F ply=u.y+.57f*abs(u.x)-.057f;
  F doubled=.76f*ss(.0027f,-.0013f,ply)+.19f*ss(.049f,.0f,u.y);
  F path=.41f+.59f*ss(.097f,.922f,abs(dot(n,star)));
  F sail=ss(.046f,.104f,u.y);
  F transmit=(.27f+.45f*facing+.54f*back)*(.64f+.36f*path);
  diffuse+=C(.905f,.526f,.267f)*transmit*fiber*(1.f-.42f*doubled);
  F cell=.41f+.59f*sat(dot(n,V{-.52f,.737f,-.491f}));
  diffuse*=.73f+.39f*cell+.165f*sail;
  diffuse+=C(.73f,.371f,.093f)*ss(.115f,.148f,u.y)*(.49f+.53f*back);
  a.color*=mix(white,C(.714f,.439f,.288f),.576f*doubled);
  // The light edge runs along the exposed top lip, ending at each crease.
  F rimHeight=u.x>0?.057f+.195f*u.x:.057f-.146f*u.x;
  F rim=bell((u.y-rimHeight)/.00214f)*ss(.007f,.041f,abs(u.z));
  diffuse+=C(.73f,.438f,.161f)*rim*(.52f+.86f*back);
  diffuse*=1.f-.366f*ss(.015f,0.f,u.y);
  a.color.y*=1.158f;
  F tooth=ss(.044f,.0036f,u.y+.0111f*noise(u.x*97.f,u.y*121.f));
  a.color*=1.f-.179f*tooth;
  a.rough*=1.f-.634f*tooth;
  gloss+=.067f*tooth;
  // Warm backlighting reveals paper thickness and the overlapping tri-fold.
  F corner=ss(.003f,.053f,abs(u.x)+.113f-u.y);
  F crease=ss(.004f,.0002f,abs(u.y-.058f-.228f*abs(u.x)));
  F fibres=noise(u.x*324.f+u.y*37.f,u.y*590.f-u.x*135.f);
  a.color*=.997f-.049f*corner+.191f*crease+.206f*(fibres-.5f);
  F tension=bell(634.f*ply);
  diffuse+=C(.081f,.064f,.041f)*(1.13f+tension*.84f);
  // The paper has been afloat for a minute. Capillary fibres remain dark
  // when it clears the water. The tide line deforms with the fold itself.
  F x=u.x+u.z*.021f,y=u.y+.018f*abs(u.z);
  F nap=noise(1121.f*x+167.f*y,159.f*y-207.f*x);
  F pulp=fbm(x*89.31f+3.67f,y*131.54f,4);
  F tide=y-.0084f-.0089f*pulp-.0034f*nap-.0023f*cosf(247.73f*x);
  F scale=ss(.0039f,.00059f,spread*h.dist);
  F pool=ss(.0027f,-.0038f,tide);
  F salt=ss(.0029f,.0006f,abs(tide));
  F tint=.313f*(pulp-.49f)+.112f*(nap-.5f);
  a.color*=1+scale*(tint-.061f*pool-.081f*salt);
  F ink=abs(sqrtf(sq(x-.081f)+sq(y-.046f))-.0314f);
  F stamp=ss(.00154f,.00034f,ink)*ss(.18f,.645f,pulp);
  a.color*=mix(white,C(.609f,.69f,.639f),stamp*scale);
 }
 if(m.type==K::rubber){
  diffuse+=C(.27f,.147f,.078f)*(.63f+.384f*abs(n.y));
  diffuse*=.899f+.14f*ss(.017f,.071f,highTide-p.y);
  gloss+=.078f;
 }
 C reflection=dawn::hemisphere(r,max(.004f,a.rough*.17f),false);
 reflection*=C(.79f,.854f,.932f)*(.349f+.531f*abs(r.y));
 reflection+=lampsGloss(p,n,r,a.rough);
 F shine=sq(a.rough)+.0073f;
 reflection+=warm*(.218f*illum*sq(shine/(shine*shine+.0009f+length2(r-star))));
 C spec=reflection*mix(white,a.color,metallic)*gloss;
 C base=diffuse*a.color*(1-.887f*gloss);
 return base+spec;
}
inline C skyLight(V d,F glint,F angle){
 C lit=dawn::hemisphere(d,glint,false);
 F sunlight=sat(dot(d,star));
 F highlight=1.76f*bell((1-sunlight)*237.f)+.73f*bell((1-sunlight)*45.f);
 F r=sq(max(.002f,glint))+.000057f;
 F field=expf(-.5f*length2(d-star)/r);
 return lit+C(1.31f,.731f,.281f)*(highlight+field*(.00953f+1.87f*angle)/sqrtf(r));
}
inline C skyMirror(V o,V d,F spread,bool high,F range){
 F r=abs(d.y);
 // At low angles the opposed sea is lost in the twilight.
 C c=skyLight(d,.0036f+range*.0017f,.071f);
 c=mix(c,c*C(.384f,.518f,.66f),ss(.078f,.48f,r));
 Hit h;
 if(rt::trace(o,d,h,133.f,.0019f)){
  C nearby=exteriorSolid(h,d,spread,true);
  C color=airlight(nearby,d,h.dist);
  c=mix(color,c,ss(46,119,h.dist));
 }
 return c;
}
inline F surfRadius(V p){
 V local=ship.local(p);
 return max(abs(local.z)-.033f+.023f*sq(local.x/.129f),abs(local.x)-.125f);
}
inline C deepWater(V p,V d,bool high,F dist){
 V w=interface::gravityWave(p,high);
 if(dist<22.6f){
  V m=swell::ripple.sample(p);
  w+=m*(ss(22.6f,2.f,dist)*.74f);
 }
 F s=high?-1:1;
 F edge=surfRadius(p);
 F meniscus=ss(.024f,.0f,abs(edge))*ss(.124f,.04f,abs(p.y-ship.p.y));
 if(meniscus>0){
  V side=ship.c*copysignf(1.f,dot(p-ship.p,ship.c));
  w.x-=side.x*.363f*meniscus;w.z-=side.z*.363f*meniscus;
 }
 F taper=1.f-.7f*ss(6,51,dist);
 V n=norm({-w.x*taper,s,-w.z*taper});
 F mu=sat(-dot(n,d));
 F f=.021f+.979f*tail(1-mu);
 V r=reflection(d,n);
 r.y=s*abs(r.y);
 C reflected=skyMirror(p+n*.0021f,r,.0018f*(1.f+.18f*dist),high,dist);
 V slip=p+V{.47f*w.x,.08f*w.z,.51f*w.z};
 F focus=clamp(swell::lens(slip,dist*.003f),.246f,2.136f);
 F well=ss(1.27f,11.41f,dist);
 C deep=mix(C(.016f,.049f,.065f),C(.014f,.038f,.058f),well);
 if(high){
  F u=powf(sat(dot(d,star)),5.f);
  V q=refract(d,n,.75019f);
  V v=p+q*5.61f;
  F band=.59f*noise(.39f*v.x+t*.10f,.48f*v.z-t*.036f)+.41f*noise(.82f*v.x-t*.094f,.854f*v.z+t*.055f);
  F shift=clamp(swell::lens(v*1.763f,dist*.009f),.142f,2.92f);
  focus=.421f*focus+.427f*shift+.286f*band;
  F ci=sat(.54f+.82f*w.x+.43f*w.z);
  deep=C(.012f,.061f,.128f)*(.34f+.27f*focus+.31f*band+.32f*ci+u*.31f)
       +C(.117f,.046f,.028f)*(u*(.46f+.45f*well+.21f*band));
  // The last shaft of submarine light reaches both sides of the cut.
  // It remains anchored to the wavy ceiling while the lens pitches down.
  if(t<46.974f){
   F a=ss(46.974f,44.883f,t);
   V incident=norm(V{.241f,.802f,.533f});
   F gap=1-dot(incident,q);
   F solar=(1.09f*bell(gap*24.38f)+2.74f*bell(gap*76.f))*ss(46.44f,45.23f,t);
   F aperture=.43f+.56f*band+.33f*focus;
   C passage=C(.086f,.459f,.609f)*(.33f+.43f*ci+.59f*focus)+C(1.14f,1.32f,1.19f)*solar;
   deep=mix(deep,passage*aperture,a*(.73f+.27f*ss(20.f,7.f,dist)));
  }
 }
 F c=sat(1.46f*sq(dot(d,star)));
 deep+=C(.041f,.032f,.019f)*c*(.639f+.421f*focus);
 F spangle=sat(dot(r,star));
 C result=mix(deep,reflected,f);
 result+=C(1.f,.51f,.224f)*(.046f*bell((1-spangle)*89)+.114f*bell((1-spangle)*543));
 result+=lampsGloss(p,n,r,.175f)*(f*.37f);
 F close=ss(.238f,.0f,edge)*ss(.19f,.038f,abs(ship.p.y-p.y));
 result*=1-.491f*close;
 if(high&&abs(p.x-mooring::center.x)<.93f&&abs(p.z-mooring::center.z)<.93f){
  V delta=p-mooring::center;
  F gap=abs(sqrtf(sq(delta.x)+sq(delta.z))-.342f);
  result*=1-.53f*ss(.181f,.05f,gap);
 }
 return result;
}
// Refraction across both interfaces of a water bead. A secondary ray can
// return an inverted image of the ladder, the sky, or the front of the boat.
inline C glassBead(V o,V d,V n,F angular){
 V r=reflection(d,n);
 V inner=refract(d,n,.75019f);
 V normal=norm(n-inner*(2*dot(inner,n)));
 V pass=refract(inner,-normal,1.333f);
 auto environment=[&](V v){
  F dist=far;
  V origin=o+v*.017f;
  bool high=false;
  bool water=interface::trace(origin,v,dist,high);
  Hit h;
  if(rt::trace(origin,v,h,dist)&&h.tri->mat.type!=K::drop){
   return airlight(exteriorSolid(h,v,angular,true),v,h.dist);
  }
  if(water){
   C c=deepWater(origin+v*dist,v,high,dist);
   c=airlight(c,v,.51f*dist);
   return mix(c,dawn::hemisphere(v,.014f),ss(14.f,60.f,dist));
  }
  return dawn::hemisphere(v,.007f);
 };
 F cosine=sat(-dot(d,n));
 F fresnel=.035f+.965f*tail(1-cosine);
 C light=mix(environment(pass),environment(r),fresnel);
 F fire=3.76f*bell((1-dot(r,star))*71.f)+.97f*bell((1-dot(pass,star))*92.f);
 F translucency=.194f*ss(54.61f,53.21f,t);
 light=mix(light,skyLight(d,.027f,.012f),translucency);
 return light*C(.874f,.943f,.992f)+C(1.647f,.916f,.412f)*fire+C(.167f,.146f,.118f)*tail(1-cosine);
}
inline Sample shore(V o,V d,F angular){
 bool high=false;
 F dist=far;
 bool water=interface::trace(o,d,dist,high);
 Hit h;
 if(rt::trace(o,d,h,dist)){
  C c=h.tri->mat.type==K::drop?glassBead(h.p,d,h.n,angular):exteriorSolid(h,d,angular,false);
  c=airlight(c,d,h.dist);
  if(t<46.314f)c+=C(.038f,.097f,.117f)*ss(46.314f,45.f,t);
  return {c,h.dist,h.n,h.tri->mat.type==K::drop?4:(h.tri->mat.type==K::paper?3:1)};
 }
 if(water){
  V p=o+d*dist;
  C c=deepWater(p,d,high,dist);
  F mixup=ss(high?16.7f:33.f,high?76.f:102.f,dist);
  c=airlight(c,d,dist*.507f);
  if(mixup>0) c=mix(c,dawn::hemisphere(d,angular),mixup);
  return {c,dist,high?-Y:Y,2};
 }
 C air=dawn::hemisphere(d,angular);
 return {air,far};
}
void animate(){
 rt::detach();
 swell::rings.clear();
 paperShip(t);
 spray::transfer();
 mooring::swing();
 // The two corners detach, then touch down at different moments.
 auto corner=[](F x,F z,F event,F power){
  F angle=.042f+.221f*sinf(event*1.47f);
  V w=vessel(event)+turn(V{x,-.009f,z},Y,-angle);
  swell::circles(w.x,w.z,event,power);
 };
 corner(-.091f,-.018f,53.162f,.857f);
 corner(.092f,.013f,53.247f,.71f);
 corner(.073f,-.026f,53.421f,.63f);
 corner(-.106f,.023f,57.948f,1.143f);
 corner(.088f,-.017f,58.056f,1.16f);
 corner(-.047f,-.033f,58.143f,.84f);
 interface::update();
 rt::update();
}
}

