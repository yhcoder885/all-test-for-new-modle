#pragma once
#include "spindrift.h"

namespace flurry {
// Finite shutter convolution for an airborne grain. Work in principal-axis
// coordinates for soft, continuously antialiased tails, even for subpixels.
inline void trace(V p,V travel,F width,C light,F opacity) {
    F x=travel.x,y=travel.y;
    bool swapAxis=abs(y)>abs(x);
    if(swapAxis){swap(p.x,p.y);swap(x,y);}
    int w=swapAxis?H:W,h=swapAxis?W:H;
    F length=sqrtf(x*x+y*y+.000001f);
    F cx=x/length,cy=y/length;
    if(length<.03f){cx=1;cy=0;}
    F minor=.67f+1.61f*width;
    F major=minor+.627f*length;
    F extent=abs(x)*.63f+minor;
    F slope=(cx==0.f)?0.f:cy/cx;
    F energy=min(1.f,width*1.66f)*(.50f+.55f*sqrtf(min(1.f,minor*2.f/major)));
    F alpha=opacity*energy;
    if(alpha<.009f)return;
    F ia=1/major,ib=1/minor;
    int lo=max(0,int(p.x-extent)),hi=min(w-1,int(p.x+extent));
    for(int u=lo;u<=hi;u++) {
        F du=u-p.x;
        F middle=p.y+du*slope;
        int bottom=max(0,int(middle-minor*1.42f)),top=min(h-1,int(middle+minor*1.42f));
        for(int v=bottom;v<=top;v++){
            F dv=v-p.y;
            F a=(cx*du+cy*dv)*ia,b=(cy*du-cx*dv)*ib;
            F shape=1-sq(b)-sq(sq(a));
            if(shape<=0)continue;
            int n=swapAxis?u*W+v:v*W+u;
            if(p.z>field[n].z)continue;
            F k=shape*(.27f+.73f*shape);
            over(result[n],light,alpha*k);
        }
    }
}

inline V velocity(V p,V world,V dir,F shutter) {
    // Local perspective differential includes the camera's angular motion.
    V motion=nextCam.screen(world)-p;
    F dz=dir.dot(cam.fw),wide=cam.focal/p.z;
    F ax=wide*dir.dot(cam.rt)+(W*.5f-p.x)*dz/p.z;
    F ay=-wide*dir.dot(cam.top)+(H*.5f-p.y)*dz/p.z;
    return (V{ax,ay,0}+motion*60)*shutter;
}

// Loose crystals stream down the slope and hop over the compacted trail.
// Their lift depends on the same moving turbulence field as the powder sheet.
void saltation(F t,F s,F gust,F speed) {
    Rng r{627905};
    for(int i=0;i<166000;i++) {
        F a=r(),b=r(),c=r(),d=r(),e=r(),f=r(),w=r();
        F slip=.098f+.36f*e;
        F z=wrap(7.63f*a-s*slip-cam.pos.z+.52f,7.63f)+cam.pos.z-.52f;
        F x=wrap(11.7f*b+s*slip*(.137f+.26f*f)-cam.pos.x+5.85f,11.7f)+cam.pos.x-5.85f;
        if(abs(x-cam.pos.x)>1.64f+1.08f*(z-cam.pos.z))continue;
        F bed=crust::at(x,z);
        F phase=t*(5.47f+6.3f*a)+74.1f*c;
        F lift=(.017f+(.229f+.259f*gust)*sq(sq(w)))*(.67f+.32f*sinf(phase));
        V world={x,bed+lift,z};
        V p=cam.screen(world);
        if(!inside(p,21.f)||p.z<.23f||p.z>6.8f)continue;
        F tx=speed*slip*(.137f+.26f*f);
        F tz=-speed*slip;
        F ty=(crust::at(x+tx*.015f,z+tz*.015f)-bed)/.015f;
        V travel=velocity(p,world,{tx,ty,tz},.00547f);
        F powder=plume({2.18f*(x+z*.261f-.0084f*s),2.74f*(bed-z*.142f-.011f*s),(z+s*.491f)*1.13f});
        F depth=suspension::air(p.x,p.y,p.z);
        F alpha=(.21f+.56f*d)*(.11f+.89f*depth)*(.19f+.85f*ss(.32f,.81f,powder));
        F width=.32f+(.186f+.72f*sq(d))/p.z;
        C light=c>.051f?C(253,257,262):C(132,148,163);
        trace(p,travel,width,light,alpha);
    }
}

void surge(F t,F s,F gust,F speed,F focus) {
    Rng r{125764};
    F swirl=.136f*sinf(3.29f*t)+.103f*cosf(5.147f*t);
    F side=.44744f*cosf(3.29f*t)-.53014f*sinf(5.147f*t);
    F drop=-.11f*sinf(4.32f*t)+.187f*sinf(2.63f*t-.46f);
    F low=-.4752f*cosf(4.32f*t)+.4918f*cosf(2.63f*t-.46f);
    F flash=crust::skylight(t);
    for(int i=0;i<537000;i++){
        F a=r(),b=r(),c=r(),d=r(),e=r(),f=r(),w=r(),q=r(),type=r();
        F drift=.68f+.53f*d;
        F z=wrap(a*11.22f-drift*s-cam.pos.z+.36f,11.22f)+cam.pos.z-.36f;
        F k=-.017f+.334f*f;
        F x=wrap(b*17.8f+drift*s*k+swirl*(.7f+w)-cam.pos.x+8.9f,17.8f)+cam.pos.x-8.9f;
        if(abs(x-cam.pos.x)>1.93f+1.17f*(z-cam.pos.z))continue;
        F tilt=8.6f*t+tau*23*a;
        x+=.106f*sinf(tilt);
        F flutter=t*(8.1f+3.46f*w)+b*35.6f;
        F y=wrap(c*8.5f-(1.19f+.92f*e)*t+.119f*sinf(flutter)+drop*(.4f+q)-cam.pos.y+4.25f,8.5f)+cam.pos.y-4.25f;
        // A pair of moving eddies bends neighbouring trajectories together.
        // The analytic time derivative below sets the local exposure blur.
        F theta=1.16f*x+1.73f*y+.683f*z+.113f*s;
        F phi=1.56f*x-.92f*y-.71f*z-.032f*s;
        V world={x+.162f*sinf(theta),y+.117f*cosf(phi),z};
        V p=cam.screen(world);
        if(!inside(p,176.f)||p.z<.134f||p.z>9.97f)continue;
        int px=clamp(int(p.x+.5f),0,W-1),py=clamp(int(p.y+.5f),0,H-1);
        if(field[py*W+px].z<p.z-.19f)continue;
        F trans=suspension::air(p.x,p.y,p.z);
        if(trans<.029f)continue;
        F dz=-drift*speed;
        F dx=-k*dz+side*(.7f+w)+.9116f*cosf(tilt);
        F dy=-1.19f-.92f*e+.119f*cosf(flutter)*(8.1f+3.46f*w)+low*(.4f+q);
        F waveX=.162f*cosf(theta)*(1.16f*dx+1.73f*dy+.683f*dz+.113f*speed);
        F waveY=-.117f*sinf(phi)*(1.56f*dx-.92f*dy-.71f*dz-.032f*speed);
        V travel=velocity(p,world,{dx+waveX,dy+waveY,dz},.0031f+.0047f*q);
        F swirl3D=plume({x*1.74f-.162f*s,y*1.82f+.67f*t,(z+s*.773f)*.91f});
        F near=ss(1.42f,.193f,p.z);
        F angle=ss(1.f,-.56f,p.x/W-.5f);
        F group=ss(.927f,1.f,type);
        F coc=max(0.f,3.13f*(1.f/p.z-1.f/focus));
        F width=.174f+(.319f+1.28f*sq(w)+group*2.78f)/p.z+.96f*coc;
        F mass=ss(.188f,.72f,swirl3D);
        F opacity=(.22f+.56f*w)*(.17f+.83f*mass)*(.741f+.413f*gust);
        F weight=ss(.13f,.49f,p.z)*(1-.48f*near)*sqrtf(trans);
        F shade=233+43*flash*angle+14*group+24*mass+28*crust::cloud(world.x,world.z);
        C light=type<.024f?C(130,151,165):C(shade-3,shade,shade+2);
        trace(p,travel,width,light,min(.97f,opacity*weight));
        if(group>.74f&&p.z<4.31f){
            F spin=8.7f*t+type*73.77f;
            V off={width*(1.64f*sinf(spin)+.34f),width*(1.37f*cosf(spin)+w-.4f),0};
            trace(p+off,travel,width*.63f,light,.44f*opacity*weight);
            trace(p-off*.72f,travel,width*.61f,light,.38f*opacity*weight);
        }
    }
}
void veil(F t,F s,F gust,F focus) {
    F speed=(stormFlow(t+.005f)-s)/.005f;
    saltation(t,s,gust,speed);
    surge(t,s,gust,speed,focus);
}
}
