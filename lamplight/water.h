#pragma once
#include "field.h"
namespace water {
struct Bead{F x,y,r,birth,phase,vx=0,vy=0,alpha=0;};
struct Trace{F x,y,r,drag,angle;};
vector<Bead> frames[1000],arrivals;
vector<Trace> trails[1000];
// Surface tension holds small droplets at imperfections in the coating.
// Larger ones collect pinned beads on the way and leave a thinning film.
// This is the same deterministic event stream that drives the Foley.
void simulate(){
 if(!arrivals.empty())return;
 Rng a{485131};
 for(int i=0;i<128;i++){
  F t=17.87f*a()-1.42f;
  F x=a()*2010-60,y=856*a()-96,r=3.7f+24*powf(a(),3);
  if(t>9&&x>582&&x<1222&&y<539&&y>140)x+=674;
  if(r>10)x=clamp(x,7.f,W-17.f);
  arrivals.push_back({x,y,r,t,a()*60,113+72*a(),27+123*a()});
 }
 arrivals.push_back({367,58,34.2f,2.018f,9,255,51});
 arrivals.push_back({1420,148,25.3f,5.817f,17,314,90});
 for(int i=0;i<154;i++){
  F t=18.24f*a()-1.91f,x=a()*W,y=a()*H;
  if(t>9&&x>564&&x<1276&&y>108&&y<531)x+=625;
  arrivals.push_back({x,y,1.8f+4.8f*a(),t,68+76*a(),136+164*a(),74+148*a()});
 }
 vector<Bead> drops=arrivals;
 for(int i=-480;i<3960;i++){
  F t=i/240.f;F g=surge(t);
  F wind=1+.186f*cosf(t*1.86f)+1.72f*g;
  for(int j=0;j<(int)drops.size();j++){
   Bead& d=drops[j];F age=t-d.birth;
   if(age<0||d.r<1)continue;
   F area=ss(5.7f,28,d.r);
   F pin=noise(d.x*.0041f+d.phase,d.y*.011f+.371f*t);
   F creak=ss(.22f,.63f,pin+.13f*g);
   F fall=area*(.079f+1.24f*creak+.61f*g)+.026f*ss(2,12,d.r);
   F sidewind=wind*(.22f+.78f*creak);
   F targetX=2.6f*wind+fall*(47*sidewind+56*sinf(.023f*d.y+d.phase)+27*sinf(.054f*d.y+d.phase*3));
   F targetY=3.7f+fall*(179+38*noise(t*.41f,d.phase));
   F damping=.137f-.096f*area;
   d.vx+=damping*(targetX-d.vx);
   d.vy+=damping*(targetY-d.vy);
   d.alpha=ss(-.011f,.054f,age)*(.18f+.34f*ss(2,13,d.r)+.29f*area);
   d.x+=d.vx/240;d.y+=d.vy/240;
   if(d.y>H+164||d.x>W+163){d.r=0;continue;}
   // Merge using cap volume, with mass-weighted velocities.
   for(int k=0;k<j;k++){
    Bead& b=drops[k];if(b.r<1||t<b.birth)continue;
    if(sq(d.x-b.x)+sq(d.y-b.y)<sq((d.r+b.r)*.689f)){
     Bead *main=&d,*small=&b;
     if(d.r<b.r)swap(main,small);
     F mass=main->r*sq(main->r),minor=small->r*sq(small->r);
     F f=minor/(minor+mass);
     main->x=mix(main->x,small->x,f);main->y=mix(main->y,small->y,f);
     main->vx=mix(main->vx,small->vx,f)+11*f;
     main->vy=mix(main->vy,small->vy,f)+85*f;
     main->r=min(41.f,cbrtf(mass+minor));
     small->r=0;
     if(small==&d)break;
    }
   }
   if(i>=0&&(i%2==0)&&d.r>8.5f&&age>.016f){
    F speed=sqrtf(sq(d.vx)+sq(d.vy));
    if(speed>21){
     F slip=ss(20.f,238.f,speed);
     F w=d.r*(.229f+.187f*slip+.121f*noise(d.y*.055f,d.phase));
     trails[i/4].push_back({d.x,d.y,w,slip,d.phase});
    }
   }
  }
  if(i>=0&&i%4==0){
   for(const auto &d:drops)if(d.r>1&&t>=d.birth)frames[i/4].push_back(d);
  }
 }
}

// Integrate the light from each drop over the shutter interval. A broad
// out-of-focus ray and its core use the same line-of-sight occlusion.
inline void exposure(V a,V b,F sigma,F energy,C light,F glint=.5f){
 if(energy<.0026f||min(a.z,b.z)<.068f)return;
 bool vertical=abs(b.y-a.y)>abs(b.x-a.x);
 if(vertical){swap(a.x,a.y);swap(b.x,b.y);}
 if(b.x<a.x){swap(a,b);glint=1-glint;}
 int w=vertical?H:W,h=vertical?W:H;
 if(a.x>w+4*sigma||b.x< -4*sigma||min(a.y,b.y)>h+4*sigma||max(a.y,b.y)<-4*sigma)return;
 F len=b.x-a.x,inv=1/max(.015f,len);
 F dx=(b.y-a.y)*inv,foreshort=sqrtf(1+dx*dx);
 F spread=(sigma*1.728f+.54f)*foreshort;
 F sharp=1/(spread*spread);
 F padding=spread*.68f,tail=1.f/(len*.155f+padding+.51f);
 F center=sat(sigma*1.86f);
 F highlight=.12f+.44f*glint;
 int i0=max(0,int(a.x-padding)),i1=min(w-1,int(b.x+padding));
 for(int i=i0;i<=i1;i++){
  F u=i-a.x,t=sat(u*inv);
  F y=mix(a.y,b.y,t);
  F z=mix(a.z,b.z,t);
  F f=sat((min(u,len-u)+padding)*tail);
  F variation=.62f+.44f*t+highlight*sat(1-sq((t-glint)*5.f));
  F q=energy*center*f*(1.692f-.692f*f)*variation;
  int a0=max(0,int(y-spread)),a1=min(h-1,int(y+spread));
  for(int j=a0;j<=a1;j++){
   int n=vertical?i*W+j:j*W+i;
   if(z>field[n].z)continue;
   F d=sq(j-y)*sharp;
   F l=sat(1-d);
   F weight=q*l*l*(1-.51f*d);
   over(result[n],light,min(.935f,weight));
  }
 }
}

void contacts(F t,F gust,F wind){
 for(const auto &impact:rush::spray){
  Rng q{impact.id+69534};
  F age=impact.age;
  F xVel=wind*.178f;
  V start=impact.origin-impact.velocity*(.56f*age);
  V hit=cam.screen(start);
  if(age<.029f&&hit.z>.27f){
   dot(hit,clamp(3.5f/hit.z,.67f,5.7f),C(251,261,255),.46f*ss(.029f,.0f,age),2);
  }
  for(int i=0;i<4;i++){
   F size=q(),e=q(),a=q.s(),b=q.s();
   V vel=V{.38f+1.27f*a,.44f+1.63f*e,.98f*b-.18f};
   V position=start+vel*age+V{xVel,-4.905f,0}*(age*age);
   V p=cam.screen(position);
   if(!inside(p,36.f)||p.z<.17f)continue;
   F alpha=.72f*ss(.223f,.074f,age)*ss(6.26f,.5f,p.z)*ss(.21f,.746f,p.z);
   alpha*=ss(.41f,1.11f,position.y)*(.34f+.66f*size);
   if(alpha<.04f)continue;
   V next=cam.screen(position+(vel+V{2*xVel,-9.81f,0}*age)*.0057f);
   F radius=min(4.66f,.34f+1.04f*size/p.z);
   if(sq(next.x-p.x)+sq(next.y-p.y)<1.6f)dot(p,radius*1.66f,C(229,244,248),alpha,2);
   else exposure(p,next,radius*.72f,alpha*.69f,C(217,238,240),.66f);
  }
 }
}
void downpour(F t,F advect,F gust){
 // Advect in world space. Each size class has its own terminal speed,
 // crosswind response and low-frequency eddy. Lens motion is included.
 F wind=(sweep(t+.005f)-sweep(t-.005f))*100;
 F focus=mix(2.06f,18.1f,ss(8.56f,11.41f,t));
 Rng r{49627};
 for(int i=0;i<161800;i++){
  F a=r(),b=r(),c=r(),size=r(),phase=r(),y0=r();
  F turn=phase*tau+t*(1.65f+1.23f*c);
  F strength=.952f+.67f*phase+.32f*c-.461f*size;
  F elev=5.41f+3.74f*size+1.44f*c;
  F z=wrap(a*22-.419f*advect-.576f*c*t-cam.pos.z+2.2f,22)+cam.pos.z-2.2f;
  F x=wrap(b*32+advect*strength+c*2.79f-cam.pos.x+16,32)+cam.pos.x-16;
  F y=wrap(y0*12.4f-elev*t,12.4f);
  if(y<.42f||y>10.6f)continue;
  V eddy={.296f*sinf(turn),.137f*cosf(turn),.16f*sinf(turn*1.23f)};
  V p=V{x,y,z}+eddy;
  V s=cam.screen(p);
  if(s.z<.153f||!inside(s,386))continue;
  F down=1.65f+1.23f*c;
  V velocity={wind*strength+.296f*down*cosf(turn),-elev-.137f*down*sinf(turn),
             -wind*.419f-.576f*c+.1968f*down*cosf(turn*1.23f)};
  F shutter=.0084f+.0057f*size;
  V future=cam.screen(p+velocity*shutter);
  V cameraMotion=nextCam.screen(p)-s;
  V end=future+cameraMotion*(60*shutter);
  V mid=(end+s)*.5f;
  V start=s-(mid-s);
  F lens=abs(1/s.z-1/focus);
  F radius=min(11.7f,.148f+(.194f+.814f*sq(size))/s.z+.719f*lens);
  F opacity=(.063f+.271f*sq(size))*(1+.062f*gust)*ss(.46f,1.149f,y);
  opacity*=ss(.19f,.69f,s.z)*ss(12.8f,1.93f,s.z)/sqrtf(1+.32f*lens*lens);
  if(opacity<.006f)continue;
  C color=C(221,239,241)*(.92f+.146f*b);
  if(s.z<2.65f)exposure(start,mid,radius*2.5f,opacity*.218f*ss(2.65f,.64f,s.z),color,phase);
  exposure(start,mid,radius,opacity,color,phase);
 }
 contacts(t,gust,wind);
}


#include "rainwet.h"
}
