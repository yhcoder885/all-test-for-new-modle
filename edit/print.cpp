// Hollow Weather: restrained display-light photographic finish.
// stdin = untouched RGB24 negatives, stdout = full-range RGB48LE.
// Delivery matrix and chroma sampling are applied by the encoder.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <array>
#include <vector>
#include <string>
#include <omp.h>
using namespace std;
using u8=uint8_t;
using u16=uint16_t;
using u32=uint32_t;
using Negative=vector<u8>;
inline float saturate(float x){return clamp(x,0.f,1.f);}
inline float sq(float x){return x*x;}
inline float mix(float x,float y,float t){return x+(y-x)*t;}
inline float step(float a,float b,float x){
    float t=saturate((x-a)/(b-a));
    return t*t*(3-2*t);
}
inline u32 randomBits(u32 x){
    x^=x>>16;x*=0x7feb352dU;
    x^=x>>15;x*=0x846ca68bU;
    return x^(x>>16);
}
inline float noise(u32 v) {return float(int32_t(randomBits(v)))*(1.0f/2147483648.f);}
struct V {
    float r,g,b;
    V():r(0),g(0),b(0){}
    V(float a):r(a),g(a),b(a){}
    V(float a,float b,float c):r(a),g(b),b(c){}
    V operator+(V x)const{return {r+x.r,g+x.g,b+x.b};}
    V operator-(V x)const{return {r-x.r,g-x.g,b-x.b};}
    V operator*(V x)const{return {r*x.r,g*x.g,b*x.b};}
    V operator*(float s)const{return {r*s,g*s,b*s};}
    float l()const{return .234f*r+.67f*g+.096f*b;}
};
inline V mix(V a,V b,float t){return a+(b-a)*t;}
inline V fetch(const Negative &a,int i){
    return V(a[i*3],a[i*3+1],a[i*3+2])*(1.f/255);
}
struct Layer{
    int w=0,h=0;
    vector<V> v;
    void reset(int x,int y){w=x;h=y;v.resize(w*h);}
    V bilinear(float x,float y)const{
        x=clamp(x,0.f,w-1.f);y=clamp(y,0.f,h-1.f);
        int i=min(w-2,(int)x),j=min(h-2,(int)y);
        V const *p=&v[j*w+i];x-=i;y-=j;
        return mix(mix(p[0],p[1],x),mix(p[w],p[w+1],x),y);
    }
    // Separable tent integration at half frequency. Symmetric sample positions
    // keep the centroid stable during slow camera motion.
    void down(const Layer &src){
        reset(max(2,(src.w+1)/2),max(2,(src.h+1)/2));
        #pragma omp parallel for schedule(static)
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            V a;
            for(int i=-1;i<=2;i++){
                int offset=clamp(2*y+i,0,src.h-1)*src.w;
                int c=min(2*x,src.w-1);
                V const *p=&src.v[offset];
                V q=p[max(0,c-1)]+(p[c]+p[min(src.w-1,c+1)])*3+p[min(src.w-1,c+2)];
                a=a+q*(i==0||i==1?3.f:1.f);
            }
            v[y*w+x]=a*(1.f/64.f);
        }
    }
};
static int W,H,N,shot,fps,first;
static Layer frame,half0,small,quarter,mid,big,giant;
static vector<u16> pix;
static vector<float> grain;
static void integrate(const Negative &a,const Negative &b,const Negative &c,u32 seed){
    frame.reset(W,H);
    #pragma omp parallel for schedule(static)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        int j=y*W+x;
        V v=fetch(b,j);
        if(x>0&&x<W-1&&y>0&&y<H-1){
            V u=fetch(a,j),w=fetch(c,j);
            float mean=v.l();
            float d1=u.l()-mean,d2=w.l()-mean;
            // The gate closes on changing edges. Do not leave trails on flying
            // debris, wing tips or specular particles.
            float lock=step(.044f,.008f,abs(d1)+abs(d2))*step(.023f,.006f,abs(d1-d2));
            v=mix(v,(u+w)*.5f,lock*(shot>=15?.169f:.108f));
            V left=fetch(b,j-1),right=fetch(b,j+1),up=fetch(b,j-W),down=fetch(b,j+W);
            float hx=abs(left.l()-right.l()),hy=abs(up.l()-down.l());
            V diffx=(left+right)*.5f-v,diffy=(up+down)*.5f-v;
            float amount=step(.059f,.34f,hx+hy);
            float optical=(shot>=15?.047f:.032f);
            v=v+diffx*(optical+amount*step(0,.28f,hy-hx)*.206f)+diffy*(optical+amount*step(0,.28f,hx-hy)*.206f);
            // In the sunshaft the sky can be several stops brighter than the
            // rock, even after highlight compression. Resolve just the rim.
            if((shot==7||shot==8||shot==17||shot==18)&&max(mean,max(max(left.l(),right.l()),max(up.l(),down.l())))>.65f){
                V ul=fetch(b,j-W-1),ur=fetch(b,j-W+1),dl=fetch(b,j+W-1),dr=fetch(b,j+W+1);
                V alongX=(left+right)*.5f,alongY=(up+down)*.5f;
                V ring=(ul+ur+dl+dr)*.25f;
                V average=(mean>=.65f?fetch(b,j):v)*.25f+(alongX+alongY+ring)*.25f;
                float sky=step(.65f,.85f,max(mean,max(alongX.l(),alongY.l())));
                float r=step(.065f,.31f,max(hx+hy,abs(ring.l()-mean)));
                v=mix(v,average,sky*r*(shot<9?.78f:.55f));
            }
            if(shot==2 && abs(d1)+abs(d2)>.019f && hx+hy>.014f){
                // Reduce high-frequency coverage noise in the defocused willow.
                // Weight the local pupil support only where all samples are
                // themselves out of focus. Leave the crisp window mullions.
                V near=(left+right+up+down)*.25f;
                float speck=step(.009f,.049f,abs(mean-near.l()));
                v=mix(v,near,.39f*speck*step(.25f,.082f,hx+hy));
            }
        }
        frame.v[j]=v;
        u32 s=seed+u32(j)*0x14387ac9u;
        grain[j]=.69f*noise(s)+.62f*noise(s+341343u)+.43f*noise(s+14075841u);
    }
    half0.down(frame);quarter.down(half0);small.down(quarter);
    mid.down(small);big.down(mid);giant.down(big);
}
struct Profile {
    float gain,saturation,contrast,local,corner,bloom;
    V balance;
};
static constexpr float D=1.f/255.f;
static Profile emulsion(int s,float t){
    Profile v={1,1,1,.073f,.072f,1,V(1)};
    if(s<5) {
        v={1.046f,.909f,1.066f,.098f,.089f,.878f,V(1.014f,1,1.009f)};
        if(s==0)v.gain=1.073f;
        if(s==1||s==3)v.contrast=1.058f;
        if(s==2)v.saturation=.851f;
        if(s==4){v.local=.082f;v.gain=1.036f;v.bloom=1.16f;}
    }else if(s<10){
        v={1.018f,.937f,1.033f,.077f,.083f,1.01f,V(1.001f,1.008f,1.014f)};
        if(s==5){v.local=.091f;v.gain=1.007f;}
        if(s==6){v.local=.114f;v.gain=1.047f;}
        if(s==7||s==8){v.gain=s==7?1.061f:1.113f;v.bloom=1.23f;v.local=.13f;v.corner=.084f;}
        if(s==8){v.gain=1.131f;v.local=.17f;v.corner=.061f;}
        if(s==9){v.gain=1.038f;v.local=.103f;}
    }else if(s<15){
        v={1.021f,.954f,1.032f,.071f,.071f,1.012f,V(1.013f,1,1.002f)};
        if(s==10){v.gain=1.039f;v.local=.042f;}
        if(s==13){v.bloom=1.37f;v.contrast=1.045f;}
        if(s==14){v.gain=1.029f+.12f*step(1.693f,2.f,t);v.contrast=1.017f;v.local=.05f;}
    }else {
        float surf=s==17?step(2.38f,2.99f,t):float(s==18);
        v={1.032f,.916f,1.028f,.079f,.079f,.886f,mix(V(1.053f,1.013f,.976f),V(1.011f,1,1.009f),surf)};
        if(s==15){v.gain=1.013f-.159f*step(.283f,0,t);v.local=.053f;}
        if(s==16){v.local=.11f;v.saturation=.849f;v.gain=1.058f;}
        if(s==17||s==18){v.local=.054f;v.bloom=.91f;v.corner=.087f;}
    }
    return v;
}
inline float emulsionToe(float x){
    float y=max(0.f,x);
    float black=.0103f*sq(max(0.f,1.f-y*6.f));
    float room=max(0.f,y-.759f);
    return black+y-room+room/(1.f+.63f*room);
}
static void finish(int index){
    float t=(index+.5f)/fps;
    auto st=emulsion(shot,t);
    float fade=1;
    if(shot==0)fade=step(-.02f,.27f,t);
    if(shot==18)fade=step(7.972f,6.81f,t);
    float inv=2.f/W;
    u32 seed=randomBits(140386u+u32(index)*15871u+u32(shot));
    #pragma omp parallel for schedule(static)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        int i=x+W*y;
        float px=x+.5f,py=y+.5f,sx=px*inv-1.f,sy=(py-H*.5f)*inv;
        float r2=sx*sx+sy*sy,radial=1-r2*(st.corner+.013f*r2);
        auto sample=[&](const Layer& l,float s){return l.bilinear(px*s-.5f,py*s-.5f);};
        V v=frame.v[i],micro=sample(quarter,.25f),blur=sample(mid,.0625f),diffuse=sample(giant,.015625f);
        // Aberration is subpixel even at the corners of the negative.
        if(r2>.068f){
            float mag=.152f*(r2-.055f)*W/1920;
            v.r=frame.bilinear(x+sx*mag,y+sy*mag).r;
            v.b=frame.bilinear(x-sx*mag,y-sy*mag).b;
        }
        float v0=v.l(),l0=micro.l(),l1=blur.l(),l2=diffuse.l();
        float sharpen=st.local*(1.f-.61f*step(.08f,.21f,abs(v0-l0)));
        float separation=sharpen*((v0-l0)*.59f+(v0-l1)*.35f+(v0-l2)*.26f);
        separation=clamp(separation,-.0201f,.021f);
        v=mix(V(v0),v,st.saturation)*st.balance;
        // Low level veiling glare, limited to scattered light near highlights.
        float t0=step(.468f,.923f,max(micro.r,l0));
        float t1=step(.386f,.84f,max(l1,blur.r));
        float t2=step(.312f,.847f,max(diffuse.r,l2));
        V glow=micro*(.036f*t0)+blur*(.032f*t1)+diffuse*(.021f*t2);
        float halo=step(.36f,.705f,micro.r)*step(.071f,.346f,micro.r-micro.b);
        v=v+glow*(st.bloom*saturate(1-v0))+V(.047f,.017f,.004f)*(halo*(1-v0)*st.bloom);
        if(shot==7||shot==8){
            // A stop-sized shoulder and soft toe on the inner wall. Preserve
            // the silhouettes by not lifting foreground blacks with the stone.
            float wall=step(.034f,.14f,v0)*step(.51f,.176f,l1);
            float airy=(shot==8?.041f:.021f);
            v=v+V(1.f,.972f,.929f)*((wall*airy)*step(-.96f,-.36f,sx));
        }
        if(shot==14||shot==15){
            float end=shot==14?step(1.86f,2.02f,t):step(.173f,0.f,t);
            v=mix(v,V(.469f,.576f,.622f),.359f*end);
        }
        float toe=.189f;
        v=(v-toe)*st.contrast+toe;
        v=(v+separation)*st.gain*radial;
        float lift=sq(saturate(1-v0*3.04f));
        float gain=saturate(1-v0*1.12f);
        v=v+V(.0031f,.00688f,.0089f)*(lift*gain);
        v=V(emulsionToe(v.r),emulsionToe(v.g),emulsionToe(v.b));
        // Light-dependent silver grain: fine monochrome and very low chroma.
        float g=grain[i];
        if(x>0&&x<W-1&&y>0&&y<H-1)g=.863f*g+.177f*(grain[i-W]+grain[i+W]+grain[i-1]+grain[i+1]);
        float power=.0047f+.0066f*(1.f-sq(2*saturate(v0)-1.f));
        float gr=g*power;
        u32 k=seed+i*0x718e8291u;
        v=v+gr+V(noise(k),noise(k+843u),noise(k+17383u))*(power*.174f);
        v=v*fade;
        pix[i*3]=u16(.5f+65535*saturate(v.r));
        pix[i*3+1]=u16(.5f+65535*saturate(v.g));
        pix[i*3+2]=u16(.5f+65535*saturate(v.b));
    }
}
static bool readImage(Negative&a){
    size_t n=fread(a.data(),1,a.size(),stdin);
    if(!n)return false;
    if(n!=a.size()){fprintf(stderr,"Truncated RGB negative\n");exit(3);}
    return true;
}
int main(int argc,char **argv){
    if(argc<5){fprintf(stderr,"print width height shot fps [first]\n");return 1;}
    W=atoi(argv[1]);H=atoi(argv[2]);shot=atoi(argv[3]);fps=atoi(argv[4]);first=argc>5?atoi(argv[5]):0;
    if(W<64||H<16||shot<0||shot>18||fps<1)return 1;
    N=W*H;
    Negative a(N*3),b(N*3),c(N*3);
    grain.resize(N);pix.resize(N*3);
    if(!readImage(b))return 3;
    a=b;
    double since=omp_get_wtime();
    for(int i=0;;i++){
        bool more=readImage(c);
        if(!more)c=b;
        int idx=first+i;
        integrate(a,b,c,randomBits((shot+1)*581u+u32(idx)*7993u));
        finish(idx);
        if(fwrite(pix.data(),sizeof(u16),pix.size(),stdout)!=pix.size()){perror("print");return 4;}
        if(!i||i%90==89||!more)fprintf(stderr,"print %02d %d %.3fs/f\n",shot,idx,(omp_get_wtime()-since)/(i+1));
        if(!more)break;
        a.swap(b);b.swap(c);
    }
}
