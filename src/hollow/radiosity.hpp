#pragma once
#include "air.hpp"
// One diffuse bounce, at the physical vertices. Store an irradiance estimate
// on the static mesh so it follows the chisel marks without temporal noise.
namespace bake {
inline V reflectance(int mat){
    if(mat==SAND)return V(.68f,.44f,.23f);
    if(mat==STONE)return V(.39f,.3f,.22f);
    if(mat==SCORIA)return V(.24f,.19f,.15f);
    if(mat==BASALT)return V(.15f,.14f,.13f);
    return V(.051f,.046f,.027f);
}
void run(){
    size_t count=world.verts.size();
    vector<uint8_t> mats(count);
    for(const Tri& t:world.tris){
        mats[t.a]=mats[t.b]=mats[t.c]=t.mat;
    }
    vector<V> buffer(count);
    world.direct.assign(count,-1.f);
    #pragma omp parallel for schedule(dynamic,512)
    for(size_t i=0;i<count;i++){
        const auto& v=world.verts[i];
        if(dot(v.n,v.n)<.05f)continue;
        V n=v.n;
        if(mats[i]==BASALT)n=-Y;
        float normalBias=mats[i]==SAND?.00056f:.011f;
        float k=solar.sunDisk(v.p);
        world.direct[i]=k;
        if(k>0&&world.blocked(v.p+n*normalBias,sun,normalBias,5.1f))k*=.039f;
        k*=sat(dot(sun,n));
        buffer[i]=reflectance(mats[i])*V(1,.81f,.576f)*(1.44f*k);
    }
    vector<V> indirect(count);
    #pragma omp parallel for schedule(dynamic,128)
    for(size_t i=0;i<count;i++){
        const auto& v=world.verts[i];
        int mat=mats[i];
        bool fine=mat==STONE||mat==SCORIA||mat==SAND||mat==BASALT;
        if(!fine||v.p.z>180||fabsf(v.p.x)>115.f){indirect[i]={.047f,.05f,.058f};continue;}
        V n=v.n;
        if(mat==BASALT)n=-Y;
        V axis=onPlane(n),tangent=cross(n,axis);
        Rng rng(165494+i*7654);
        float phase=tau*rng();
        V p=v.p+n*(mat==SAND?.0009f:.023f);
        int rays=quality?(mat==SAND?3:6):(mat==SAND?2:3);
        V total;
        for(int j=0;j<rays;j++){
            float arg=phase+2.399963f*j;
            float r2=(j+rng())/rays;
            V d=n*sqrtf(1-r2)+(axis*cosf(arg)+tangent*sinf(arg))*sqrtf(r2);
            Hit hit;hit.d=135;
            if(world.cast(p,d,hit,mat==SAND?.00096f:.019f)){
                const Tri& tri=world.tris[hit.tri];
                V color=buffer[tri.a]*(1-hit.u-hit.v)+buffer[tri.b]*hit.u+buffer[tri.c]*hit.v;
                float transmission=expf(-hit.d*.016f);
                float shade=1.f-expf(-hit.d*(mat==SAND?7.3f:.55f));
                V bounce=color*(.68f*transmission*shade)+V(.044f,.047f,.056f)*(1-transmission);
                V local=reflectance(hit.mat)*V(.044f,.04f,.037f)*(.27f+.73f*shade);
                total+=local+bounce;
            }else{
                total+=V(.076f,.10f,.143f)+V(.087f,.094f,.13f)*sat(d.y);
            }
        }
        indirect[i]=total/float(rays);
    }
    // Neighbor diffusion is strictly within one connected mesh. No screen space
    // mixing, light never leaks across separate pillars or onto the sky.
    vector<uint8_t> adjacent(count,1);
    for(const auto& t:world.tris){
        adjacent[t.a]+=2;adjacent[t.b]+=2;adjacent[t.c]+=2;
    }
    for(int iter=0;iter<(quality?4:3);iter++){
        buffer=indirect;
        for(const auto& tri:world.tris){
            int a=tri.a,b=tri.b,c=tri.c;
            V sum=indirect[a]+indirect[b]+indirect[c];
            buffer[a]+=sum-indirect[a];buffer[b]+=sum-indirect[b];buffer[c]+=sum-indirect[c];
        }
        #pragma omp parallel for
        for(size_t i=0;i<count;i++)indirect[i]=buffer[i]/float(adjacent[i]);
    }
    swap(world.indirect,indirect);
}
}

