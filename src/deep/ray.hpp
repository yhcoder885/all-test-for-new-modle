#pragma once
#include "medium.hpp"
static v materials(v p,v d,const Hit&h,bool wet,bool secondary){
 Mat m=coast->m[h.idx];
 auto a=coast->attributes(h);v n=a.n;
 if(len2(n)<.33f)n=unit(h.ng);
 if(dot(n,d)>0)n=-n;
 v base=m.albedo;float s=m.seed;
 float w=wet?1.f:step(.9f,.03f,p.y);
 float gain=a.var,rough=.47f,spec=.027f;v emit(0);
 switch(m.kind){
  case GLOW: {
   float l=sn(8.f*p.x,2.f*p.y)+.67f*sn(p.x*27.f,p.y*.7f);
   float edge=1.0f-min(1.0f,.24f*len2((p-bulblight)*v(1,.94f,1)));
   return m.albedo*(.71f+.17f*l+.35f*edge)+v(1.77f,.76f,.28f)*bell(3.f*len(p-bulblight+X*.43f));
  }
  case GLASS:spec=.164f;rough=.078f;break;
  case STONE:case APRON:{
   float k=.21f*s;
   float f=fb(p*.115f+k,5),u=p.x-.67f*p.z;
   float mineral=fb(u*.241f+f*.14f,p.y*.11f+.71f*f,4);
   float run=no(u*.82f+f*.77f,p.y*.032f+k);
   float shelf=sn(p.y*.49f+f*1.2f,u*.047f);
   float seams=step(.946f,.986f,frac(p.y*.1484f+.126f*mineral+f*.31f+.042f*sn(p*1.17f)));
   float veins=step(.69f,1.13f,.72f*shelf+.6f*mineral-.5f*f);
   base=base*(.89f+.44f*f+.44f*mineral+.29f*shelf-.31f*run+.135f*sn(p*.72f));
   if(wet){
    float q=sn(p*3.75f+s);
    base=base*(1.13f+.517f*q+.306f*sn(p*30.1f))+.019f;
    n=unit(n+.104f*v(q,.43f*sn(p*16.f),sn(p*8.f)));
    rough=.522f;spec=.014f;
    break;
   }
   base=ler(base,base*.36f,seams);base*=.68f+1.03f*ridges(p*.267f,4);
   base+=v(.068f,.057f,.028f)*veins;
   float damp=step(-.41f,.64f,mineral-run*.56f+2.1f*w);
   spec+=.057f*damp;rough-=.28f*damp;
   n=unit(n+v(f-.6f*mineral,-run*.48f+.16f*shelf,.18f*sn(p*.497f))*.4f);
   break;
  }
  case BARK:case PLANK:case STUMP:{
   float u=p.x+p.z*.62f+.008f*sn(p*11),z=p.y;
   if(m.kind==PLANK){u=p.z+p.y*.62f+.009f*sn(p*8);z=p.x;}
   float deep=fb(v(u*29+s,z*6.7f,p.z*12.f),4);
   float mottle=fb(p*3.76f+s,4);
   float g=sn(97*u+.62f*deep,z*16.3f+u*1.4f);
   float old=step(-1.9f,-.79f,-p.y-.21f*mottle);
   float barn=step(.19f,.64f,mottle+.39f*g+.12f*old);
   float salt=step(.07f,.22f,.56f-p.y+.23f*mottle)*step(-3.2f,-.4f,p.y+.15f*deep);
   base*=.72f+.54f*deep+.44f*mottle+.36f*g;
   base=ler(base,v(.046f,.079f,.038f),barn*.61f);
   base+=v(.28f,.261f,.179f)*barn*salt*(.51f+.5f*g);
   if(wet){float k=sn(p*86.f);base*=.56f+.45f*k;base+=v(.068f,.097f,.053f)*barn*sat(.227f+.39f*g+.33f*k);}
   n=unit(n+v(deep,mottle,g)*.21f);rough=.37f-.06f*w;spec=wet?.011f:.039f;break;
  }
  case ROOF:case HULL:case FRAME:{
   float fine=sn(p*8.f+s),weather=fb(p*1.79f,4);
   float grout=step(.91f,.962f,frac(p.y*4.89f));
   base*=.97f+.23f*fine+.36f*weather-.34f*grout;
   emit+=v(.194f,.071f,.024f)*expf(-.76f*len2(p-bulblight));
   if(m.kind==ROOF)spec=.054f,rough=.23f;
   break;
  }
  case SILT:base*=.86f+.58f*fb(p*1.97f,5)+.23f*sn(p*47);break;
  // Wet cable is dark insulation. Keep its horizon glint broad enough
  // that a distant six-sided strand does not make a chain of bright dots.
  case LINE:base*=.69f+.16f*sn(p*17);rough=.39f;spec=.018f;break;
  case IRON:case NAIL:base*=.66f+.26f*sn(p*46);rough=.211f;spec=.142f;break;
  case ICE:rough=.17f;spec=.203f;break;
  case NEEDLES:gain*=.8f+.36f*sn(p*2.91f);spec=.009f;rough=.75f;break;
  case MOSS:{
   base*=.77f+.46f*fb(p*1.51f,3)+.29f*sn(p*8.34f);
   spec=.024f;rough=.6f;break;
  }
 }
 base=positive(base)*gain*(1.f-.18f*w);
 // Local occlusion is biased towards the overhead aperture of the vault.
 v sunDir=wet?SEA_SUN:surfaceSun;
 float grazing=sat(dot(n,-d)),ndotl=sat(dot(n,sunDir));
 float ndoth=sat(dot(n,unit(sunDir-d))),blend=.032f+.968f*fifth(1.f-grazing);
 float delta=max(.001f,h.t*.000067f);
 v pp=p+n*delta;
 float occ=1.f;
 if(!secondary&&m.kind!=LINE){
  v axis1=unit(n+Y*.61f+v(.79f,0,.46f)),axis2=unit(n+Y*.66f+v(-.48f,0,-.71f));
  occ-=coast->dark(pp,axis1,2.9f,delta)*.246f;
  occ-=coast->dark(pp,axis2,3.83f,delta)*.286f;
 }
 bool blocked=(ndotl<.003f||coast->dark(pp,sunDir,wet?-p.y/sunDir.y:298.f,delta));
 float lambert=.27f+.54f*sat(n.y*.62f+.58f)+.19f*sat(.59f*n.z+.56f);
 float aa=sq(sq(rough)),u=sq(ndoth)*(aa-1)+1.0f;
 float brdf=aa/(u*u+.00017f);
 float specSun=spec*brdf*.34f;
 if(wet){
  float k=rippleLight(p,T)*(.72f+.53f*sn(p*.674f-Z*(.38f*T)));
  float dim=expf(.276f*min(-.1f,p.y));
  v incident=v(.688f,1.35f,1.26f)*(2.47f*dim*k);
  float visibility=blocked?0.f:1.f;
  if(!secondary&&ndotl>.025f&&(m.kind==SILT||m.kind==STONE||m.kind==MOSS)){
   float lim=-p.y/sunDir.y;
   visibility=visibility*.282f+.359f*(!coast->dark(pp,sunDir+v(-.089f,.027f,.123f),lim,delta))
             +.359f*(!coast->dark(pp,sunDir+v(.093f,.01f,-.07f),lim,delta));
   visibility=.078f+.819f*visibility;
  }
  v direct=incident*((base*1.29f+specSun)*ndotl*visibility);
  v ambient=v(.161f,.43f,.481f)*base*(dim*occ*(.68f+1.19f*lambert));
  return direct+ambient+v(.11f,.348f,.36f)*((.71f+n.y*.46f)*spec*dim*occ)*(.16f+.74f*blend);
 }
 float al=step(0,34,p.y);
 float bright=step(-125,135,p.z)*.5f+.5f;
 float endlight=step(155,258,p.z);
 float flank=step(30,7,abs(p.x-11));
 float open=step(45,130,len(p.x,p.z))*.6f+.4f;
 float hot=blocked?0.f:2.17f*(1+1.7f*endlight);
 float rim=powf(sat(1-grazing),3)*sat(n.y+.72f);
 v bounce=v(.108f,.156f,.187f)*(.486f+.47f*open+.41f*al+.42f*endlight)*(.72f+.27f*bright);
 if(m.kind==HULL||m.kind==FRAME)bounce+=v(.24f,.243f,.211f);
 v reflected=v(.198f,.288f,.296f)*occ*spec*(.187f+.66f*blend)*(.8f+.7f*rim);
 v c=base*(bounce*lambert*occ)+reflected+emit;
 c+=v(1.f,.791f,.533f)*(base*ndotl+specSun*ndotl)*hot;
 c+=v(.28f,.312f,.232f)*((.1f+.9f*al)*rim*spec*flank);
 return c;
}
inline v skyDown(v o,v d,bool water,float farHit,float&depth,bool unattenuated=false){
 Hit h;
 if(coast->trace(o,d,farHit,h,.003f)){
  depth=h.t;
  v a=materials(o+d*h.t,d,h,water,true);
  if(unattenuated)return a;
  if(water)return attenuate(a,o,d,h.t,true);
  float tr=expf(-.0041f*h.t);
  return a*tr+v(.084f,.138f,.152f)*(1.f-tr);
 }
 depth=farHit;
 if(water)return seaHaze(d,-o.y);
 return raySky(d);
}
inline v waveColor(v p,v d,float dist,bool wet,float pixel){
 float stretch=ler(1.f,4.37f,step(.18f,.009f,abs(d.y)));
 v n=choppiness(T,p.x,p.z,stretch*pixel);
 if(wet)n=-n;
 float f=dot(n,d);
 if(f>-.003f)n=unit(n-d*(f+.005f));
 v r=reflect(d,n);
 v t=refract(d,n,wet?1.334f:1.f/1.334f);
 float cosi=sat(-dot(n,d));
 float transmits=dot(t,t);
 float depth;
 if(wet){
  float k=sat(dot(d,SEA_SUN));
  float det=sat(t.y);
  float refraction=transmits>.1f?1-.021f-.979f*fifth(1.f-det):0;
  float aerial=.13f+.87f*step(.0f,.67f,t.y);
  float a=0;
  v above(0);
  if(transmits>.1f){
   if(shot>=2)above=skyDown(p+t*.003f,t,false,366.f,a);
   else above=ler(v(.181f,.29f,.292f),v(.759f,.911f,.963f),.87f*no(2*t.x+t.z,4*t.y)+.37f*t.y);
   above=ler(above*.74f,v(.487f,.742f,.887f),.51f*step(.14f,.97f,t.y));
   float k2=sat(dot(t,unit(v(-.05f,.23f,.94f))));
   above+=v(.675f,.832f,.851f)*(.96f*powf(k2,12)+5.76f*powf(k2,313));
   above*=v(.523f,.813f,.846f)*(.44f+.41f*aerial);
  }
  v below=skyDown(p+r*.01f,r,true,17.f,depth);
  v result=ler(below,above,refraction);
  float boiling=step(3.3f,0.f,T)*step(-.81f,.61f,fb(p*.79f-X*T,4)+.22f*sn(p*4.8f));
  return ler(result,v(.48f,.71f,.733f),boiling*.63f);
 }
 v c=skyDown(p+r*.015f,r,false,442.f,depth);
 if(depth>176.f)c=c/(1.f+c*.66f);
 float fres=.02052f+.97948f*fifth(1.f-cosi);
 float m=fb(p.x*.27f+T*.21f,p.z*.32f,3);
 v lake=v(.009f,.027f,.038f)*(.92f+.377f*m+.64f*step(31,107,p.z));
 float rough=step(14,113,depth)*(.369f+.49f*step(8,29,dist))*step(0,3,dist);
 c=ler(c,v(.06f,.126f,.126f),rough*.67f);
 v a=bulblight-p;
 if(a.z>0){
  float lobe=dot(unit(a),r);float lod=step(4,28,dist);
  float glint=expf((lobe-1)*(1423+972*lod));
  c+=v(.643f,.297f,.104f)*(glint*sat((p.z-2)/50)*.38f);
 }
 return ler(lake,c,fres)*(.67f+.32f*step(21,112,p.z));
}
// Cloud water condenses along the crown of the rock and falls downwind.
// Ray / finite slab intersections preserve parallax; the advancing spray
// turns white from back-lighting as it reaches open sky.
inline v spilling(v col,v o,v d,float distance){
 if(d.z<.18f||distance<94)return col;
 float inv=1.f/d.z;
 for(int j=0;j<2;j++){
  float plane=177.f-33.f*j;
  float far=(plane-o.z)*inv;
  if(distance<far)continue;
  v p=o+d*far;
  float y=p.y;
  float slide=1.04f+.043f*y-.66f*sn(y*.039f,T*.16f);
  float x=p.x+slide+.13f*j*y;
  float locus=bell((x+19.f-3.94f*j)/10.7f)+.47f*bell((x-7.6f)/3.2f)+.83f*bell((x-63.f+j*13.f)/6.9f);
  if(locus<.005f||y>81.f||y<-1.14f)continue;
  float edge=step(0.f,6.8f,distance-far);
  float cloud=sn(.245f*x+.17f*j,.093f*y+T*.49f);
  float shear=x+.38f*cloud+.11f*sn(.47f*x,.224f*y+.34f*T);
  float rope=.54f*sn(.81f*shear,.027f*y+T*.25f)+.42f*sn(2.3f*shear,.087f*y+T*.63f)
             +.16f*sn(7.8f*shear,.43f*y+T*2.4f);
  float bed=step(-1.f,3.6f,y)*(.34f+.66f*step(3.f,44.f,y));
  float den=.32f*step(.04f,.68f,rope+.14f*cloud+.108f)+.028f+.023f*cloud;
  den*=.51f+.49f*step(-.35f,.22f,sn(x*.115f,j*23.1f));
  float foam=.15f*step(15.f,0.f,y)*(.39f+.58f*step(-.65f,.39f,cloud));
  float fall=sqrtf(max(.1f,84.f-y))*.43f;
  float lace=sn(1.74f*shear,fall*8.57f-7.5f*T)+.7f*sn(shear*.34f,fall*4.6f-3.86f*T);
  float breakUp=step(-1.12f,.661f,lace+.45f*cloud);
  float fringe=step(81,72,y+sn(.14f*x,.021f*y)*4.f);
  float opacity=step(-1.f,0.f,y)*fringe*edge*locus*(den*bed*(.206f+.58f*breakUp)+foam);
  v base=ler(v(.11f,.184f,.224f),v(.98f,.836f,.654f),step(3,72,y)*(.86f+.12f*cloud));
  col=ler(col,base,opacity);
 }
 return col;
}
static void sceneRay(float px,float py,v &col,float &depth) {
 v o=cam.eye,d=cam.dir(px,py);
 float hitLength=underwater?32.f:580.f;
 float plane=(underwater?d.y:-d.y)>.0001f?(-o.y/d.y):1e5f;
 float surf=plane<hitLength*1.33f?waterToSurface(o,d,plane):1e5f;
 bool hasSurf=surf<hitLength;
 if(hasSurf)hitLength=max(.009f,surf);
 Hit h;
 if(coast->trace(o,d,hitLength,h)){
  depth=h.t;v p=o+d*depth;col=materials(p,d,h,underwater,false);
 }else if(hasSurf){
  depth=hitLength;v p=o+d*hitLength;
  col=waveColor(p,d,depth,underwater,depth/cam.lens);
 }else{
  depth=hitLength;col=underwater?v(0):raySky(d);
 }
 VolSample a=atFog(px,py,depth);
 if(underwater){
  v k=col*a.haze+a.illum;
  k+=seaHaze(d,-o.y)*(.22f*step(6,21,depth));
  col=ler(k,a.illum+seaHaze(d,-o.y)*.22f,step(18.f,31.3f,depth));
 }else{
  col=spilling(col*a.haze+a.illum,o,d,depth);
 }
}

