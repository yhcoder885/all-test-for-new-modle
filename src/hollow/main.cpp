// 天低处 • chapter II  2026
#include "corvid.hpp"
#include "radiosity.hpp"
#include "saltation.hpp"
V sky(V d){
    float k=sat(dot(sun,d));
    return V(.95f,.86f,.7f)*(.93f+powf(k,51.f)*4.f+powf(k,1040.f)*9.f);
}
V surface(Hit h,V p,V d,float pixel){
    V n=h.n;
    float occ=h.ao;
    float incidence=dot(n,sun);
    float visibility=0.f;
    if(incidence>0||h.mat==CYPRESS||h.mat==SEDGE){
        float eps=h.mat==SAND?.00045f:.0011f;
        if(shot==0){
            visibility=!world.blocked(p+n*eps,sun,.0005f);
            visibility*=macroBeam(p);
        }else{
            visibility=h.direct>=0.f?h.direct:solar.sunDisk(p);
            if(visibility>.001f){
                if(world.blocked(p+n*eps,sun,.0014f,5.f))visibility*=.038f;
            }
        }
    }
    float graze=1.f-sat(-dot(n,d));
    float horizontal=sat(.55f+.45f*n.y);
    float amb=(.69f+.31f*horizontal)*occ;
    V cold=V(.049f,.059f,.072f);
    V warm=V(.135f,.094f,.061f);
    V bounce=cold*amb+warm*(.53f*occ*(1-.48f*horizontal));
    V albedo;
    float sparkle=0.f;
    switch(h.mat){
        case SAND:{
            float a=n2(p.x*.42f,p.z*.35f),b=fb(p.x*3.14f,p.z*2.6f,3);
            float dRipple=1.f;
            if(shot!=0){
                float pitch=.267f*p.x+.926f*p.z;
                float windward=.921f*p.x-.34f*p.z;
                float v=.76f*sinf(.84f*pitch+.31f*a)+.55f*n2(.49f*windward,.61f*pitch);
                float phase=windward*18.9f+3.6f*v+.71f*sinf(3.1f*pitch+2.22f*v)+1.32f*fb(p.x*1.13f,p.z*1.27f,3);
                float sandw=cosf(phase)+.32f*cosf(2*phase+.21f);
                float belt=smooth(-.14f,.24f,n2(.23f*p.x,.31f*p.z+3.6f));
                dRipple=1+.108f*sandw*belt*smooth(.19f,.037f,pixel);
                float rippleNormal=.036f*sinf(phase)*belt;
                incidence+=rippleNormal;
            }
            float grain=n2(p.x*491.f,p.z*494.f)*smooth(.005f,.0007f,pixel)+
                  .62f*n2(p.x*96.f,p.z*95.f)*smooth(.022f,.002f,pixel)+.37f*n2(p.x*28.f,p.z*27.f)*smooth(.062f,.01f,pixel);
            albedo=V(.73f,.491f,.26f)*(.90f+.153f*a+.076f*b+.51f*grain)*dRipple;
            float directGloss=powf(sat(dot(unit(sun-d),n)),10.f);
            sparkle=(.009f+.051f*directGloss+.076f*powf(graze,4))*visibility;
            if(pixel<.012f)sparkle+=.91f*visibility*smooth(.36f,.5f,grain)*smooth(.004f,.00003f,pixel)*sat(n2(p.x*814.f,p.z*821.f)+.05f);
            bounce=V(.039f,.052f,.078f)*(.61f+.39f*horizontal)+V(.045f,.034f,.019f)*(.27f+.67f*(1-horizontal));
            bounce*=occ;
            if(shot==0)bounce+=V(.063f,.041f,.029f)*(.69f+.45f*sat(n.y)+.38f*macroBeam(p));
            else {
                bounce*=.44f;
                bounce+=h.indirect*.94f;
                bounce+=V(.016f,.008f,.003f)*(.48f+.8f*sat(n.y));
            }
            break;
        }
        case BASALT:case SCORIA:case STONE:{
            float k= h.mat==STONE?4.f:1.f;
            V q=p*V(.61f,.117f,.59f)*k;
            float base=fb3(q);
            float seams=n3(V(.234f*p.x,1.28f*(p.y+.19f*base),.092f*p.z)*k);
            float porous=fb3(p*(2.7f*k),3);
            float chips=n3(V(p.x*43.f,p.y*36.f,p.z*43.f)*k)*smooth(.12f,.012f,pixel);
            float slip=(p.y+.36f*seams+.15f*base+.058f*porous)*k*.69f;
            float fault=powf(max(0.f,cosf(tau*slip)),14.f);
            float roots=n3(V(6.3f*p.x,.37f*p.y,6.7f*p.z)*k);
            float lamina=sin((p.y+.084f*porous+.67f*base)*41.f);
            float weather=base*.59f+.19f*seams+.36f*porous+.48f*chips+.23f*roots-.237f*fault+.064f*lamina;
            float stain=smooth(-.22f,-.4f,base*.42f+seams-.03f);
            albedo=mix(V(.256f,.217f,.176f),V(.113f,.121f,.134f),stain)*max(.18f,.88f+weather);
            if(h.mat==BASALT)albedo*=.51f;
            if(h.mat==STONE)albedo*=1.5f;
            incidence=incidence+.23f*porous+.36f*chips;
            float plate=smooth(.15f,.41f,sinf((p.y+.11f*porous+.21f*seams)*11.3f));
            bounce*=.93f-.49f*smooth(20.f,83.f,p.y);
            float indirect=.61f+.5f*sat(n.x*.71f+n.y*.29f+.61f*porous+.31f);
            bounce*=indirect*(.91f+.14f*plate);
            bounce+=V(.13f,.083f,.046f)*smooth(12.f,2.f,p.y)*indirect;
            bounce*=1.f+.17f*chips+.18f*porous;
            if(h.mat==STONE)bounce+=V(.096f,.065f,.041f)*(.63f+.5f*indirect);
            bounce*=.39f;
            bounce+=h.indirect*1.32f;
            float glint=sat(dot(h.n,unit(sun-d))+.17f*chips+.13f*roots);
            sparkle=(.027f+.188f*visibility)*spow(glint,8.f)*sat(.63f+porous+.31f*base);
            float edge=spow(graze,4.7f)*sat(.45f+.48f*porous+.51f*roots);
            sparkle+=.064f*edge*smooth(96,24,h.d);
            break;
        }
        case CYPRESS:albedo=V(.072f,.093f,.037f);incidence=.1f+.55f*fabsf(incidence);break;
        case TIMBER:albedo=V(.128f,.071f,.028f)*(.86f+.66f*n3(p*V(48,3,42)));break;
        case SEDGE:albedo=V(.45f,.29f,.12f);incidence=.34f+.59f*fabsf(incidence);break;
        case TWIG:albedo=V(.104f,.066f,.034f);break;
        default:albedo=V(.055f,.049f,.046f);
    }
    V sunColor{1.f,.813f,.577f};
    if(shot==4)visibility*=1.f-.89f*smooth(.35f,1.3f,timecode);
    return (albedo*h.tint)*(bounce+sunColor*(max(0.f,incidence)*visibility*(shot?1.92f:1.42f)))+sunColor*sparkle;
}
inline V tonemap(V c){
    // Saturation-preserving photographic shoulder with desaturation near clipping.
    c*=1.08f;
    float Y=luma(c);
    float shoulder=(.082f+Y*1.93f)/(.209f+Y*(1.08f+Y*2.02f));
    V rgb=c*shoulder;
    float k=luma(rgb);
    rgb=mix(rgb,V(k),.075f+.58f*smooth(.55f,1.f,k));
    rgb=clamp(rgb,0.f,1.f);
    return V(powf(rgb.x,.461f),powf(rgb.y,.461f),powf(rgb.z,.461f))*.98f+V(.012f,.015f,.022f);
}
// Integrate the resolving power of a small cinema lens with the physical
// motion from a pair of camera poses. Bilateral rejection preserves occlusions
// and never drags the near dune across a distant silhouette.
void lensIntegrate(const Cam& cam,vector<V>& hdr,const vector<float>& depths){
    if(!quality)return;
    Cam earlier=take(timecode-.22f/fps),later=take(timecode+.22f/fps);
    vector<V> resolved(W*H);
    #pragma omp parallel for schedule(static)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        int idx=y*W+x;
        float z=depths[idx];
        V p=cam.eye+(cam.forward+cam.right*((x+.5f-.5f*W)/cam.focal)+cam.up*((.5f*H-y-.5f)/cam.focal))*z;
        V delta=later.screen(p)-earlier.screen(p);
        float coc=0;
        if(shot==0)coc=fabsf(1.f/z-1.f/cam.focus)*cam.focal*.0103f;
        else if(shot==1||shot==4)coc=min(2.11f,fabsf(1.f/z-1.f/cam.focus)*cam.focal*.0039f);
        float speed=sqrtf(sq(delta.x)+sq(delta.y));
        float extent=max(speed,coc*1.87f);
        if(extent<.59f){resolved[idx]=hdr[idx];continue;}
        int count=min(16,int(extent+.82f)+2);
        V total=hdr[idx];float weight=1;
        float lenInv=1.f/max(1.01f,speed/16.f);
        for(int k=0;k<count;k++){
            float t=(k+.5f)/count-.5f;
            float r=coc*sqrtf((k+.5f)/count);
            float phi=2.3999632f*k;
            float px=x+t*delta.x*lenInv+r*cosf(phi);
            float py=y+t*delta.y*lenInv+r*sinf(phi);
            int x0=std::clamp(int(floorf(px)),0,W-2),y0=std::clamp(int(floorf(py)),0,H-2);
            int i=y0*W+x0;
            if(fabsf(depths[i]-z)>.105f*z)continue;
            float u=sat(px-x0),v=sat(py-y0);
            V color=mix(mix(hdr[i],hdr[i+1],u),mix(hdr[i+W],hdr[i+W+1],u),v);
            float w=1.f-.87f*t*t;
            total+=color*w;weight+=w;
        }
        resolved[idx]=total/weight;
    }
    hdr.swap(resolved);
}
void render(int frame){
    timecode=(frame+.5f)/fps;
    float start[]={0,3,8,14,18};
    clocktime=start[shot]+timecode;
    Cam cam=take(timecode);
    Timer tick;
    auto costs=clock();
    air.scatter(cam);
    animateFlock(cam);
    float cFog=float(clock()-costs)/CLOCKS_PER_SEC;
    int spp=quality==0?1:quality==1?2:4;
    vector<unsigned char> out(W*H*3);
    vector<V> hdr(W*H);vector<float> depths(W*H);
    #pragma omp parallel for schedule(dynamic,4)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        int idx=y*W+x;
        Rng rng(2476121+idx*731);
        V sum;
        float depth=1e4f;
        for(int s=0;s<spp;s++){
            float jitterX=spp>1?((s+.5f)/spp):.5f;
            float jitterY=spp==2?(s?.25f:.75f):spp>2?fract(.38f+s*.75f):.5f;
            if(spp==2&&(idx&1))jitterY=1-jitterY;
            float fx=x+jitterX,fy=y+jitterY;
            V d=cam.ray(fx,fy);
            V eye=cam.eye;
            if(spp>1&&cam.aperture>0){
                float theta=tau*rng(),radius=cam.aperture*sqrtf(rng());
                V diff=(cam.right*cosf(theta)+cam.up*sinf(theta))*radius;
                eye+=diff;d=unit(d-diff*(dot(d,cam.forward)/cam.focus));
            }
            Hit hit;hit.d=640;
            bool found=world.cast(eye,d,hit);
            if(s==0&&found&&spp==2&&
                (hit.mat==SCORIA||hit.mat==BASALT)&&-dot(hit.n,d)>.331f){
                V c=surface(hit,eye+d*hit.d,d,hit.d/cam.focal);
                Air haze=air.sample(fx,fy,hit.d);
                sum=(c*haze.trans+haze.light)*float(spp);
                depth=hit.d;
                break;
            }
            V radiance=found?surface(hit,eye+d*hit.d,d,hit.d/cam.focal):sky(d);
            {
                Air haze=air.sample(fx,fy,hit.d);
                radiance=radiance*haze.trans+haze.light;
            }
            sum+=radiance;
            depth=min(depth,hit.d);
        }
        V sampleColor=sum/float(spp);
        if(shot==3&&wings.scene&&birdTiles[y/8*ntile+x/8]){
            int temporal=quality?(quality==1?6:12):3;
            V accum;
            for(int i=0;i<temporal;i++){
                float t=(i+.22f+.56f*rng())/temporal;
                V ray=cam.ray(x+rng(),y+rng());
                Hit h;h.d=depth;
                if(wings.cast(cam.eye,ray,h,.01f,t)){
                    V c=ravenColor(h,ray);Air a=air.sample(x+.5f,y+.5f,h.d);
                    c=c*a.trans+a.light;
                    accum+=c;
                }else accum+=sampleColor;
            }
            sampleColor=accum/float(temporal);
        }
        hdr[idx]=sampleColor;
        depths[idx]=depth*dot(cam.ray(x+.5f,y+.5f),cam.forward);
    }
    float cShade=float(clock()-costs)/CLOCKS_PER_SEC;
    lensIntegrate(cam,hdr,depths);
    saltation.update();saltation.composite(cam,hdr,depths);
    #pragma omp parallel for
    for(int idx=0;idx<W*H;idx++){
        V color=tonemap(cam.exposure*hdr[idx]);
        float r=randf(idx*10249+5127)-.5f;
        out[3*idx]=uint8_t(min(255.f,color.x*255+r+.5f));
        out[3*idx+1]=uint8_t(min(255.f,color.y*255+r+.5f));
        out[3*idx+2]=uint8_t(min(255.f,color.z*255+r+.5f));
    }
    std::fwrite(out.data(),1,out.size(),stdout);
    float total=float(clock()-costs)/CLOCKS_PER_SEC;
    std::fprintf(stderr,"hollow %d f%d %.3fs  CPU %.3fs  air %.3f  shading %.3f  particles %.3f\n",shot,frame,tick.time(),total,cFog,cShade-cFog,total-cShade);
}
int main(int argc,char** argv){
    if(argc!=8){std::fprintf(stderr,"usage: hollow shot first end width height fps quality\n");return 1;}
    shot=atoi(argv[1]);int first=atoi(argv[2]),end=atoi(argv[3]);W=atoi(argv[4]);H=atoi(argv[5]);fps=atof(argv[6]);quality=atoi(argv[7]);
    if(shot<0||shot>4||W<8||H<8||fps<=0||first<0||end<=first)return 2;
    int nthreads=std::clamp(omp_get_max_threads(),1,2);
    omp_set_num_threads(nthreads);device=rtcNewDevice(nthreads==1?"threads=1":"threads=2");
    if(!device)return 3;
    Timer t;
    setSun(shot?V(.743f,1,.68f):V(1,.308f,.54f));
    buildWorld();
    std::fprintf(stderr,"mesh %zu %.2f s\n",world.tris.size(),t.time());
    if(getenv("HOLLOW_TEST")){
        for(int j=-1;j<=9;j++)for(int i=-1;i<=1;i++){
            float x=i*16-4,z=10*j;
            V p=V(x,macroBase(x,z)+.2f,z);
            Hit h;h.d=800;bool block=world.cast(p,sun,h);
            V q=p+sun*h.d;
            std::fprintf(stderr,"%.0f %.1f %.0f to %.1f %.1f %.1f mat %d\n",p.x,p.y,p.z,q.x,q.y,q.z,block?h.mat:-1);
        }
        return 0;
    }
    if(getenv("HOLLOW_LOOK")){
        for(int k=0;k<4;k++){
            shot=k+1;
            if(shot==1){solar.init();bake::run();}
            int f[4]={111,90,75,32};
            render(f[k]);
        }
        return 0;
    }
    if(shot){solar.init();bake::run();}
    std::fprintf(stderr,"ready %.2f s\n",t.time());
    int step=getenv("HOLLOW_STEP")?std::max(1,atoi(getenv("HOLLOW_STEP"))):1;
    for(int frame=first;frame<end;frame+=step)render(frame);
    world.reset();wings.reset();wingEnd.reset();rtcReleaseDevice(device);
    return 0;
}

