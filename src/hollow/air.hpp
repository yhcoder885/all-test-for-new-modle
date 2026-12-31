#pragma once
#include "lens.hpp"
// The same light-space depth image illuminates volume cells and surface vertices.
// Local geometry additionally casts ray-traced shadows over grains and leaves.
// Sagging vault ribs act as sun flags, each slit has the same footprint
// on the moving dust and on the surfaces behind it.
inline float apertureGaps(V p){
    float u=p.x-.743f*p.y;
    float v=p.z-.680f*p.y;
    float e=u-.092f*v+1.86f*sinf(v*.083f-.62f)+.61f*n2(v*.36f,5.72f);
    
    float beam0=smooth(5.6f,2.9f,fabsf(e+12.7f));
    float beam1=smooth(2.6f,1.74f,fabsf(e-1.54f));
    float beam2=smooth(1.48f,.84f,fabsf(e+4.26f));
    float beam3=smooth(4.1f,3.22f,fabsf(e-10.4f));
    float local=smooth(16,29,v);
    float gather=.48f+.41f*max(beam2,beam1)+.21f*beam3;
    return mix(gather,.042f+.958f*max(max(beam0,beam1),max(beam2,beam3)),local);
}
struct SolarMap{
    int size;
    float scale;
    vector<float> depth;
    void init(){
        size=quality?2730:1650;
        scale=size/340.f;
        depth.assign(size*size,-999);
        #pragma omp parallel for schedule(dynamic,4)
        for(int j=0;j<size;j++)for(int i=0;i<size;i++){
            float x=(i-size*.5f)/scale-42.f,y=(j-size*.5f)/scale-20.f;
            V start=side*x+top*y+sun*460;
            Hit h;h.d=820;
            if(world.cast(start,-sun,h))depth[j*size+i]=460-h.d;
        }
    }
    // A signed, continuously filtered pupil visibility for surfaces.
    // A slope bias close to the receiver avoids shadow acne on a sand grain.
    float sunDisk(V p)const{
        float x=(dot(p,side)+42.f)*scale+size*.5f;
        float y=(dot(p,top)+20.f)*scale+size*.5f;
        float proj=dot(p,sun);
        int i=int(x),j=int(y);
        if(i<12||i>=size-13||j<12||j>=size-13)return 0;
        float energy=0;
        constexpr float radius=1.13f;
        for(int n=0;n<16;n++){
            static const array<V,16> pattern=[](){array<V,16> result;for(int m=0;m<16;m++){float phi=2.3999632f*m,r=sqrtf((m+.5f)/16.f);result[m]=V(cosf(phi),sinf(phi),0)*r;}return result;}();
            float u=x+pattern[n].x*radius*scale,v=y+pattern[n].y*radius*scale;
            int a=int(u),b=int(v);
            const float *h=&depth[a+b*size];
            float cutoff=proj+7.f;
            float lit=mix(mix(float(h[0]<cutoff),float(h[1]<cutoff),u-a),mix(float(h[size]<cutoff),float(h[size+1]<cutoff),u-a),v-b);
            energy+=lit;
        }
        return smooth(0.f,1.f,energy*(1.f/16))*apertureGaps(p);
    }
    float vis(V p)const{
        float i=(dot(p,side)+42.f)*scale+size*.5f;
        float j=(dot(p,top)+20.f)*scale+size*.5f;
        float k=dot(p,sun)+.14f;
        int ix=int(i),iy=int(j);
        if(ix<0||ix>=size-1||iy<0||iy>=size-1)return 0;
        const float* d=&depth[iy*size+ix];
        return mix(mix(float(d[0]<k),float(d[1]<k),i-ix),mix(float(d[size]<k),float(d[size+1]<k),i-ix),j-iy);
    }
} solar;
float macroBeam(V p){
    float u=p.x+.5f-.21f*(p.z+2)-.08f*clocktime;
    float v=p.z+2.24f-.21f*clocktime;
    float k=fb(p.x*1.6f-1.26f,p.z*1.27f+7.1f,3);
    float gain=smooth(.91f,.12f,fabsf(u+.18f*k))*(1-.84f*smooth(.20f,1.31f,fabsf(v+.17f*k)));
    return .038f+.962f*gain;
}
struct Air{
    V light;float trans=1;
};
inline Air mix(Air a,Air b,float t){return {mix(a.light,b.light,t),mix(a.trans,b.trans,t)};}
struct Strata{
    int nx,ny,nz,stride;
    float stretch,inverse;
    vector<Air> atmosphere;
    void scatter(const Cam& cam){
        stride=shot==0?6:shot==4?(quality?6:7):8;
        nx=(W+stride-1)/stride+1;ny=(H+stride-1)/stride+1;
        nz=quality?90:65;
        if(shot==4)nz=quality?89:65;
        if(shot==0)nz=quality?64:43;
        float far=shot==0?3.85f:shot==4?132:246;
        stretch=shot==0?.51f:shot==4?.64f:.105f;
        inverse=(nz-1)/logf(1.f+far*stretch);
        atmosphere.resize(nx*ny*nz);
        float travel=clocktime;
        #pragma omp parallel for schedule(dynamic,3)
        for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){
            Air cumulative;
            V dir=cam.ray(float(i*stride),float(j*stride));
            float mu=dot(dir,sun);
            float phase=.53f+.22f*sq(mu)+.39f*spow(1.f-.79f*mu,-1.42f);
            float shaft=.51f*phase;
            float start=0;
            float seed=randf((j*nx+i)*31+9278);
            Air* row=atmosphere.data()+(i+nx*j)*nz;
            row[0]=cumulative;
            V angular=mix(V(.009f,.013f,.026f),V(.013f,.021f,.035f),sat(.54f-dir.y));
            for(int k=1;k<nz;k++){
                float end=(expf(k/inverse)-1.f)/stretch;
                int samples=quality&&shot==4&&k>nz*3/5?2:1;
                float step=(end-start)/samples;
                for(int e=0;e<samples;e++){
                    float d=start+step*(e+.5f+(shot==0?.005f:.23f)*(seed-.5f));
                    seed=fract(seed+.618033989f);
                    V p=cam.eye+d*dir;
                    if(cumulative.trans<.0012f)continue;
                    if(shot==0){
                        float h=p.y-crust.h(p.x,p.z);
                        if(h<.315f&&h>-.023f){
                            V q=p+V(2.17f,.037f,.41f)*travel;
                            float a0=fb(q.x*1.3f,q.z*4.1f+.6f*travel,3);
                            float a1=n3(q*V(2.3f,19.f,8.f));
                            float gust=.18f+1.14f*gauss((travel-.82f)/.44f)+1.36f*gauss((travel-2.13f)/.36f);
                            float lift=.033f+.051f*(a0+.64f)+.037f*a1;
                            float height=gauss((h-lift)/(.028f+.023f*gust));
                            float wisps=smooth(-.28f,.45f,a0+.42f*a1);
                            float ext=gust*height*(.077f+1.62f*wisps)*smooth(-.02f,.011f,h);
                            float transmission=expf(-ext*step);
                            V col=V(.68f,.458f,.228f)*(.24f+macroBeam(p)*(.61f+.59f*a0+.28f*a1));
                            cumulative.light+=col*((1-transmission)*cumulative.trans);
                            cumulative.trans*=transmission;
                        }
                        continue;
                    }
                    float openness=solar.vis(p)*apertureGaps(p);
                    float catchLight=smooth(102.f,68.f,p.y);
                    float canyonDensity=.0038f+.0029f*smooth(21.f,-1.f,p.y);
                    float m=n3(p*V(.039f,.11f,.059f)+V(.39f*travel,0,.024f*travel));
                    float wind=n3(p*V(.086f,.39f,.12f)+V(.91f*travel,.031f*travel,.15f*travel));
                    float thick=max(.22f,1.f+1.32f*m+.48f*wind);
                    float curtain=1.01f*gauss((p.y-4.5f)/3.1f)*smooth(.08f,.52f,wind+.34f*m);
                    float drift=0;
                    if(p.y<12.f&&d<88.f){
                        float h=p.y-crust.h(p.x,p.z);
                        if(h<3.6f&&h>-.3f){
                            float speed=shot==4?10.42f:4.47f;
                            V q=p+V(speed,.065f,.72f)*travel;
                            float a=fb(.28f*q.x,.78f*q.z,3);
                            float b=n3(q*V(.61f,2.43f,1.32f));
                            float wisps=smooth(-.36f,.48f,a+.61f*b+.32f*wind);
                            float lift=.18f+.29f*(a+.4f)+.28f*b;
                            float bar=.12f+.46f*sat(.65f+wind);
                            drift=(.10f+.74f*wisps)*gauss((h-lift)/bar)*smooth(-.28f,.05f,h);
                            drift*=shot==1?.091f:shot==2?.091f:shot==3?.13f:.27f;
                        }
                    }
                    float dust=0;V dustColor;
                    if(shot==4){
                        float t=timecode;
                        V u=p+V(13.3f,.24f,10.8f)*(t-1.47f);
                        float m0=fb3(u*V(.072f,.132f,.079f),3);
                        float m1=fb3((u+V(m0,2*m0,3*m0))*V(.326f,.445f,.242f),quality?4:3);
                        float m2=n3((u+V(m1*.72f,0,.44f*m1))*V(.76f,2.7f,1.78f));
                        float height=crust.h(p.x,p.z);
                        float rise=p.y-max(-2.f,height);
                        float wall=38.7f-24.13f*t-(p.x-12.6f)*1.21f-(p.z-17.f)*.574f+.77f*(p.y-1.1f)
                                    +7.24f*m0+2.91f*m1+.75f*m2+2.3f*wind;
                        float veil=smooth(4.1f,-.4f,wall)*smooth(37,7,p.y);
                        float curl=gauss((wall-2.37f)/1.73f)*smooth(21,7,p.y);
                        float filament=smooth(-.32f,.38f,.78f*m1+.35f*m2+.48f*m0);
                        float after=smooth(.04f,-4.f,wall);
                        float density=(.25f+.64f*filament+.41f*after)*veil+curl*(.083f+.16f*filament);
                        dust=density*smooth(-.28f,.18f,rise);
                        float back=(.15f+.84f*sat((p.y+.41f)/7.f))*(.51f+.74f*m0+.36f*m1+.41f*filament);
                        float albedo=.27f+.57f*filament+.38f*wind+.17f*m2;
                        V body=V(.057f,.044f,.029f)*(.48f+albedo)+V(.298f,.199f,.119f)*back;
                        V fringe=V(.58f,.39f,.22f)*(.29f+.56f*filament+.57f*back);
                        float impact=smooth(1.53f,2.2f,t);
                        V close=mix(V(.33f,.24f,.164f),V(.13f,.122f,.107f),smooth(1.79f,2.93f,t));
                        float grit=n3(V(25.f,31.f,43.f)*u*.36f);
                        close*=max(.22f,.92f+.57f*m0+.96f*m1+.39f*m2+.74f*grit);
                        close*=.91f+.45f*wind;
                        dustColor=mix(body+fringe*(.83f*curl),close,impact);
                    }
                    float ext=(canyonDensity*thick+.012f*curtain)*catchLight*(.072f+.92f*smooth(8.f,45.f,d))+dust;
                    V scatterCol=angular*(.87f+.37f*sat((31-p.y)*.05f))+
                         (V(1.f,.821f,.608f)*shaft)*(openness+.013f*catchLight);
                    if(shot==4)scatterCol=mix(scatterCol,dustColor,dust/max(.00001f,ext));
                    if(drift>0){
                        V tint=V(.61f,.402f,.201f)*(.089f+.69f*openness+.07f*wind);
                        scatterCol=mix(scatterCol,tint,drift/(drift+ext+.00001f));
                        ext+=drift;
                    }
                    float transmission=expf(-ext*step);
                    cumulative.light+=scatterCol*((1-transmission)*cumulative.trans);
                    cumulative.trans*=transmission;
                }
                row[k]=cumulative;
                start=end;
            }
        }
    }
    Air sample(float x,float y,float depth)const{
        x/=stride;y/=stride;
        float z=min(nz-1.001f,logf(1.f+depth*stretch)*inverse);
        int i=min(nx-2,max(0,int(x))),j=min(ny-2,max(0,int(y))),k=max(0,int(z));
        x-=i;y-=j;z-=k;
        const Air* p=atmosphere.data()+(j*nx+i)*nz+k;
        auto f=[&](int n){return mix(p[n],p[n+1],z);};
        return mix(mix(f(0),f(nz),x),mix(f(nx*nz),f((nx+1)*nz),x),y);
    }
} air;

