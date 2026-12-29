#pragma once
#include "valley.h"
namespace fieldwork{
void achene(V pos,F radius,F phase,F inclination,F angle){
 V p=cam.screen(pos);if(!inside(p,156)||p.z<.124f)return;
 F scale=cam.focal*radius/p.z;
 if(scale<1.56f){dot(p,scale,C(348,313,211),.8f,1);return;}
 V normal=V{inclination+.38f*sinf(T*3.9f+phase),.88f,angle+.42f*cosf(phase+T*2.33f)}.norm();
 V u=normal.cross(Z).norm(),v=normal.cross(u);
 V stem=pos-normal*(1.26f*radius);
 V joint=pos-normal*(.167f*radius);
 C silk(378,334,246),silver(522,487,387);
 twig(stem,joint,.017f*radius,.008f*radius,C(198,163,87),silk);
 twig(stem-normal*(.33f*radius),stem,.006f*radius,.058f*radius,C(81,48,25),C(123,81,34));
 Rng r{key(321,int(phase*2342))};
 int count=scale>4?62:24;
 for(int k=0;k<count;k++){
 F az=(k+.32f*r())*tau/count+phase+.38f*T;
 V d=u*cosf(az)+v*sinf(az);
 F h=.22f+.37f*r()+.143f*sinf(4*az+phase)+.09f*cosf(az+T*9);
 V a=joint+(d*(.81f+.24f*r())+normal*h)*radius;
 V b=mix(joint,a,.55f)+normal*(radius*.089f);
 F power=.51f+.59f*r();
 F thickness=clamp(scale*.0081f,.372f,.61f);
 stroke(cam.screen(joint),cam.screen(b),thickness,thickness,silk*.81f,silk*power,.76f);
 stroke(cam.screen(b),cam.screen(a),thickness,thickness*.84f,silk*power,silver*power,.86f);
 if(scale>8)dot(cam.screen(a),thickness*1.67f,silver,.72f);
 }
}
void flotilla(){
 Rng r{144883};
 for(int j=0;j<367;j++){
 F x=r()*28-14+.74f*T;
 F z=r()*22+1.43f;
 F y=earth(x,z)+.84f+.33f*r()+sq(r())*3.27f+.54f*ss(6,12,T);
 F phase=r()*33;
 F angle=r.s(),tilt=.28f+r()*.46f;
 F size=.007f+r()*.0078f;
 V pos={x+.64f*sinf(T*.91f+phase),y+.193f*sinf(T*1.77f+phase),z+.29f*cosf(phase+T)};
 achene(pos,size,phase,tilt,angle);
 }
 // Long-lived seeds cross the focal plane at selected beats. Each follows its own world trajectory.
 const F beats[][6]={
 {1.04f,1.43f,-.48f,.049f,.022f,.33f},{4.68f,1.42f,.17f,-.09f,.024f,-.14f},
 {5.75f,1.64f,-.19f,-.08f,.016f,.53f},{6.72f,1.63f,-.15f,.15f,.018f,.18f},
 {7.87f,1.21f,.24f,-.179f,.034f,.24f},{8.46f,2.36f,-.46f,-.156f,.018f,-.31f},
 {9.82f,1.69f,.46f,-.018f,.014f,.07f},{10.9f,1.27f,-.33f,-.157f,.029f,-.38f},
 {11.88f,.948f,.11f,-.135f,.032f,.06f},{12.39f,1.14f,.36f,-.069f,.016f,.41f},
 {12.96f,1.06f,-.21f,.018f,.017f,-.26f},{13.75f,.826f,.028f,-.053f,.032f,.115f}};
 for(auto &a:beats){
 F t=T-a[0],q=a[0]*17.38f;
 Camera ref=garden(a[0]);
 V start=ref.pos+(ref.fw+ref.rt*a[2]+ref.top*a[3])*a[1];
 V drift={t*(.86f+.16f*sinf(q))+.109f*sinf(4.25f*t),t*(.32f+.32f*ss(10.71f,13.5f,T))+.06f*sinf(4*t+q),.26f*t+.13f*sinf(2.68f*t)};
 achene(start+drift,a[4],q,.48f,a[5]);
 }
}
void atmosphere(){
 V light=cam.screen(cam.pos+sun*420);
 F shot=ss(.11f,1.22f,T);
 // Stratified light shafts attenuate against the actual surface depth.
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
 int n=y*W+x;
 F dx=(x-light.x)/cam.focal,dy=(y-light.y)/cam.focal;
 F dd=sq(dx)+sq(dy),z=field[n].z;
 F v=ss(-.041f,.19f,dy);
 F air=ss(1.16f,32,z),mist=air*ss(131,28,z);
 F dir=dx/(.105f+abs(dy));
 F beam=noise(dir*7.61f+.17f*T,.13f*T)+.48f*noise(dir*21.f,.18f*T);
 F shafts=ss(.54f,1.1f,beam)*v*air;
 C c=result[n];
 F mid=ss(.57f,4.32f,z)*ss(16,5.3f,z);
 F haze=(.34f+.49f*air+.18f*mid)*(.115f/(1+dd*7.4f)+.29f/(1+dd*23));
 haze+=mist*(.071f+(.081f+.042f*shafts)*expf(-sq(dx*2.f)));
 haze+=.034f*shafts*expf(-sq(dx*2.1f));
 F l=lum(c);
 c=mix(c,one*l,.174f);
 F shade=ss(118.f,11.f,l);
 c=mix(c,c*C(.72f,.79f,.81f)+C(4,5,12),shade);
 result[n]=mix(c,C(321,218,149),min(.72f,haze)*ss(250,145,l));
 result[n]+=C(74,49,19)*(.218f*expf(-sq(dx)*5.f)+.69f*expf(-dd*42.f))*ss(7,70,z);
 }}
}
