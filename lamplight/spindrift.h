#pragma once
#include "powder.h"

// Preintegrated single-scattering volume. Store radiance as well as residual
// transmission along each ray. This gives the trail, air and particles matching
// depths without filtering their edges in screen space.
namespace suspension {
constexpr int pitch=6;
constexpr int cols=(W+pitch-1)/pitch+1,rows=(H+pitch-1)/pitch+1;
constexpr int steps=48;
constexpr F spacing=.225f;
struct Slice {C add;F transmission;};
Slice data[rows][cols][steps+1];
inline Slice lerp(Slice a,Slice b,F t) {
    return {mix(a.add,b.add,t),mix(a.transmission,b.transmission,t)};
}
inline Slice lookup(int u,int v,F d) {
    F depth=min(d/spacing,steps-.001f);
    int z=int(depth),x=u/pitch,y=v/pitch;
    auto a=data[y][x]+z,b=data[y][x+1]+z,c=data[y+1][x]+z,e=data[y+1][x+1]+z;
    F i=(u-pitch*x)*(1.f/pitch),j=(v-pitch*y)*(1.f/pitch),k=depth-z;
    return lerp(lerp(lerp(a[0],a[1],k),lerp(b[0],b[1],k),i),
                lerp(lerp(c[0],c[1],k),lerp(e[0],e[1],k),i),j);
}
inline F air(F u,F v,F d) {
    int x=clamp(int(u/pitch+.5f),0,cols-1),y=clamp(int(v/pitch+.5f),0,rows-1);
    int z=min(steps-1,max(0,int(d/spacing)));
    auto a=data[y][x]+z;
    return mix(a[0].transmission,a[1].transmission,sat(d/spacing-z));
}
// Saltating snow drags a stretched, turbulent sheet just above the windward
// bank. Project the volume in world space; use closer samples near the surface
// to resolve the thin ribbons that spill into the track.
constexpr int dxy=4,nx=(W+dxy-1)/dxy+1,ny=(H+dxy-1)/dxy+1;
F blown[ny][nx],scattered[ny][nx];

inline F powder(F x,F y,F z,F h,F s,F gust) {
    F w=x+z*.261f-.0084f*s;
    F v=y-z*.142f-.011f*s;
    F u=z+s*.491f;
    F a=plume({2.18f*w,2.74f*v,u*1.13f});
    F b=plume({4.71f*w+1.6f*a,6.39f*v+.61f*a,u*2.74f+.172f*s});
    F wisp=plume({11.35f*w+1.83f*b,13.2f*v+1.45f*a-.123f*s,u*4.38f+.39f*s});
    F height=.103f+.44f*a+.161f*b+.29f*gust;
    F thin=ss(.135f+.148f*gust,.002f,h);
    F thick=ss(height,.009f,h);
    F m=.54f*a+.29f*b+.17f*wisp;
    F talus=ss(.431f,.796f,m);
    F fine=0;
    if(thin>.001f){
        // The boundary layer lags the free stream. Filaments tear sideways
        // when the flow spills over a lip before the next crest catches it.
        F adv=z+s*.304f;
        F across=w+.019f*s+.076f*b;
        F lift=h+.083f*a+.056f*wisp;
        F tube=plume({19.f*across,24.f*lift,2.91f*adv+.72f*wisp});
        F spray=plume({36.f*across+.63f*tube,39.f*lift,6.63f*adv+.73f*b});
        F ribbon=ss(.457f,.798f,.53f*tube+.25f*spray+.22f*wisp);
        fine=sq(ribbon)*(1.24f+2.17f*b);
    }
    return (.072f+1.73f*sq(talus))*thick*thick + thin*(.094f+1.31f*wisp*talus+fine);
}
void drapery(F t,F s,F gust) {
    F light=crust::skylight(t)*ss(1.6f,.22f,gust);
    for(int j=0;j<ny;j++)for(int i=0;i<nx;i++) {
        int x=min(W-1,i*dxy),y=min(H-1,j*dxy);
        F z=min(7.25f,field[y*W+x].z);
        V ray=cam.ray(x,y);
        F mass=0,energy=0;
        constexpr int n=19;
        F ds=(z-.39f)*ray.len()/n;
        for(int k=0;k<n;k++){
            F f=(k+.5f)/n;
            F d=z-sq(f)*(z-.39f);
            V p=cam.pos+ray*d;
            F h=p.y-crust::at(p.x,p.z);
            if(h<-.02f || h>1.49f)continue;
            F density=powder(p.x,p.y,p.z,h,s,gust);
            F depth=density*2.f*f*ds*air(x,y,d);
            energy+=depth*crust::cloud(p.x,p.z);
            mass+=depth;
        }
        scattered[j][i]=energy/(.006f+mass);
        blown[j][i]=1.f-expf(-mass*(1.89f+3.04f*gust));
    }
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){
        int x=i/dxy,y=j/dxy;
        F a=(i-x*dxy)*(1.f/dxy),b=(j-y*dxy)*(1.f/dxy);
        auto p=blown[y]+x,q=blown[y+1]+x;
        F m=mix(mix(p[0],p[1],a),mix(q[0],q[1],a),b);
        auto u=scattered[y]+x,v=scattered[y+1]+x;
        F beam=mix(mix(u[0],u[1],a),mix(v[0],v[1],a),b);
        C c=C(189,207,221)+C(41,37,31)*(light*(1.f-.4f*F(i)/W)+m*.17f+beam*.97f);
        over(field[j*W+i].col,c,m);
    }
}
void volume(F t,F s,F gust) {
    V sun=V{-.44f,.281f,.93f}.norm();
    F open=ss(1.24f,.01f,t);
    F end=ss(9.48f,11.69f,t);
    F beam=crust::skylight(t)*ss(1.65f,.13f,gust);
    F thick=.179f+.351f*gust+.69f*open+.54f*end;
    F veil=ss(.27f,1.39f,gust);
    C ambient=C(108,132,149)+C{29,22,16}*(.51f+.47f*beam)+C{31,28,22}*veil;
    ambient=mix(ambient,C{246,238,225},open*.773f);
    ambient=mix(ambient,C{234,236,241},end);
    for(int j=0;j<rows;j++)for(int i=0;i<cols;i++) {
        V ray=cam.ray(i*pitch,j*pitch);
        F l=ray.len();
        V facing=ray/l;
        F a=max(0.f,1-facing.dot(sun));
        F wide=1/(1+a*7.4f);
        F forward=wide*.42f+.56f/(1+a*79.f);
        F elevation=ss(-.43f,.54f,facing.y);
        F whiteout=ss(-.39f,.03f,facing.y);
        C sky=ambient+C{22,18,14}*elevation;
        C beamCol=mix(C(143,129,109),C(167,117,63),open);
        C glow=beamCol*(beam*forward)+C{29,28,24}*wide;
        Slice fog={{},1};
        Slice *out=data[j][i];
        out[0]=fog;
        for(int k=1;k<=steps;k++){
            if(fog.transmission<.001f){out[k]=fog;continue;}
            F d=(k-.5f)*spacing;
            V p=cam.pos+ray*d;
            auto weather=crust::atmosphere(p,t,s);
            F h=p.y-crust::at(p.x,p.z);
            F clump=weather.density;
            F filament=(weather.eddy-.326f)*(.39f+.18f*gust);
            F density=.365f+clump*1.14f+filament;
            F shadow=weather.shade;
            F front=ss(.37f,1.95f,d);
            F layer=(.029f+.226f*whiteout)*ss(.89f,2.73f,d);
            F sigma=((.31f+.69f*front)*thick+layer)*density+1.412f*ss(2.77f,5.64f,d);
            F loft=ss(.11f,1.97f,h);
            F under=.92f+.08f*loft;
            C light=sky*(under+.393f*(clump-.46f)+.37f*filament)+glow*(1.42f-.79f*shadow);
            F q=expf(-spacing*l*sigma);
            fog.add+=light*(fog.transmission*(1-q));
            fog.transmission*=q;
            out[k]=fog;
        }
    }
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        Pixel &p=field[y*W+x];
        Slice fog=lookup(x,y,p.z);
        p.col=p.col*fog.transmission+fog.add;
    }
}
}
