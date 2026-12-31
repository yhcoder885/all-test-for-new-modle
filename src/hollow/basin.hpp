#pragma once
#include "core.hpp"
// A dry basin. The ridges roll over but the lee faces collapse at a steeper angle.
static constexpr V shrineXZ(-7,0,47);
inline float geomDune(float x,float z){
    float u=x+.13f*z,v=z-.08f*x;
    float tall=fb(u*.014f,v*.017f,4);
    float valley=fb(u*.034f+62,v*.048f,4);
    float t=.025f*v+.012f*u+.24f*tall+.18f*valley+.08f*sinf(.068f*x)+.04f;
    float q=fract(t);
    float wav=1-2*sqrtf(.001f+sq(q-.50f+.072f*(sinf(q*tau+1.51f)-sinf(1.51f))));
    float dune=(wav-.58f)*4.8f+tall*8+valley*3.6f;
    // The footway walks up from below, then disappears off the crest.
    float ridgeX=z-.085f*x-.55f*sinf(.27f*x)-.42f*n2(.4f*x,0.f);
    float ridge=.42f-.51f*sqrtf(.15f+ridgeX*ridgeX)+.4f*n2(.16f*x,.15f*z)+.2f*n2(.33f*x+12,.44f*z)+.16f*sinf(.38f*x);
    dune=mix(dune,ridge,gauss(x/15)*smooth(16,3,fabsf(z)));
    // Isolated high drift that carries the last trees.
    float dx=x-shrineXZ.x,dz=z-shrineXZ.z;
    float spur=6.6f+.065f*dx-8.7f*(1-gauss((dz+.29f*dx+.012f*dx*dx+.38f*sinf(.49f*dx))/8.2f)*gauss(dx/24));
    dune=mix(dune,spur+.48f*n2(.20f*x,.14f*z+32)+.14f*n2(x*.44f,z*.41f),
             smooth(3.8f,.24f,sq(dx/18.f)+sq(dz/13.f)));
    float soft=smooth(8.f,15.f,z)*smooth(47.f,36.f,z)*(1-.8f*gauss((x+4.f)/5));
    float cornice=2.75f*gauss((z-24.f+.25f*x+1.7f*sinf(x*.26f))/4.6f)+1.31f*gauss((z-14.f-.16f*x+.7f*sinf(x*.32f))/3.8f);
    dune+=soft*(cornice+.36f*sinf(.64f*z+.31f*x)+.37f*n2(.12f*x,.18f*z)-1.62f);
    dune+=.084f*fb(.52f*u,.62f*v+16,3)+.006f*n2(2.3f*x,2.8f*z);
    return dune;
}
inline float footX(float z){return .1f*z+.44f*sinf(.54f*z+.5f);}
inline float boot(float x,float z,float &shadow){
    float step=.665f;
    int s=(int)floorf(.5f+z/step);
    float cz=step*s+.041f*n2(12,s*13);
    float side=(s&1)?1:-1;
    float cx=footX(cz)+side*.115f+.017f*n2(63,s*3);
    float angle=.10f+.2376f*cosf(.54f*cz+.5f)+.124f*side+.12f*n2(3,s*11);
    float u=((x-cx)*cosf(angle)-(z-cz)*sinf(angle))*side;
    float v=(x-cx)*sinf(angle)+(z-cz)*cosf(angle);
    if(fabsf(u)>.182f||fabsf(v)>.244f)return 0;
    float rough=.74f*n2(x*67,z*69)+.49f*n2(x*184,z*184)+.77f*n2(x*31,z*31);
    u-=.006f*sinf(23.f*v+.4f);
    float w=.055f+.007f*sinf(v*18+.29f)-.012f*gauss((v+.028f)/.034f)*sat(.63f-u*12);
    float d=sqrtf(sq(u)+sq(max(0.f,fabsf(v-.005f)-.089f)))-w+.008f*rough;
    float tread=smooth(.012f,-.01f,d);
    float imprint=smooth(.014f,-.006f,d);
    float erode=.71f-.13f*side+.19f*sinf(s*2.72f)+.09f*n2(x*19,z*19);
    float h=-.011f*imprint-.005f*gauss((v+.09f)/.064f)*tread;
    h+=.005f*gauss((v+.033f)/.023f)*imprint;
    float lug=smooth(-.45f,.84f,cosf(280.f*(v+.32f*fabsf(u))+.7f*rough));
    h-=.0032f*tread*lug*smooth(.002f,-.018f,d);
    h+=.0051f*gauss((d-.014f)/.013f)*(1+.76f*rough+1.13f*n2(x*27,z*31));
    h+=.0031f*rough*tread;
    shadow=1-tread*(.29f+.05f*lug)*erode-.054f*gauss((d-.001f)/.012f);
    return h*erode;
}
inline float ripple(float x,float z,float freq){
    float u=x+.34f*z;
    float v=z-.34f*x;
    // Wind crests bifurcate where two local systems meet.
    float drift=u*6.27f+.74f*n2(1.04f*u,.92f*v)+.58f*n2(1.7f*u,1.56f*v)+
                .76f*n2(.51f*u,.38f*v)+.17f*n2(4.32f*u,3.82f*v)+.04f*n2(9*u,7*v);
    float phase=tau*drift;
    float phase2=tau*(1.43f*drift+.12f*n2(6.7f*u,3.7f*v)+.63f*n2(.97f*u,1.92f*v));
    float weight=smooth(-.012f,.39f,n2(1.63f*x,1.31f*z));
    float a=mix(sinf(phase)+.23f*sinf(2*phase+.2f),sinf(phase2),weight);
    float b=.81f+.77f*n2(3.3f*x,2.08f*z)+.49f*n2(1.1f*x,.8f*z);
    return .0052f*a*b*freq;
}
inline float macroBase(float x,float z){
    if(shot==0){
        return .09f*z+.025f*fb(.99f*x+4,z+.62f,4)+.018f*n2(2.9f*x,2.9f*z);
    }
    return geomDune(x,z);
}
inline float terrain(float x,float z,float &ambient){
    float h=macroBase(x,z);
    ambient=1;
    float strength=shot==0?1:smooth(14,4,sqrtf(x*x+z*z));
    if(shot==3)strength=smooth(14,4,sqrtf(sq(x-shrineXZ.x)+sq(z-38)));
    if(shot==4)strength=smooth(14,5,sqrtf(sq(x-12)+sq(z-18)));
    if(strength>0){
        float delta=0;
        if(shot<3&&z<2.35f)delta=boot(x,z,ambient);
        h+=strength*(delta+ripple(x,z,1.f-.91f*sat((1-ambient)*4.4f))+.00046f*n2(226*x,227*z));
        ambient=mix(1.f,ambient,strength);
    }
    return h;
}
struct SandMap{
    vector<float> xs,zs;
    int stride;
    int find(float p,const vector<float>& vs)const{
        int lo=0,hi=stride-1;
        while(hi-lo>1){int m=(hi+lo)/2;if(vs[m]<p)lo=m;else hi=m;}
        return lo;
    }
    float sample(float x,float z)const{
        int i=find(x,xs),j=find(z,zs);
        float u=sat((x-xs[i])/(xs[i+1]-xs[i]));
        float v=sat((z-zs[j])/(zs[j+1]-zs[j]));
        const Vertex* ptr=world.verts.data()+i+j*stride;
        return mix(mix(ptr[0].p.y,ptr[1].p.y,u),mix(ptr[stride].p.y,ptr[stride+1].p.y,u),v);
    }
    static constexpr int size=1024;
    float sx,sz,x0,z0;
    vector<float> lut;
    void init(int n){
        stride=n+1;xs.resize(stride);zs.resize(stride);
        for(int i=0;i<stride;i++){xs[i]=world.verts[i].p.x;zs[i]=world.verts[stride*i].p.z;}
        float width=shot==0?4.f:shot==4?48.f:126.f;
        x0=(shot==4?17.f:0.f)-.5f*width;z0=shot==0?-4:shot==4?-2:-17;
        sx=size/width;sz=size/(width*1.08f);lut.resize(size*size);
        #pragma omp parallel for
        for(int j=0;j<size;j++)for(int i=0;i<size;i++)lut[i+j*size]=sample(x0+i/sx,z0+j/sz);
    }
    float h(float x,float z)const{
        x=(x-x0)*sx;z=(z-z0)*sz;
        int i=int(x),j=int(z);
        if(i<0||i>=size-1||j<0||j>=size-1)return -50;
        const float* p=lut.data()+j*size+i;
        return mix(mix(p[0],p[1],x-i),mix(p[size],p[size+1],x-i),z-j);
    }
} crust;
void ground(){
    int n;
    if(shot==0)n=quality?1320:900;
    else n=quality?1450:891;
    V centre=V{0,0,-1.8f};
    if(shot==3)centre={shrineXZ.x,0,38};
    if(shot==4)centre={12,0,18};
    auto mapCoord=[&](float t,bool z){
        float u=fabsf(t),s=t>0?1:-1;
        if(shot==0)return s*((z?2.12f:1.26f)*u+6.f*powf(u,9));
        float range=z?(t>0?345:86):210;
        float k=shot==2?.8f:1.f;
        return s*(10.f*u/k+46.f*u*u*u+range*powf(u,7));
    };
    int start=world.verts.size(),stride=n+1;
    world.verts.resize(start+stride*stride);
    #pragma omp parallel for schedule(static)
    for(int j=0;j<=n;j++){
        float z=centre.z+mapCoord(2.f*j/n-1,true);
        for(int i=0;i<=n;i++){
            float x=centre.x+mapCoord(2.f*i/n-1,false);
            float ao;
            float h=terrain(x,z,ao);
            world.verts[start+i+j*stride]={V(x,h,z),Y,ao,1.f};
        }
    }
    world.joinGrid(start,n,n,SAND);
    crust.init(n);
}
inline float ridge(float z){
    return 68.5f-.052f*z+8.5f*sinf(.079f*z+.56f)-16.8f*gauss((z-109.f)/17);
}
inline float opening(float z){
    return 14.6f+4.8f*sinf(.085f*z+1.11f)+6.f*n2(z*.071f,.17f)+5.7f*gauss((z-52.f)/14.f);
}
inline V ceiling(int side,float f,float z){
    float rim=ridge(z)+side*opening(z);
    float w=.5f+.5f*sinf(.041f*z+side);
    float y=73+11.f*w+4.f*n2(.063f*z,side)+6.5f*sinf(.014f*z)+13.f*f;
    float x=rim+side*f*230;
    y-=.0014f*sq(x-ridge(z))+.038f*fabsf(x-ridge(z));
    V p={x,y,z};
    p+=V(1,-1,.33f)*fb3(p*.085f,4)*2.1f;
    return p;
}
void vault(){
    for(int k:{-1,1}){
        constexpr int nx=153,nz=359;
        int a=world.verts.size();
        for(int j=0;j<=nz;j++)for(int i=0;i<=nx;i++){
            float z=-80+460.f*j/nz;
            float t=(float)i/nx;
            V p=ceiling(k,t*t,z);
            world.v(p,V(),.58f+.39f*smooth(.22f,0.f,t),1);
        }
        world.joinGrid(a,nx,nz,BASALT);
        int rim=world.verts.size();
        for(int j=0;j<=nz;j++)for(int i=0;i<=24;i++){
            float z=-80+460.f*j/nz,t=(float)i/24;
            V p=ceiling(k,0,z);
            p.y+=21*t;
            p.x+=k*(t*7.f+t*2*fb3(p*.16f)+.5f*sinf(t*19));
            world.v(p);
        }
        world.joinGrid(rim,24,nz,BASALT);
    }
}
void buttress(V root,float radius,float thick,float tilt,float shear,float roll,float topH,float erosion,float overhang,int seed){
    Rng rng(seed);
    float tint=rng(.73f,1.07f);
    int nx=72,ny=137;
    V U=X*cosf(roll)+Z*sinf(roll), T=Z*cosf(roll)-X*sinf(roll);
    int k=world.verts.size();
    for(int j=0;j<=ny;j++){
        float y=mix(root.y,topH+9,(float)j/ny);
        float q=smooth(topH*.36f,topH*1.13f,y)*smooth(34,74,topH),r=smooth(root.y+17,root.y,y);
        float x0=tilt*y+overhang*q*q;
        float scale=.89f+.38f*r+q*q*.76f;
        V base=V(root.x+x0,y,root.z+shear*y);
        for(int i=0;i<=nx;i++){
            float s=tau*i/nx;
            float a=cosf(s),b=sinf(s);
            float u=std::copysign(powf(fabsf(a),.46f),a),v=std::copysign(powf(fabsf(b),.46f),b);
            float flutes=powf(.5f+.5f*cosf(14*s+.22f),5.f);
            float wave=.5f+.5f*sinf(y*.16f+seed);
            float seat=1+.022f*wave+.026f*smooth(.84f,1.f,sinf(.41f*y+.2f));
            V p=base+U*(u*radius*scale*seat)+T*(v*thick*(scale+.13f*q)*seat);
            V n=unit(U*cube(a)+T*cube(b));
            float patina=fb3(p*V(.39f,.19f,.38f),4);
            float wear=.68f*fb3(p*V(.158f,.037f,.158f),3)+.37f*patina;
            p+=n*(wear*erosion-flutes*.8f);
            world.v(p,V(),1-.17f*flutes,tint*(1+.19f*patina));
        }
    }
    world.joinGrid(k,nx,ny,SCORIA);
    for(int i=k;i<int(world.verts.size());i++)world.verts[i].n=-world.verts[i].n;
}
void stones(){
    // Fallen gallery seats and the broken ribs holding the crown.
    Rng r(613);
    for(int i=0;i<13;i++){
        float z=-9+i*26.f+r(-3,3);
        float x=-41.f-17.f*cosf(z*.039f)+r(-6,6);
        buttress({x,-12,z},r(8,14),r(6,9),r(.03f,.24f),r(-.13f,.11f),r(-.38f,.35f),87,2.7f,19,31*i+11);
        float rightX=69.f+.18f*z+14.f*cosf(.052f*z)+r(-5,5);
        buttress({rightX,-13,z+5},r(8,14),r(6,10),r(.65f,.8f),r(-.14f,.18f),r(-.16f,.36f),88,2.2f,24,21*i+761);
        for(int side:{-1,1}){
            buttress({side*r(161.f,192.f),-17,z},r(19,27),r(17,21),-side*.13f,.04f,r(-.5f,.4f),86,5.8f,5,41*i+side+55);
        }
    }
    for(int i=-3;i<=3;i++)buttress({i*33.f,-30,206.f+i*14.1f},25.f,21.f,.09f,.03f,i*.21f,101,5,8,214+i);
    buttress({-21,-15,22},5.1f,4.6f,.04f,.24f,.4f,85,1.6f,23,864);
    buttress({44,-12,113},7.7f,6.4f,-.04f,.13f,.42f,91,1.5f,11,811);
    buttress({-64,-18,141},6.1f,8.8f,-.07f,.13f,.12f,85,1.9f,11,677);
    buttress({-6,-14,147},10.2f,11.3f,.053f,.025f,-.12f,60,2.7f,-4,947);
    buttress({22,-14,112},5.3f,5.2f,.077f,.09f,.18f,24,3.6f,2,722);
    buttress({49,-17,80},7.1f,9.4f,.13f,-.08f,.31f,23,2.9f,1,1638);
    buttress({-48,-20,158},15,11,.14f,-.05f,.36f,87,2.5f,22,133);
}

