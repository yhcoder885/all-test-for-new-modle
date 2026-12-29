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
 return mix(C(.021f,.078f,.103f),C(.036f,.17f,.237f),h);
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
inline C dryRay(V o,V d,F footprint,bool cheap,F *depth=nullptr);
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
 F wave=swell::lens(o,h.dist*spread/(.38f+.64f*abs(dot(n,d))));
 F foc=clamp(wave,0.f,5.f);
 F caust=1+(foc-1)*(.169f+.123f*ss(1.2f,-.2f,o.y));
 
 F f=tail(1-sat(-dot(d,n)));
 C dif=irr.amb*(.68f+.32f*caust*ss(4,.33f,o.y)+.32f*ss(.33f,4,o.y));
 C beam=sunlight(o);
 if(h0>0)dif*=1.f-h0*(.143f+.183f*ss(3.21f,16.f,abs(o.x)));
 dif+=beam*(sun*caust);
 if(underwater){
  dif*=C(.485f,.539f,.588f)*(.766f+.211f*foc)*mix(.72f,1.f,h0);
 }
 if(m.type==K::paper){
  dif+=C( .31f,.262f,.178f)*(.77f+.29f*n.y)+vapor*(.21f*h0);
  dif+=C(1,.34f,.068f)*((.274f+.39f*h0)*sat(-dot(n,beamDir)));
  V a=ship.local(o);
  dif*=.814f+.421f*ss(.02f,.091f,a.y);
  dif+=C(.302f,.117f,.031f)*ss(-.078f,.087f,a.x);
 }
 F reflect=col.spec+(1-col.spec)*f;
 C spec=irr.amb*(.4f+.14f*n.y);
 F k=sq(col.rough);
 F sunAlignment=1-sat(dot(r,beamDir));
 F lobe=sq(k/(sq(k)+.008f+sunAlignment*2));
 spec+=beam*(lobe*.23f*visibility);
 spec+=lampsGloss(o,n,r,col.rough);
 if(!cheap&&!underwater&&h.dist<12.8f&&col.rough<.47f&&m.type!=K::chrome){
  F amp=.54f*ss(.47f,.234f,col.rough)*ss(12.8f,6.f,h.dist);
  if(amp>.012f){
   V origin=o+h.gn*.00084f;
   if(r.y<0&&origin.y>0){
    F y=-origin.y/r.y;
    C k=waterTint*.3f;
    Hit candidate;
    if(rt::trace(origin,r,candidate,y)){
     k=surfaceShade(candidate,r,spread*5.2f,true);
    }else if(y<17.f){
     V a=origin+r*y;
     V b=swell::lower(a,false);
     V v=reflection(r,norm({-b.x,1,-b.z}));
     k=mix(k,dryRay(a+Y*.002f,v,.035f,true),.04f+.782f*tail(1+r.y));
    }
    spec+=clip(k,0.f,1.31f)*amp;
   }else if(dot(r,h.gn)>0)spec+=clip(dryRay(origin,r,.024f,true),0.f,2.2f)*amp;
  }
 }
 if(m.type==K::chrome||m.type==K::brass||m.type==K::bronze)spec*=col.color;
 return col.color*dif*(1-.88f*reflect)+spec*reflect;
}
inline C upperSea(V p,V d,F len,bool cheap){
 V wave=swell::upper(p)*(.358f+.618f*ss(19,43,len));
 if(t>32.71f&&t<45&&p.z>19.f&&p.z<62.f){
  // Pressure displaces the water in front of the head. The wake is
  // evaluated in the swimming frame, then refracted in world space.
  V q=p-migration::center;
  F x=dot(q,migration::front),z=dot(q,migration::lateral);
  F lateral=ss(5.87f,1.f,abs(z));
  F bow=(x-6.58f)+.18f*sq(z);
  F wake=ss(4.36f,-3.91f,x)*ss(-21.7f,-13.f,x);
  F side=abs(z)-1.521f+.174f*x;
  F gain=ss(32.71f,34.74f,t)*ss(44.96f,44.21f,t);
  F motion=bell(.493f*bow)*lateral;
  wave.x+=gain*(.0164f*sinf(2.471f*bow)*motion+.0137f*bell(side*.816f)*sinf(4.76f*side)*wake);
  wave.z+=gain*(.012f*side*motion+.0165f*bell(side*.937f)*sinf(4.76f*side)*wake*copysignf(1.f,z));
 }
 V n=norm({wave.x,-1,wave.z});
 V q=refract(d,n,.75188f);
 F spec=sat(dot(q,beamDir));
 F ripple=noise(p.x*.27f+t*.36f,p.z*.21f-t*.24f);
 F fleck=ss(.58f,.994f,spec);
 F pool=.63f*noise(3*q.x+p.x*.08f+11,3*q.z+p.z*.09f-t*.024f)+.371f*ripple;
 F optical=sat(-dot(d,n));
 // Refracted bands travel past one another at different optical depths.
 V a=q-beamDir*.949f;
 V v=p+a*10.62f;
 F pillars=.65f*noise(v.x*.31f+t*.035f,v.z*.412f-t*.071f)+.35f*noise(v.x*.832f-t*.049f,v.z*.74f);
 F curl=.61f*swell::lens(p+a*6.43f,.038f)+.39f*swell::lens(p+a*14.51f,.047f);
 F focus=ss(.25f,.82f,pillars+.083f*curl);
 F broad=sat(.55f+.68f*wave.x+.39f*wave.z);
 F well=ss(.249f,.921f,sq(q.y));
 C c=mix(C(.018f,.054f,.102f),C(.127f,.492f,.731f),well);
 F scattering=swell::lens(p+q*4.1f);
 c*=.354f+.819f*pool+.26f*broad+.085f*min(scattering,3.47f);
 c+=C(.287f,.72f,.837f)*sq(fleck);
 c+=C(4.69f,5.43f,4.86f)*(sq(bell((1-spec)*83))+.171f*bell((1-spec)*19));
 c*=.58f+.49f*focus+.097f*clamp(curl,.166f,2.f);
 c+=C(.25f,.313f,.224f)*tail(sat(dot(q,beamDir)))*ss(.61f,1.f,pool);
 F backscatter=1.f;
 if(t>=28.8f&&t<45&&p.z>20&&p.z<60&&abs(p.x)<23){
  Hit h;
  if(rt::trace(p+q*.015f,q,h,17.f)&&h.dyn){
   C body=migration::animal(h,q,optical);
   backscatter=(h.tri->mat.type==K::whale||h.tri->mat.type==K::fin)?.299f:1.f;
   V tr=exponent(C(-.224f,-.075f,-.069f)*h.dist);
   C deep=C(.011f,.065f,.12f)+C(.074f,.124f,.181f)*(.71f*sq(fleck)+.29f*pool);
   c=tr*body+(white-tr)*deep;
   c*=.749f+.178f*focus+.138f*broad;
   c+=C(.018f,.058f,.073f)*min(1.71f,scattering)*sq(focus)*(.34f*backscatter);
   F edge=1-sat(-dot(q,h.n));
   F light=ss(.57f,.92f,focus)*.74f+.31f*ss(.41f,.91f,pool);
   c+=C(.041f,.128f,.142f)*(sq(edge)*light*(.74f+.19f*spec));
  }
 }
 F fresnel=.021f+.979f*tail(1-optical);
 c=mix(c,C(.046f,.151f,.162f),fresnel);
 c+=C(.037f,.076f,.101f)*(.234f+.475f*sq(fleck))*max(0.f,curl-.54f)*backscatter;
 return mix(c,C(.023f,.085f,.102f),ss(43,77,len));
}
inline C dryRay(V o,V d,F footprint,bool cheap,F *depth){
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
struct Sample{C c;F depth;V normal=V{};int layer=0;};
inline C bead(V o,V d,V n,F angular,F size){
 V r=reflection(d,n);
 V through=refract(d,n,.476f);
 auto background=[&](V v){
  if(v.y<-.002f){
   F len=-o.y/v.y;
   if(len>0){
    V q=o+v*len;
    V w=swell::lower(q,false);
    V bounced=reflection(v,norm({-w.x,1,-w.z}));
    F m=.033f+.95f*tail(1+v.y);
    return mix(waterTint*.27f,dryRay(q+.001f*Y,bounced,.0024f,true),m);
   }
  }
  return dryRay(o+v*size,v,angular,true);
 };
 C c=mix(background(through),background(r),.034f+.964f*tail(1-sat(-dot(d,n))));
 F rim=ss(.45f,.012f,-dot(d,n));
 return c+lampsGloss(o,n,r,.112f)*.72f+vapor*(.24f*rim+4.87f*bell((1-dot(r,beamDir))/.027f)+.79f*bell((1-dot(r,-beamDir))/.031f));
}
inline Sample shade(V o,V d,F angular){
 F ground=d.y<-.0001f?-o.y/d.y:far,sky=d.y>.0001f?(overhead-o.y)/d.y:far;
 F limit=min(ground,sky);
 Hit h;
 if(rt::trace(o,d,h,min(limit+.195f,far)))limit=min(h.dist,limit);else h.dist=far;
 if(ground<far&&ground<=h.dist+.144f){
  V p=o+d*ground;
  V w=adhesion(p,swell::lower(p,ground<9));
  F adjust=clamp(w.y/min(d.y,-.085f),-.23f,.23f);
  F dist=ground+adjust;
  p=o+d*dist;
  if(dist<h.dist){
   V wave=adhesion(p,swell::lower(p,ground<9));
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
    C dry=surfaceShade(h,through,angular*(1.53f+.77f*dist),true,true);
    below=dry*k+waterTint*(white-k)*(.288f+.338f*hall(p.z));
   }
   C color=mix(below,reflectionColor,fresnel);
   F edge=hull(p);
   if(edge<.17f)color*=.456f+.544f*ss(-.012f,.086f,edge);
   return {color,dist,Y,2};
  }
 }
 if(h.dist<far){
  if(h.tri->mat.type==K::drop)return {bead(h.p,d,h.n,angular,t>29?.104f:.012f),h.dist,h.n,4};
  C c=surfaceShade(h,d,angular,false);
  F metallic=h.tri->mat.type==K::chrome?.76f:0;
  if(metallic>0){
   V r=reflection(d,h.n);
   c=mix(c,dryRay(h.p+h.n*.001f,r,angular*2,true),metallic);
  }
  return {c,h.dist,h.n,h.dyn?3:1};
 }
 if(sky>0&&sky<far){
  V p=o+d*sky;
  if(p.z>12.05f)return {upperSea(p,d,sky,false),sky};
 }
 return {openAir(o,d),far};
}
}
