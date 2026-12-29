#pragma once
#include "flurry.h"

// Front-element accumulation, in sensor coordinates. Powder strikes obliquely,
// spreads, sinters, then begins to slip on the meltwater beneath it. The
// blurred relief of the deposit bends light from the scene itself.
namespace rime {
struct Strike {
    F time,x,y,scale,life,fall,lean;
};
constexpr Strike score[]={
    {.979f, .891f,.033f,34,3.23f, 71,.41f},
    {1.307f,.207f,.617f,14,1.49f, 38,.36f},
    {1.683f,.032f,.277f,32,4.67f,175,.32f},
    {2.615f,.678f,.813f,21,1.27f,117,.14f},
    {2.957f,.713f,.208f,38,3.56f,216,.18f},
    {3.143f,.093f,.581f,66,3.01f,391,.24f},
    {3.174f,.375f,.138f,19,1.06f, 36,.08f},
    {3.207f,.959f,.332f,53,4.31f,218,.15f},
    {3.353f,.198f,.997f,86,4.06f, 55,.12f},
    {3.504f,.525f,.642f,16,1.24f, 57,.18f},
    {4.608f,.054f,.015f,41,5.89f, 94,.12f},
    {5.408f,.874f,.412f,22,1.74f, 96,.43f},
    {6.848f,.853f,.078f,39,4.28f, 53,.31f},
    {6.924f,.352f,.483f,36,2.25f,212,.29f},
    {7.023f,.417f,.355f,14,1.58f,123,.17f},
    {7.078f,.995f,.346f,98,7.41f,263,.28f},
    {7.139f,.177f,.893f,56,4.65f, 79,.26f},
    {7.155f,.608f,.692f,22,2.63f,223,.17f},
    {7.178f,.033f,.581f,49,6.52f,115,.21f},
    {7.215f,.662f,.064f,31,3.31f,202,.17f},
    {7.382f,.783f,.559f,30,3.54f,287,.05f},
    {7.416f,.126f,.057f,49,6.05f,169,.09f},
    {8.533f,.488f,.386f,17,1.59f, 77,.12f},
    {9.818f,.259f,.282f,17,4.56f, 46,.36f},
    {10.01f,.038f,.143f,67,4.65f, 64,.31f},
    {10.23f,.840f,.873f,80,5.46f, 82,.39f},
    {10.53f,.669f,.286f,43,3.23f,132,.34f},
    {10.75f,.295f,.969f,91,6.05f,229,.31f},
};
C softened[N];

inline void deposit(F x,F y,F rx,F ry,F lean,F rough,int seed,F mass,F ice) {
    if(mass<.008f||rx<.17f||ry<.17f)return;
    F width=1.36f*rx+1.23f*abs(lean)*ry;
    int u0=max(0,int(x-width)),u1=min(W-1,int(x+width));
    int v0=max(0,int(y-1.32f*ry)),v1=min(H-1,int(y+1.32f*ry));
    F ia=1/rx,ib=1/ry;
    for(int i=v0;i<=v1;i++){
        F b=(i-y)*ib;
        for(int j=u0;j<=u1;j++){
            F a=(j-x-(i-y)*lean)*ia;
            F q=sq(a)+sq(b);
            if(q>1.76f)continue;
            F cloud=noise(a*3.61f+13*seed,b*2.64f+7*seed);
            F chip=noise(8.2f*a-.43f*b-2*seed,7.59f*b+.37f*a-7*seed);
            F d=q+rough*((cloud-.5f)*.91f+(chip-.5f)*.56f);
            F k=mass*ss(1.54f,-.22f,d);
            F snow=k*ice*(.56f+.67f*chip);
            F liquid=k*(1.f-.76f*ice);
            tmp[i*W+j]+=C(k,snow,liquid);
        }
    }
}
void collide(const Strike &a,F t,int id) {
    F age=t-a.time;
    if(age<-.083f||age>a.life+.69f)return;
    Rng r{key(id,537)};
    F x=a.x*W,y=a.y*H;
    F before=ss(-.081f,-.006f,age)*ss(.042f,-.003f,age);
    F size=a.scale*.876f;
    if(before>0) {
        V drift=V{x-.431f*W,y-.241f*H,0}*.37f;
        V head=V{x,y,.13f}-drift*ss(.003f,-.08f,age);
        F w=size*(.095f+.619f*ss(-.062f,.003f,age));
        flurry::trace(head,drift*.37f,w,C(267,269,272),.43f*before);
    }
    if(age<0)return;
    F u=age/a.life;
    F spread=ss(-.011f,.127f,age);
    F stick=ss(0,.064f,age)*ss(1.149f,.72f,u);
    F snow=ss(1.08f,.06f,u);
    F fall=a.fall*(.031f*spread+.084f*u+.037f*ss(.19f,.46f,u)+.82f*sq(max(0.f,(u-.49f)*1.94f)));
    F px=x+fall*a.lean+.15f*size*spread;
    F py=y+fall;
    F scale=size*(.34f+.66f*spread)*(1-.42f*ss(.41f,.98f,u));
    F residual=ss(.009f,.29f,age)*ss(a.life+.69f,a.life*.39f,age);
    F glass=.116f+.691f*sq(snow);
    F smear=min(fall,1.37f*size);
    deposit(x+.5f*smear*a.lean+.08f*size*spread,y+.5f*smear,size*.72f,
            size*.57f+smear*.53f,a.lean,.27f,id,residual*.29f,glass*.34f);
    F core=stick*(.58f+.31f*sq(snow));
    deposit(px,py,scale*.71f,scale*.87f,a.lean,.71f,id,core*.71f,glass);
    for(int k=0;k<15;k++) {
        F angle=r()*tau;
        F radius=(.21f+r()*1.53f)*size*spread;
        F dx=cosf(angle)*radius,dy=sinf(angle)*radius;
        F speed=.18f+.86f*r();
        F seed=r(),aspect=r();
        F vy=fall*speed;
        F x1=x+dx+dy*a.lean+.21f*size*spread+vy*a.lean;
        F y1=y+dy+vy;
        F small=scale*(.059f+.43f*sq(seed));
        deposit(x1,y1,small,small*(.58f+aspect),a.lean+.15f*r.s(),.82f,
                id*17+k,stick*(.32f+.56f*seed),glass*(.57f+.42f*aspect));
    }
}
void lens(F t) {
    if(t<.88f)return;
    fill_n(tmp,N,C{});
    int i=0;
    for(const auto &e:score)collide(e,t,++i);
    Rng r{568242};
    for(int n=0;n<117;n++) {
        F x=r(),y=r(),t0=r()*10.2f+.94f;
        F scale=(.41f+sq(r()))*(x>.14f&&x<.86f&&y>.11f&&y<.87f?8.f:16.f);
        F life=.98f+3.36f*r();
        F slip=14+65.f*r(),lean=.07f+.46f*r();
        collide({t0,x,y,scale,life,slip,lean},t,++i);
    }
    blur(tmp,tmp,6);
    blur(tmp,tmp,4);
    blur(result,softened,6);
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        int n=y*W+x;
        C q=tmp[n];
        if(q.x<.003f)continue;
        int a=max(0,x-4)+y*W,b=min(W-1,x+4)+y*W;
        int c=x+max(0,y-4)*W,d=x+min(H-1,y+4)*W;
        F dx=tmp[a].x-tmp[b].x,dy=tmp[c].x-tmp[d].x;
        F lens=ss(.015f,.77f,q.x);
        F ice=ss(.013f,.73f,q.y);
        F shift=32+37*sat(q.z);
        C lookup=sample(softened,x+dx*shift,y+dy*shift);
        F spec=ss(.083f,.79f,-dx*.87f-dy*.74f);
        F shadow=ss(.09f,.86f,dx*.59f+dy*.88f);
        C coat=lookup*(.978f+.26f*spec-.246f*shadow);
        C frost=C(237,246,253)+one*(19*spec-22*shadow);
        C out=mix(coat,frost,sat(.253f*ice+.274f*sqrtf(ice)));
        over(result[n],out,sat(.831f*lens+.096f*ice));
    }
}
}
