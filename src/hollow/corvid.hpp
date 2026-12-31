#pragma once
#include "air.hpp"
// Two shutter samples drive real time-varying triangles. All feathers on a bird
// share the same frame, but the wrist follows the shoulder with a small delay.
struct Raven{
    V root,target;
    float start,crossTime,speed,scale,seed,sidewalk;
    int group;
    V path(float absolute)const{
        float t=absolute-start;
        if(group==0){
            float dt=max(.0f,t),flight=dt-.30f*(1-expf(-3.33f*dt));
            V out=unit(V(-.7f+sidewalk*.73f,0,-1.f));
            V p=root+out*(flight*speed);
            p+=V(-.36f+.21f*sidewalk,0,-.13f)*(flight*flight);
            p.x+=.75f*sinf(dt*2.9f+seed)*smooth(0.f,.86f,dt);
            p.y+=1.67f*(1-expf(-2.1f*dt))+.84f*flight+.65f*sinf(2.1f*dt+seed)*smooth(0.f,.91f,dt);
            return p;
        }
        if(group==1){
            float dt=absolute-crossTime;
            float approach=1.68f*smooth(1.46f,.14f,absolute);
            V p=target+V(-.89f,.047f*sidewalk,-.39f)*speed*dt;
            p.x+=approach*18.f+1.37f*(sinf(1.37f*dt+seed)-sinf(seed));
            p.y+=.43f*(sinf(3.2f*dt+seed)-sinf(seed))+.31f*dt*dt;
            p.z+=.46f*dt*dt+.4f*(cosf(2.6f*dt+seed)-cosf(seed));
            return p;
        }
        if(group==2){
            float dt=absolute-crossTime;
            float turn=sidewalk*.51f;
            V p=target+V(-cosf(turn),.11f*sinf(seed),sinf(turn))*speed*dt;
            p.y+=.67f*dt*dt+.15f*(cosf(4.1f*dt+seed)-cosf(seed));
            p.z+=.32f*dt*dt+.36f*(sinf(2.7f*dt+seed)-sinf(seed));
            return p;
        }
        float dt=absolute-crossTime;
        V p=target+V(-.934f,.20f+.07f*cosf(seed),.058f)*speed*dt;
        p.x+=42.f*smooth(1.86f,.0f,absolute)+1.33f*cosf(1.56f*dt+.3f*seed);
        p.y+=.68f*sinf(1.6f*dt+seed)+1.25f*sinf(.49f*dt+.18f*seed);
        p.z+=1.71f*sinf(1.35f*dt+seed);
        return p;
    }
    void model(Mesh& mesh,float time,int detail)const{
        V pos=path(time);
        V dir=unit(path(time+.014f)-path(time-.014f));
        float open=1;
        float phase=seed+time*tau*(4.11f+.31f*sidewalk);
        if(group==0){
            float t=time-start;
            open=smooth(-.056f,.212f,t);
            phase=(t+.073f)*tau*(4.41f+.35f*sidewalk)+.36f*seed;
            V perch=unit(V(-.83f+.27f*sidewalk,.53f,-.57f));
            dir=unit(mix(perch,dir,smooth(0,.31f,t)));
            pos.y+=.037f*sinf(phase)*open;
        }else pos.y+=.021f*sinf(phase);
        float bank=(.52f*sinf(1.98f*time+seed)+.22f*sidewalk+.14f*cosf(.39f*seed))*open;
        V right=rotate(unit(cross(Y,dir)),dir,bank);
        V up=cross(dir,right);
        V F=dir*scale,U=up*scale,R=right*scale;
        auto point=[&](float x,float y,float z){return pos+R*x+U*y+F*z;};
        // Rings for the thorax, throat and heavy corvid bill.
        int sides=detail==2?10:(detail?7:5);
        auto oval=[&](float z0,float y0,float a,float b,float c,int mat,float tint){
            int rows=detail==2?7:4;
            int base=mesh.verts.size();
            for(int j=0;j<=rows;j++){
                float el=pi*float(j)/rows;
                for(int i=0;i<sides;i++){
                    float t=tau*i/sides, y=sinf(el)*cosf(t),x=sinf(el)*sinf(t);
                    V p=point(x*a,y0+b*y,z0+c*cosf(el));
                    V n=unit(R*(x/a)+U*(y/b)+F*(cosf(el)/c));
                    mesh.v(p,n,1,tint*(.9f+.11f*y));
                    if(j>0){
                        int a=base+sides*(j-1)+i,b=base+sides*(j-1)+(i+1)%sides;
                        mesh.quad(a,b,b+sides,a+sides,mat);
                    }
                }
            }
        };
        oval(-.012f,-.006f,.062f,.069f,.157f,BIRD,.87f);
        oval(.121f,.034f,.051f,.055f,.077f,BIRD,1.15f);
        int bill=mesh.verts.size();
        mesh.v(point(-.028f,.031f,.168f));
        mesh.v(point(.028f,.031f,.168f));
        mesh.v(point(0,.056f,.173f));
        mesh.v(point(0,.019f,.247f));
        mesh.v(point(0,.010f,.174f));
        mesh.tri(bill,bill+2,bill+3,BEAK);mesh.tri(bill+1,bill+3,bill+2,BEAK);
        mesh.tri(bill,bill+3,bill+4,BEAK);mesh.tri(bill+1,bill+4,bill+3,BEAK);
        if(detail==2)for(int side:{-1,1})mesh.stick(point(.049f*side,.045f,.139f),point(.055f*side,.045f,.139f),.007f,.005f,6,EYE);
        auto feather=[&](V a,V b,V width,float tint,float bend){
            int j=mesh.verts.size();
            V m=mix(a,b,.57f)+U*bend;
            mesh.v(a-width*.76f,V(),.76f,tint*.82f);mesh.v(a+width*.76f,V(),.81f,tint*.76f);
            mesh.v(m-width,V(),1,tint);mesh.v(m+width,V(),1,tint*.96f);
            mesh.v(b-width*.34f,V(),1,tint*1.13f);mesh.v(b+width*.45f,V(),1,tint*1.08f);
            mesh.quad(j,j+1,j+3,j+2,FEATHER);mesh.quad(j+2,j+3,j+5,j+4,FEATHER);
        };
        float fan=.53f+.33f*open+.17f*cosf(phase);
        for(int i=-3;i<=3;i++){
            float u=i/3.f;
            feather(point(.024f*u,.001f,-.084f),point(.091f*u*fan,.023f+.024f*cosf(phase)*open,-.303f+.038f*u*u),
                    R*.022f,.85f+.042f*i,.006f);
        }
        for(int side:{-1,1}){
            float q=phase+.084f*side;
            float glide=(group==0?.14f:.67f)*smooth(.28f,.84f,sinf(time*4.6f+seed*.251f));
            float downstroke=(1-glide);
            float humerus=.072f+1.07f*sinf(q)*downstroke+side*.086f*sinf(1.28f*time+seed);
            float forearm=.02f+1.15f*sinf(q-.32f)*downstroke;
            float wrist=.07f+1.28f*sinf(q-.68f)*downstroke;
            float bend=.5f+.5f*cosf(q-.17f);
            float folding=downstroke*bend;
            V s=R*float(side);
            V shoulder=pos+s*.041f+U*.027f+F*.042f;
            V elbow=shoulder+(s*cosf(humerus)+U*sinf(humerus))*(.118f*open)-F*(.051f+.061f*(1-open));
            V carpal=elbow+(s*cosf(forearm)+U*sinf(forearm))*(.119f*open)+F*(.09f*open-.061f*(1-open));
            V outward=(s*cosf(wrist)+U*sinf(wrist))*(.61f+.39f*open);
            V rear=-F+U*(.13f*cosf(q)*open);
            V armpit=pos+s*.035f-F*.107f;
            V elbowTrailing=elbow+rear*.12f;
            V carpalTrailing=carpal+rear*.183f;
            int startW=mesh.verts.size();
            mesh.v(shoulder);mesh.v(elbow);mesh.v(carpal);
            mesh.v(armpit);mesh.v(elbowTrailing);mesh.v(carpalTrailing);
            mesh.quad(startW,startW+1,startW+4,startW+3,FEATHER);
            mesh.quad(startW+1,startW+2,startW+5,startW+4,FEATHER);
            int rows=detail==0?4:9;
            for(int i=0;i<rows;i++){
                float t=(i+.5f)/rows;
                V p=mix(shoulder,carpal,t)-F*(.047f*sinf(t*pi));
                V a=mix(armpit,carpalTrailing,t);
                V b=a+rear*(.015f+.014f*sinf(2.37f*i+seed));
                feather(p,b,(carpal-shoulder)*(.71f/rows),.72f+.22f*fract(.38f*i+seed),.011f);
            }
            int prim=detail?10:7;
            for(int i=0;i<prim;i++){
                float t=(float)i/(prim-1);
                float sweep=.45f*folding+.071f;
                float span=(.11f+.147f*powf(1.f-t,.59f))*(.97f+.11f*sinf(pi*t*1.94f))*(1-.12f*folding);
                V a=carpal+rear*(.069f*t);
                V b=carpal+outward*(span*open)+rear*((.011f+.204f*t+sweep*.14f)*open+.114f*(1-open));
                b+=U*(.021f*cosf(q-1.7f)*open*t+.004f*sinf(i*2.12f));
                V edge=rear*((.013f+.01f*t)*(10.f/prim))+outward*(.009f+.014f*t);
                feather(a,b,edge,.73f+.27f*fract(i*.358f+seed),.011f*cosf(q));
            }
        }
    }
};
vector<Raven> flock;
Mesh wingEnd;
vector<unsigned char> birdTiles; int ntile;
void gather(){
    Rng rng(44710);
    for(int i=0;i<23;i++){
        float x=shrineXZ.x+rng(.6f,4.4f),z=shrineXZ.z+rng(.8f,2.1f);
        if(i%5==0)x=shrineXZ.x-4.33f;
        Raven a;
        a.root=V(x,macroBase(x,z)+rng(2.9f,6.77f),z);
        a.start=.31f+.68f*rng();a.speed=rng(5.15f,9.71f);a.crossTime=0;
        a.scale=rng(.79f,1.12f);a.seed=999*rng();a.sidewalk=rng.pm();a.group=0;flock.push_back(a);
    }
    for(int i=0;i<53;i++){
        Raven a;a.group=1;a.start=0;a.crossTime=rng(1.61f,4.48f);
        float z=rng(6.3f,22.3f);
        Cam c=take(a.crossTime);
        a.target=c.eye+c.forward*z+c.up*rng(-.28f,.25f)*z;
        a.speed=rng(7.6f,12.8f);a.scale=rng(.77f,1.15f);
        a.seed=183*rng();a.sidewalk=rng.pm();flock.push_back(a);
    }
    constexpr float beats[8]={1.72f,2.06f,2.39f,2.56f,2.99f,3.39f,3.57f,3.92f};
    constexpr float height[8]={.14f,-.10f,.18f,.033f,-.17f,.12f,-.055f,.13f};
    constexpr float ranges[8]={4.9f,5.4f,4.6f,3.8f,5.7f,4.2f,2.65f,4.3f};
    for(int i=0;i<8;i++){
        Raven a;a.group=2;a.start=0;a.crossTime=beats[i];
        float d=ranges[i];Cam c=take(a.crossTime);
        a.target=c.eye+c.forward*d+c.up*(height[i]*d);
        a.speed=rng(7.31f,11.77f);a.sidewalk=rng.pm();a.seed=761*rng();a.scale=rng(.93f,1.16f);flock.push_back(a);
    }
    for(int i=0;i<159;i++){
        Raven a;a.group=3;a.start=0;a.crossTime=rng(1.71f,6.9f);
        float x=rng(-6.f,9.f),z=rng(56,88);
        float y=17.f+.142f*(z-56)+3.3f*sinf(x*.18f)+rng(-2.7f,4.6f);
        a.target={x,y,z};a.speed=rng(7.3f,11.3f);a.sidewalk=rng.pm();a.seed=856*rng();a.scale=rng(.83f,1.13f);flock.push_back(a);
    }
}
float shutterSec(){return .338f/fps;}
void animateFlock(const Cam& cam){
    wings.reset();wingEnd.reset();
    if(shot!=3)return;
    if(flock.empty())gather();
    ntile=(W+7)/8;
    birdTiles.assign(ntile*((H+7)/8),0);
    for(const auto& a:flock){
        V p=a.path(timecode),q=cam.screen(p);
        if(q.z<.10f)continue;
        float pad=cam.focal*1.4f/q.z;
        if(q.x< -pad||q.x>W+pad||q.y< -pad||q.y>H+pad)continue;
        float radius=cam.focal*(.595f*a.scale+.5f*a.speed*shutterSec()+.08f)/max(.36f,q.z-.42f)+2;
        for(int y=max(0,int((q.y-radius)/8));y<=min((H-1)/8,int((q.y+radius)/8));y++)
        for(int x=max(0,int((q.x-radius)/8));x<=min((W-1)/8,int((q.x+radius)/8));x++)birdTiles[y*ntile+x]=1;
        int detail=q.z<8?2:q.z<23?1:0;
        a.model(wings,timecode-shutterSec()*.5f,detail);
        a.model(wingEnd,timecode+shutterSec()*.5f,detail);
    }
    wings.commit(true,&wingEnd);
}
V ravenColor(Hit h,V d){
    float mu=sat(dot(h.n,sun));
    float rim=spow(1.f-sat(-dot(h.n,d)),3);
    float shine=spow(dot(unit(sun-d),h.n),24.f);
    V ink=h.mat==FEATHER?V(.009f,.012f,.017f):V(.006f,.008f,.012f);
    V light=ink*(.37f+.89f*mu)*h.tint+V(.12f,.10f,.078f)*(rim*.15f+shine*.49f)*h.tint;
    if(h.mat==EYE)light+=V(.29f,.264f,.22f)*shine;
    return light;
}

