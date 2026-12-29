#pragma once
#include "path.h"

// All space is in metres. The front of the squall reaches the camera a little
// after the sound rises. The integral drives airborne and surface transport.
inline F gale(F t) {
    return .125f+.32f*bell((t-.17f)*1.81f)
           +.91f*bell((t-3.167f)*1.69f)
           +.18f*bell((t-5.55f)*3.3f)
           +1.18f*bell((t-7.16f)*1.76f)
           +1.33f*ss(9.51f,11.7f,t);
}
inline F stormFlow(F t) {
    return t*6.3f+5.6f*ss(2.41f,4.02f,t)+7.38f*ss(6.3f,8.34f,t)+6*ss(9.68f,12.39f,t);
}
namespace crust {
constexpr int M=1816, NZ=2720;
constexpr F step=.00665f;
constexpr F dz=.28f;
inline F track(F z) {
    return .34f*sinf(z*.94f-1.27f)+.13f*sinf(.47f*z)-.051f*sinf(z*2.27f)+.077f;
}
inline F skylight(F t) {
    return .47f+.30f*bell((t-1.63f)*1.24f)+.58f*bell((t-4.97f)*1.42f)
           +.63f*bell((t-6.37f)*1.93f)+.23f*bell((t-8.59f)*2.1f);
}

struct Cell {
    F base,h,occlusion,light,pack,lee,raw;
};
struct Boot {
    F x,z,turn,width,length,depth,age,side,drag;
};
Cell grid[NZ][M];
constexpr int shoeCount=36;
Boot shoe[shoeCount];

inline F metric(int i) {return (i-M/2)*step;}
inline F forwardZ(int j) {return j*step-dz;}
inline F at(F x,F z) {
    F a=clamp(x/step+M/2,0.f,M-1.01f);
    F b=clamp((z+dz)/step,0.f,NZ-1.01f);
    int i=a,j=b;
    auto p=grid[j]+i,q=grid[j+1]+i;
    return mix(mix(p[0].h,p[1].h,a-i),mix(q[0].h,q[1].h,a-i),b-j);
}
inline F quarry(F x,F z) {
    // Directional ripples stack in the lee of shallow ridges.
    F w=detail(2.05f*x+.76f*z,.93f*z,4)-.49f;
    F r=detail(7.1f*x+.9f*z+w*1.3f,2.f*z+w*.87f,4);
    F rim=ss(.11f,.63f,r)*ss(.82f,.54f,r);
    return .056f*w+.024f*(r-.49f)+.018f*(rim-.42f);
}

// A boot impression has two pressure lobes, an arch, a bevelled rim and
// displaced crust. Each step partially fills in according to its age.
void depress(int stepID,F x,F z,F chip,F &h,F &pack,F &rim) {
    if(stepID<0||stepID>=shoeCount)return;
    const auto &s=shoe[stepID];
    F a=x-s.x,b=z-s.z;
    F d=(a-b*s.turn)/s.width;
    F e=(b+a*s.turn)/s.length;
    if(abs(e)>2.27f||abs(d)>2.17f)return;
    F slide=stepID==10?.92f:(stepID==15?.66f:s.drag*.33f);
    F f=e+.11f*chip+.31f*slide*ss(-.04f,-.73f,e);
    F arch=bell((f+.163f)*5.3f);
    F width=.889f+.084f*sinf(3.15f*f)-.217f*arch;
    F u=(d+s.side*(.086f*f-.184f*arch)+.62f*chip
           +slide*ss(-.17f,-1.08f,e)*s.side*.33f)/width;
    F granular=noise(27.3f*x-4.2f*z,23.f*z+e);
    F fleck=ss(.49f,.84f,noise(x*41.f,z*37.f)+.29f*chip);
    F r2=.47f*(sq(sq(u))+.92f*sq(sq(f)))+.53f*(sq(u)+sq(f))+.16f*chip;
    F cavity=ss(1.39f,.228f,r2);
    F lip=bell((sqrtf(max(r2,0.f))-1.29f)*2.78f);
    F weight=.36f+.51f*granular+.28f*chip;
    F tread=ss(.05f,.77f,cosf(30*f-abs(u)*2.83f));
    F edge=ss(.36f,.67f,abs(u));
    F lugs=(tread+.47f*edge)*ss(1.06f,.46f,r2);
    F broken=ss(.23f,.86f,noise(x*11.56f,z*8.83f)+slide*.28f);
    F lee=ss(-.38f,.73f,.64f*d-.24f*f+.63f*chip);
    F buried=sat((1.f-s.age)*lee*1.26f+.37f*broken);
    h+=lip*(.016f+.017f*chip+.029f*fleck)*weight*sqrtf(s.age);
    h-=s.depth*cavity*(.936f-.186f*arch+.159f*weight)*(1.f-.831f*buried);
    h+=cavity*.0094f*(lugs+.34f*chip)*sq(s.age);
    h+=cavity*fleck*.013f*s.age;
    F scuff=ss(1.84f,.55f,abs(e-.74f)+1.16f*abs(u)+.36f*chip)*ss(.36f,1.11f,e);
    h-=.037f*scuff*s.age*s.drag;
    F shove=ss(1.93f,.67f,abs(e+1.15f)+1.19f*abs(d)+.21f*chip)*ss(-.27f,-1.36f,e);
    h-=.027f*shove*slide;
    pack=max(pack,s.age*cavity*(.91f+.117f*weight-.27f*fleck)*(1.f-.7f*buried));
    rim=max(rim,s.age*lip);
}

// Wind hardens a smooth slab before eroding isolated, feathered lips. Each
// rib has a steep scoured face, a shallow back and a curved, broken tip.
void sculpt() {
    Rng r{546275};
    for(int i=0;i<93;i++) {
        F side=(i&1)?-1.f:1.f;
        F start=r()*13.83f+.59f;
        F centre=track(start)+side*(.574f+1.86f*sq(r()));
        F length=.31f+1.46f*sq(r());
        F turn=.183f+.364f*r.s();
        F bend=.194f*r.s();
        F rise=.008f+.035f*sq(r());
        F tail=.076f+.247f*r();
        F sharp=.012f+r()*.027f;
        F sign=(r()<.72f)?side:-side;
        int j0=max(1,int((start-length+dz)/step));
        int j1=min(NZ-2,int((start+length+dz)/step));
        for(int j=j0;j<j1;j++) {
            F z=forwardZ(j);
            F u=(z-start)/length;
            F wind=noise(3.68f*z,7.23f*i);
            F jitter=noise(23.f*z+.16f,61.f*i);
            F axis=centre-turn*(z-start)+bend*sq(u)+.054f*(wind-.5f)+.013f*(jitter-.5f);
            F a=ss(1.f,.44f,abs(u))*(.61f+.46f*wind+.13f*jitter)*ss(.43f,.84f,abs(axis-track(z)));
            int p=int(axis/step)+M/2;
            int span=int(tail/step)+9;
            for(int k=max(1,p-span);k<min(M-1,p+span);k++){
                F x=(metric(k)-axis)*sign;
                F face=ss(-sharp,sharp*.48f,x);
                F fall=ss(tail*(.74f+.25f*a),.006f,x);
                F groove=bell((x+sharp*1.71f)/(sharp*1.27f));
                F crest=(face*fall-.21f*groove)*a*rise;
                Cell &c=grid[j][k];
                c.h+=crest;
                c.base=c.h;
                c.lee=sat(c.lee+a*face*fall*.6f);
            }
        }
    }
}

void shape() {
    Rng r{67953};
    for(int i=0;i<shoeCount;i++){
        Rng l{key(i,718)};
        F z=i*.56f-.43f+r.s()*.081f+.019f*l.s();
        F side=(i&1)?-1.f:1.f;
        F x=track(z)+.109f*side+r.s()*.058f+.024f*l.s();
        F turn=.24f*(track(z+.92f)-track(z-.92f))+side*.062f+.156f*r.s();
        F age=.56f+.44f*r();
        if(i==9){x-=.087f;turn-=.162f;z-=.041f;}
        if(i==10){x+=.058f;turn+=.054f;z+=.012f;}
        if(i==15)turn-=.136f;
        if(i==6||i==16||i==19)age*=.103f;
        if(i==11)age*=.336f;
        if(i==4||i==8||i==12||i==17)age*=.43f;
        shoe[i]={x,z,turn,.084f+.008f*r.s(),.180f+.019f*r.s(),.088f*age,age,side,l()};
    }
    for(int j=0;j<NZ;j++) {
        F z=forwardZ(j),center=track(z),floor=climb(z);
        F left=-1.74f+.43f*sinf(.94f*z)+.32f*noise(z*1.3f,64);
        F right=1.92f+.52f*cosf(1.31f*z)+.43f*noise(z*1.33f,31);
        for(int i=0;i<M;i++) {
            F x=metric(i),off=x-center;
            F warp=detail(1.06f*x+23,.79f*z+71,3)-.51f;
            F fringe=noise(1.7f*x-7,z*2.15f);
            F edge=abs(off)+warp*.24f+.11f*(fringe-.54f);
            F sidewall=ss(.37f,1.05f,edge);
            F broad=detail(x*.64f,z*.483f,5);
            F g=detail(x*4.9f+warp,z*4.21f,4)-.51f;
            F chip=detail(x*19.4f+2.2f*g,z*16.4f+warp,4)-.52f;
            F bank=ss(.53f,2.3f,edge+warp*.68f)*(.057f+.12f*broad);
            F lee=bell((off-left-warp*.61f)/(.65f+.3f*fringe));
            F cornice=bell((off-right-warp*.63f)/(.62f+.53f*broad));
            F mass=lee*(.124f+.142f*noise(3,z*.64f))*(.79f-.34f*cosf(z*.766f))+
                   cornice*(.068f+.23f*noise(z*.96f,6))*(.649f+.54f*cosf(z*.731f+.959f));
            F lip=off-1.03f+.248f*sinf(z*1.124f)+.3f*warp;
            F cut=ss(-.12f,.038f,lip)*ss(.73f,.087f,lip);
            mass+=.093f*cut*bell((z-6.72f)*.589f);
            F fluted=x+z*.27f+.116f*warp+.17f*noise(.96f*x,.62f*z);
            F ridge=detail(2.33f*fluted,z*1.05f,3);
            F band=detail((z+1.12f*x)*1.76f+.43f*warp,x*.627f,3);
            F rill=quarry(x,z);
            mass+=sidewall*(.024f*ridge+.052f*band);
            F fluff=ss(.64f,.93f,abs(warp)*.52f+.51f*g+fringe);
            F loose=1.f-.91f*ss(.19f,.79f,edge);
            F sharp=ss(.683f,.928f,fringe+.28f*g)*.38f+.57f*loose;
            F snow=sidewall*(.065f+.068f*(broad-.52f)+rill*.279f+g*.003f)
                   +bank+mass+fluff*sidewall*.005f;
            F h=floor+snow+broad*.107f+g*(.0015f+.013f*loose)+chip*(.0016f+.012f*sharp);
            h+=.032f*sidewall*bell((off*1.95f+sinf(z*2.2f)*.36f+.44f*warp+1.63f)*2.f);
            F pack=0,rim=0;
            if(edge<.667f){
                int current=int((z+.43f)/.56f+.5f);
                for(int n=current-1;n<=current+1;n++)depress(n,x,z,chip,h,pack,rim);
            }
            F grit=unit(key(i+88,j+73))-.5f;
            F rough=.00043f+.00064f*sharp+.00147f*rim;
            h+=rough*grit;
            auto &p=grid[j][i];
            p.h=p.base=h;
            p.pack=pack;
            p.raw=.36f*(broad-.48f)+chip*.54f+grit*.094f+rim*.08f;
            p.lee=ss(.21f,.78f,sidewall*.42f+fluff*.31f+mass*.83f);
        }
    }
    sculpt();
    // Bake sky aperture at five scales and penumbra along the prevailing light.
    // A wider aperture on exposed crests yields a clean white rim on blue shadows.
    for(int j=0;j<NZ;j++)for(int i=0;i<M;i++) {
        auto &c=grid[j][i];
        F occ=0,obstruction=-2;
        for(int k: {4,9,23,63,170}) {
            int u=min(j+k,NZ-1),d=max(j-k,0),a=max(i-k,0),b=min(i+k,M-1);
            F lap=grid[j][a].base+grid[j][b].base+grid[u][i].base+grid[d][i].base-c.base*4;
            occ+=clamp(lap/(k*step),-.54f,1.42f);
        }
        for(int k : {5,14,29,65,107,175,270,389}) {
            int u=min(j+k,NZ-1),a=max(i-int(k*.795f),0);
            obstruction=max(obstruction,(grid[u][a].base-c.base)/(k*step));
        }
        c.occlusion=clamp(occ*.115f,-.163f,.68f);
        c.light=1-.87f*ss(.285f,.83f,obstruction);
    }
}

// The same moving density field is marched from below for incoming light
// and from the lens for atmospheric scattering.
struct Weather { F density,shade,eddy; };
inline Weather atmosphere(V p,F t,F s) {
    F z=p.z+s*.169f,x=p.x-s*.049f,y=p.y+.09f*t;
    F u=plume({x*.623f-.223f*z,y*.681f+.204f*z,z*.481f+.152f*x});
    F v=plume({1.96f*x+.92f*u,1.71f*y-.52f*u+.19f*z,1.09f*z+s*.053f});
    F rip=plume({4.3f*x+z*.83f+u-.61f*s,y*4.24f+1.58f*v,z*2.67f+.33f*s});
    F tail=plume({(p.x+.21f*p.z)*7.37f+.71f*rip,
                  (p.y-.124f*p.z)*8.21f+.75f*v,
                  p.z*2.06f+.91f*s});
    F clump=ss(.249f,.743f,.51f*u+.29f*v+.14f*rip+.06f*tail);
    F shade=ss(.26f,.81f,u+.31f*(rip-.5f));
    F gust=ss(.39f,.86f,.46f*tail+.31f*rip+.23f*v);
    return {clump,shade,gust};
}

constexpr int area=12;
F shaft[NZ/area+2][M/area+2];
inline F lightLeak(F i,F j) {
    F a=clamp(i/area,0.f,F(M/area)),b=clamp(j/area,0.f,F(NZ/area));
    int u=a,v=b;
    auto p=shaft[v]+u,q=shaft[v+1]+u;
    return mix(mix(p[0],p[1],a-u),mix(q[0],q[1],a-u),b-v);
}
inline F cloud(F x,F z) {return lightLeak(x/step+M/2,(z+dz)/step);}
void skylightField(F t,F s) {
    V sun=V{-.58f,.57f,.72f}.norm();
    for(int j=0;j<NZ/area+2;j++)for(int i=0;i<M/area+2;i++) {
        int v=min(NZ-1,j*area),u=min(M-1,i*area);
        V p={metric(u),grid[v][u].base,forwardZ(v)};
        F optical=0;
        for(int k=0;k<7;k++) {
            auto w=atmosphere(p+sun*((k+.59f)*.45f),t,s);
            optical+=(w.density-.48f)*(.195f-.011f*k);
        }
        shaft[j][i]=clamp(-optical*1.45f,-.72f,.72f);
    }
}
int startRow,stopRow;
void shift(F s,F gust) {
    startRow=max(2,int((cam.pos.z+dz-.26f)/step));
    stopRow=min(NZ-3,startRow+1434);
    for(int j=startRow-2;j<=stopRow+2;j++) {
        F z=forwardZ(j);
        int span=min(M/2-2,int(274+(j-startRow)*1.12f));
        for(int i=M/2-span;i<M/2+span;i++) {
            Cell &o=grid[j][i];
            F x=metric(i);
            F a=noise(2.94f*x-.041f*s,(z+.044f*s)*2.17f);
            F b=noise(x*7.5f-.17f*s,(z+.145f*s)*4.4f+a);
            F bed=ss(.54f,1.36f,.91f*a+.69f*b);
            F wind=.0027f+.0038f*o.lee+.0063f*gust;
            o.h=o.base+wind*sq(bed)*(1-.63f*o.pack);
        }
    }
}

void surface(F t,F gust) {
    Node rows[2][M];int last=0;
    F direct=skylight(t)*ss(1.66f,.27f,gust);
    V lamp=V{-.58f,.57f,.72f}.norm();
    for(int j=startRow;j<=stopRow;j++) {
        int span=min(M/2-2,int(268+(j-startRow)*1.12f));
        F z=forwardZ(j);
        for(int i=M/2-span;i<M/2+span;i++) {
            F x=metric(i);
            auto &c=grid[j][i];
            V p=cam.screen({x,c.h,z});
            C color={138,164,183};
            if(p.x>=-69&&p.x<W+69&&p.y>=-69&&p.y<H+69&&p.z>.14f) {
                F left=grid[j][i-1].h,right=grid[j][i+1].h;
                F down=grid[j-1][i].h,front=grid[j+1][i].h;
                F gx=grid[j][i-2].h-grid[j][i+2].h;
                F gz=grid[j-2][i].h-grid[j+2][i].h;
                V normal=V{left-right+.262f*gx,3.048f*step,down-front+.262f*gz}.norm();
                F aperture=(.58f+.42f*normal.y)*(1-.62f*c.occlusion);
                F gap=lightLeak(i,j);
                F albedo=1+.108f*c.raw-.104f*c.pack;
                F falloff=sat(.122f+normal.dot(lamp)*.91f);
                F beam=c.light*falloff*(.38f+.69f*direct)*(1+.67f*gap);
                F rough=clamp((c.h*4-left-right-down-front)*5.4f,-.078f,.073f);
                F sss=aperture*albedo+rough+.14f*(c.h-c.base)/.034f;
                color=C(95,122,144)*(sss*(1.f+.179f*gap))+C(143,126,107)*(beam*albedo);
                color+=C(9,16,24)*(sq(sat(c.occlusion))+.51f*c.pack);
            }
            Node *a=rows[j&1]+i,*b=rows[(j+1)&1]+i;
            *a={p,color};
            if(j>startRow&&i>M/2-last&&i<M/2+last&&p.x>-44&&p.x<W+44&&p.y<H+44&&p.y>-44)
                quad(a[-1],*a,*b,b[-1]);
        }
        last=span;
    }
}

// Individual chips fall below the scale of the height mesh. Intersect the
// sensor rays with each raised crystal directly, using offsets relative to the
// projected centre to preserve precision at millimetre scale.
inline void chip(F x,F z,F radius,F rise,F brightness,F sun) {
    if(z<cam.pos.z-.31f||z>cam.pos.z+4.59f)return;
    V centre={x,at(x,z)+radius*rise,z};
    V p=cam.screen(centre);
    if(!inside(p,13)||p.z<.48f||p.z>4.44f)return;
    F px=p.z/cam.focal;
    F half=radius/px;
    F blend=ss(.31f,.98f,half)*ss(4.44f,2.98f,p.z);
    if(blend<.015f)return;
    int cx=clamp(int(p.x+.5f),0,W-1),cy=clamp(int(p.y+.5f),0,H-1);
    auto &base=field[cy*W+cx];
    if(p.z>base.z+radius+.007f||base.z>p.z+.118f)return;
    C local=base.col;
    V light=V{-.58f,.57f,.72f}.norm();
    V axes={.81f+.42f*brightness,1.24f+.41f*rise,1.13f-.31f*brightness};
    F extent=1.74f*half+1;
    int x0=max(0,int(p.x-extent)),x1=min(W-1,int(p.x+extent));
    int y0=max(0,int(p.y-extent)),y1=min(H-1,int(p.y+extent));
    for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++) {
        Pixel &q=field[j*W+i];
        if(q.z<p.z-radius-.0001f||q.z>p.z+.12f)continue;
        V ray=cam.ray(i,j);
        V delta=(cam.rt*(i-p.x)-cam.top*(j-p.y))*px;
        V dir=ray*axes,basePoint=delta*axes;
        F a=dir.dot(dir),b=basePoint.dot(dir);
        F d=(b*b-a*(basePoint.dot(basePoint)-radius*radius));
        if(d<0){
            V offset=-(delta+ray*(q.z-p.z));
            F t=offset.dot(light);
            F projection=offset.dot(offset)-t*t;
            F cast=ss(1.74f*sq(radius),.41f*sq(radius),projection)
                    *ss(-.3f*radius,.88f*radius,t)*ss(3.6f*radius,1.f*radius,t);
            q.col=q.col*(1.f-.23f*cast*blend);
            continue;
        }
        F hit=(-b-sqrtf(d))/a;
        F depth=p.z+hit;
        if(q.z<depth)continue;
        V n=((basePoint+dir*hit)*axes).norm();
        F sky=.79f+.23f*n.y;
        F phase=.091f+.79f*sat(n.dot(light));
        F spec=ss(.36f,.83f,n.dot(light))*sun*brightness;
        C c=local*(.48f+.32f*sky)+C(45,49,53)*sky+C(109,102,91)*(phase*sun)+one*(75*spec);
        F alpha=.81f*blend*ss(0,.37f*sq(radius),d);
        over(q.col,c,alpha);
        if(alpha>.4f)q.z=depth;
    }
}
void debris(F t,F gust) {
    Rng r{832663};
    F direct=crust::skylight(t)*ss(1.52f,.15f,gust);
    for(int n=0;n<shoeCount;n++){
        const Boot &boot=shoe[n];
        F sun=direct*(.74f+.76f*cloud(boot.x,boot.z));
        for(int k=0;k<219;k++){
            F angle=tau*r(),shell=.53f+sq(r())*1.43f;
            F a=boot.width*(1.04f+shell*.5f)*sinf(angle);
            F b=boot.length*(1.01f+shell*.25f)*cosf(angle);
            F x=boot.x+a+b*boot.turn,z=boot.z+b-a*boot.turn;
            F chance=r(),size=r(),rise=r(),glow=r();
            if(chance>boot.age*.88f)continue;
            F radius=.00184f+.0073f*sq(sq(size));
            chip(x,z,radius,.62f*rise-.18f,glow,sun);
            if(size>.72f){
                chip(x+radius*glow,z+radius*1.11f,.73f*radius,.31f*rise,1.f-glow,sun);
                chip(x-radius*1.13f,z-radius*(.82f-rise),.59f*radius,.17f,glow,sun);
            }
        }
    }
    for(int k=0;k<33142;k++){
        F z=r()*12.1f,x=5.82f*r.s();
        F size=r(),lift=r(),glow=r(),chance=r();
        if(z<cam.pos.z-.31f||z>cam.pos.z+4.59f)continue;
        if(chance>noise(3.4f*x,2.9f*z))continue;
        F sun=direct*(.72f+.73f*cloud(x,z));
        chip(x,z,.00135f+.00393f*sq(size),.43f*lift-.23f,glow,sun);
    }
}

// Granular facets stay fixed to the snow in world coordinates. The fine bands
// roll off with their projected footprint; glitter changes with the view angle.
void crystal() {
    for(int y=0;y<H;y++)for(int x=0;x<W;x++) {
        auto &v=field[y*W+x];
        if(v.z>5.5f)continue;
        V ray=cam.ray(x,y);
        V p=cam.pos+ray*v.z;
        F u=139.4f*p.x-71.7f*p.z+7.3f*p.y;
        F a=78.3f*p.x+145.3f*p.z+27.4f*p.y;
        F n=noise(u,a);
        F b=noise(2.14f*u+a*.32f,.52f*u-1.92f*a);
        F m=noise(u*.564f-a*.113f,a*.48f+.165f*u);
        F fine=ss(3.59f,1.5f,v.z);
        F weight=ss(5.5f,2.18f,v.z);
        F glitter=ss(.71f,.897f,n*.39f+b*.61f)*ss(-.5f,.8f,sinf(7.f*ray.x+14.3f*m));
        F granular=(n-.5f)*23+(m-.5f)*16.f+fine*((b-.5f)*24.f+glitter*48.f);
        v.col+=one*(weight*granular);
    }
}
}
