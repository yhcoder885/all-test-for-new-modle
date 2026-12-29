#pragma once
#include "illumination.h"
#include "matter.h"
#include "haze.h"
namespace film{
const V waterTint(.073f,.27f,.343f);
inline C breathe(C c,V p,V d,F dist){
 F a=hall(p.z+dist*d.z*.6f);
 F m=expf(-dist*mix(.016f,.047f,a));
 C fog=mix(C(.049f,.083f,.09f),C(.043f,.156f,.182f),a);
 return c*m+fog*(1-m);
}
inline C openAir(V o,V d){
 F u=sat(d.y);
 F h=ss(-.08f,.37f,d.y);
 return mix(C(.021f,.078f,.103f),C(.073f,.241f,.326f),h);
}
inline C lampsGloss(V o,V n,V r,F rough){
 auto &near=nearby(o);
 C c;
 for(int i=0;i<near.count;i++){
  auto &a=lamps[near.ids[i]];
  V d=a.p-o;
  F k=dot(d,r);if(k<-.1f||k>=a.extent)continue;
  V v=closest(o+r*k,a)-o;
  F len2=length2(v),l=1/sqrtf(.00001f+len2);
  F g=sat(dot(r,v)*l);
  F radius=sq(rough)+.68f*a.radius*l;
  F spec=radius/((2-2*g)+sq(radius));
  c+=a.flux*(sq(spec)*.23f*ss(.97f,.992f,g)/(len2+.03f));
 }
 return c;
}
inline C surfaceShade(const Hit& h,V d,F spread,bool cheap,bool underwater=false){
 auto& m=h.tri->mat;
 if(m.type==Kind::light)return m.base;
 V o=h.p;
 Relief col=material(h,d,spread*h.dist,cheap);
 V n=col.n,r=reflection(d,n);
 Irr irr=readlight(h);
 F h0=hall(o.z);
 F visibility=irr.direct*air::beam(o);
 F sun=sat(dot(n,beamDir))*visibility;
 F wave=swell::lens(o);
 F foc=clamp(wave,0.f,5.f);
 F caust=1+(foc-1)*(.36f+.23f*ss(1.2f,-.2f,o.y));
 F haze=.12f+.17f*irr.open;
 F f=tail(1-sat(-dot(d,n)));
 C dif=irr.amb*(.68f+.32f*caust*ss(4,.33f,o.y)+.32f*ss(.33f,4,o.y));
 C beam=sunlight(o);
 dif+=beam*(sun*caust);
 if(underwater){
  dif*=C(.51f,.84f,.9f)*(.55f+.41f*foc);
 }
 if(m.type==K::paper){
  dif+=C(.31f,.26f,.14f)*(.63f+.37f*n.y)+vapor*(.21f*h0);
  dif+=C(1,.33f,.068f)*(h0*.46f*sat(-dot(n,beamDir)));
 }
 F reflect=col.spec+(1-col.spec)*f;
 C spec=irr.amb*(.4f+.14f*n.y);
 F k=sq(col.rough);
 F sunAlignment=1-sat(dot(r,beamDir));
 F lobe=sq(k/(sq(k)+.008f+sunAlignment*2));
 spec+=beam*(lobe*.23f*visibility);
 spec+=lampsGloss(o,n,r,col.rough);
 if(m.type==K::chrome||m.type==K::brass||m.type==K::bronze)spec*=col.color;
 return col.color*dif*(1-.88f*reflect)+spec*reflect;
}
inline C upperSea(V p,V d,F len,bool cheap){
 V wave=swell::upper(p);
 V n=norm({wave.x,-1,wave.z});
 V q=refract(d,n,.75188f);
 F spec=sat(dot(q,beamDir));
 F ripple=noise(p.x*.27f+t*.36f,p.z*.21f-t*.24f);
 F fleck=ss(.63f,.981f,spec);
 F pool=.63f*noise(3*q.x+p.x*.08f+11,3*q.z+p.z*.09f-t*.024f)+.371f*ripple;
 C c=mix(C(.021f,.149f,.217f),C(.136f,.67f,.84f),sq(sat(q.y)));
 c*=.571f+.817f*pool;
 c+=C(.857f,1.61f,1.81f)*sq(fleck);
 c+=C(6.7f,6.88f,5.726f)*(sq(bell((1-spec)*112))+.327f*bell((1-spec)*26));
 return c;
}
inline C dryRay(V o,V d,F footprint,bool cheap,F *depth=nullptr){
 F high=d.y>.0001f?(overhead-o.y)/d.y:far;
 V p=o+d*high;
 if(high>0&&high<far&&p.z>12.05f){
  V wave=swell::ceiling.sample(p);
  high+=wave.y/d.y;
  p=o+d*high;
 }else high=far;
 Hit h;
 if(rt::trace(o,d,h,high)){
  if(depth)*depth=h.dist;
  C c=surfaceShade(h,d,footprint,cheap);
  return breathe(c,o,d,h.dist);
 }
 if(depth)*depth=high;
 if(high<far)return breathe(upperSea(p,d,high,cheap),o,d,high);
 return openAir(o,d);
}
struct Sample{C c;F depth;};
inline Sample shade(V o,V d,F angular){
 F ground=d.y<-.0001f?-o.y/d.y:far,sky=d.y>.0001f?(overhead-o.y)/d.y:far;
 F limit=min(ground,sky);
 Hit h;
 if(rt::trace(o,d,h,min(limit+.195f,far)))limit=min(h.dist,limit);else h.dist=far;
 if(ground<far&&ground<=h.dist+.144f){
  V p=o+d*ground;
  V w=swell::lower(p,ground<9);
  F adjust=clamp(w.y/min(d.y,-.085f),-.23f,.23f);
  F dist=ground+adjust;
  p=o+d*dist;
  if(dist<h.dist){
   V wave=swell::lower(p,ground<9);
   V normal=norm({-wave.x,1,-wave.z});
   F mu=sat(-dot(normal,d));
   F fresnel=.022f+.978f*tail(1-mu);
   V refl=reflection(d,normal);
   refl.y=abs(refl.y);
   V off=p+normal*.00093f;
   C reflectionColor=dryRay(off,refl,angular*1.29f,true);
   C below=waterTint*.35f;
   V through=refract(d,normal,.75188f);
   if(rt::trace(p-normal*.0017f,through,h,15)){
    C k=exponent(V{-1.12f,-.459f,-.326f}*h.dist);
    C dry=surfaceShade(h,through,angular*1.58f,true,true);
    below=dry*k+waterTint*(white-k)*(.288f+.338f*hall(p.z));
   }
   C color=mix(below,reflectionColor,fresnel);
   return {color,dist};
  }
 }
 if(h.dist<far){
  C c=surfaceShade(h,d,angular,false);
  F metallic=h.tri->mat.type==K::chrome?.76f:0;
  if(metallic>0){
   V r=reflection(d,h.n);
   c=mix(c,dryRay(h.p+h.n*.001f,r,angular*2,true),metallic);
  }
  return {c,h.dist};
 }
 if(sky>0&&sky<far){
  V p=o+d*sky;
  if(p.z>12.05f)return {upperSea(p,d,sky,false),sky};
 }
 return {openAir(o,d),far};
}
}
