#pragma once
#include "corvid.hpp"
// Ballistic grains. Particle lifts and impacts use measured positions on the
// terrain for both ends of every hop. Falling motes are a slower independent layer.
struct Grit{
    V pos,velocity;
    float r,gain;
};
struct Saltation{
    vector<Grit> dust;
    void update(){
        dust.clear();
        Rng rng(712803);
        float t=timecode;
        int count=shot==0?28600:shot==4?76000:shot==2?32200:26100;
        float gust=shot==0?.19f+.72f*gauss((t-.81f)/.38f)+1.11f*gauss((t-2.08f)/.33f):
                   shot==4?.16f+.91f*smooth(.18f,1.73f,t):.62f+.21f*sinf(t*3);
        for(int i=0;i<count;i++){
            float x0,z0,range,spread;
            if(shot==0){x0=-.68f;z0=-2.22f;range=2.8f;spread=2.34f;}
            else if(shot==1){x0=.1f;z0=-.54f;range=12;spread=13;}
            else if(shot==2){x0=-8.f;z0=23;range=46;spread=64;}
            else if(shot==3){x0=-9.f;z0=41.f;range=12;spread=13;}
            else{x0=12.f;z0=22.2f;range=12.f;spread=18;}
            float wind=shot==0?1.44f:shot==4?9.f:4.8f;
            float speed=wind*rng(.68f,1.65f);
            float span=rng(.086f,.373f)*(shot==0?.69f:1.43f);
            float phase=rng();
            float cycle=t/span+phase;
            float f=fract(cycle),start=(floorf(cycle)-phase)*span;
            float x=x0+spread*(fract(rng()-start*speed/spread)-.5f);
            float z=z0+range*rng.pm();
            float zSpeed=-.125f*speed+.26f*rng.pm();
            float vx=-speed;
            float h0=crust.h(x,z),h1=crust.h(x+vx*span,z+zSpeed*span);
            if(h0<-14||h1<-14)continue;
            float vis=mix(.18f,1.f,smooth(.0f,.29f,f))*smooth(1,.76f,f);
            float h=mix(h0,h1,f)+.5f*9.81f*f*(1-f)*span*span;
            V pos={x+vx*span*f,h,z+zSpeed*span*f};
            V velocity={vx,(h1-h0)/span+.5f*9.81f*(1.f-2.f*f)*span,zSpeed};
            float patch=n2((x+t*wind)/(.31f*spread),z/(.089f*range+1.e-4f));
            float bright=powf(rng(),3.9f);
            float strength=vis*gust*(.38f+2.8f*bright)*sat(.71f+1.34f*patch);
            strength*=smooth(.49f,.39f,fabsf((x-x0)/spread))*smooth(1.f,.92f,fabsf((z-z0)/range));
            float size=(shot==0?.00027f:.0017f)*(1.f+bright*.8f);
            if(shot==2)size*=2.42f;
            dust.push_back({pos,velocity,size,strength});
        }
        if(shot!=0){
            int motes=shot==4?59500:shot==2?27000:18800;
            V box=shot==2?V(54,32,39):shot==3?V(24,23,24):V(18,15,21);
            V center=shot==2?V(-7,12,14):shot==3?V(-8,13,41):shot==4?V(12,4,23):V(0,3,5);
            for(int i=0;i<motes;i++){
                V speed=V(-rng(.71f,1.29f),rng(-.25f,.13f),rng(-.41f,.32f))*(shot==4?11.8f:1.74f);
                if(shot==4)speed.z-=7.1f;
                float loft=shot==4?1.36f*sinf(t*3.4f+i*3.21f):0.f;
                float vertical=speed.y*t-(shot==4?.4f*cosf(3.4f*t+i*3.21f):0.f);
                float x=fract(rng()+speed.x*t/box.x),y=fract(rng()+vertical/box.y),z=fract(rng()+speed.z*t/box.z);
                speed.y+=loft;
                float a=rng()*tau;
                V pos=center+(V(x,y,z)-V(.5f))*box+V(.042f*sinf(t*4.8f+a),.17f*cosf(t*3+a),.092f*sinf(t*2.4f-a));
                float size=rng(.00031f,.0028f);
                float twinkle=.74f+.53f*sinf(t*5.2f+a);
                float gain=shot==4?(smooth(-.15f,1.35f,t)*.96f+.026f):.61f;
                gain*=smooth(.5f,.34f,fabsf(x-.5f))*smooth(.5f,.41f,fabsf(y-.5f))*smooth(.5f,.41f,fabsf(z-.5f));
                if(shot==4)size*=2.48f;
                dust.push_back({pos,speed,size,gain*twinkle*(.48f+1.5f*cube(rng()))});
            }
        }
    }
    void composite(const Cam& cam,vector<V>& hdr,const vector<float>& depths){
        for(const auto& grain:dust){
            V p=cam.screen(grain.pos);
            if(p.z<.19f||p.x< -42||p.x>W+42||p.y< -42||p.y>H+42)continue;
            float scale=cam.focal/p.z;
            V v=grain.velocity;
            float glow=shot==0?macroBeam(grain.pos):solar.vis(grain.pos)*apertureGaps(grain.pos);
            V tint=V(1,.78f,.47f)*((shot==4?.64f:.25f)+glow*(shot==0?2.7f:1.92f));
            float blur=shot==0?.006f:shot==4?.012f:shot==3?.014f:.008f;
            float coc=fabsf(1/cam.focus-1/p.z)*cam.focal*blur;
            float radius=grain.r*scale;
            float spot=sqrtf(.24f+.52f*radius*radius+.29f*coc*coc);
            float fade=1.0f;
            if(spot>7.5f){fade=smooth(13.f,7.5f,spot);spot=7.5f;}
            if(fade<=.002f)continue;
            V q=cam.screen(grain.pos+v*(shot==0?.43f/fps:.40f/fps));
            V delta=q-p;
            float len=sqrtf(sq(delta.x)+sq(delta.y));
            if(q.z<=.02f||len>1.2f*W)continue;
            int pieces=std::clamp(int(1+len/(spot*1.18f)),1,71);
            float radiance=fade*grain.gain*min(1.27f,radius*radius/(spot*spot))*(shot==0?.86f:shot==4?.71f:.49f);
            Air sky=air.sample(std::clamp(p.x,0.f,W-.01f),std::clamp(p.y,0.f,H-.01f),p.z);
            radiance*=shot==4?.075f+.925f*sky.trans:sky.trans;
            if(radiance<.001f)continue;
            V add=tint*(radiance/pieces);
            for(int j=0;j<pieces;j++){
                V pt=p+delta*((j+.5f)/pieces-.5f);
                int x0=max(0,int(pt.x-1.49f*spot)),x1=min(W-1,int(pt.x+1.49f*spot));
                int y0=max(0,int(pt.y-1.49f*spot)),y1=min(H-1,int(pt.y+1.49f*spot));
                for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
                    float d=(sq(pt.x-x-.5f)+sq(pt.y-y-.5f))/(spot*spot);
                    if(d>2.24f||depths[x+y*W]<pt.z)continue;
                    float weight=sq(1.f-.445f*d);
                    hdr[x+y*W]+=add*weight;
                }
            }
        }
    }
} saltation;

