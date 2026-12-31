#pragma once
#include "relic.hpp"
inline float hand(float t,float seed){
    return 1.08f*n2(t*1.4f,seed)+.33f*n2(3.2f*t,seed+3)+.094f*n2(7.7f*t,seed+84);
}
float footfall(float t,int index,float& shift){
    constexpr float steps[9]={-.5f,.20f,.83f,1.54f,2.18f,2.89f,3.52f,4.34f,5.21f};
    constexpr float final[5]={-.37f,1.2f,2.2f,4.26f,7.4f};
    const float* times=index==1?steps:final;
    int count=index==1?9:5;
    float dip=0;
    shift=0;
    for(int i=0;i<count;i++){
        float d=t-times[i];
        float strength=index==1?(1-.47f*smooth(3.2f,5,t)):1.f-smooth(1.4f,3.4f,t);
        dip+=strength*(-.047f*gauss((d-.062f)/.113f)+.018f*gauss((d-.36f)/.26f));
        shift+=strength*(i%2?1:-1)*.066f*gauss((d-.2f)/.39f);
    }
    return dip;
}
Cam take(float t){
    Cam cam;
    float h=hand(t,247),v=hand(t,113),r=hand(t,43);
    if(shot==0){
        float q=t/3.f;
        float z=-3.57f+.91f*q+.067f*q*q;
        V eye=baseOf(-.49f+.157f*q,z)+Y*(.546f+.13f*q)+V(h*.016f,v*.008f,0);
        float yaw=-3.f+q*6.3f+h*.56f;
        float pitch=-24.f+4.8f*q+v*.43f;
        cam.setup(eye,yaw,pitch,2.1f+r*.47f,58.1f,1.12f+.49f*smooth(.56f,2.38f,t),0.f,1.f);
    }else if(shot==1){
        float q=t/5.f;
        float shift=0,dip=footfall(t,1,shift);
        float z=-5.77f+6.73f*(q+.061f*sinf(q*pi));
        float x=.86f*footX(z)+.25f+shift;
        V eye=V(x,1.35f+(.42f-.51f*sqrtf(.29f+sq(z-.085f*x)))+dip+v*.068f,z)+V(0,.025f*h,0);
        float rise=smooth(1.6f,4.1f,t);
        float yaw=mix(5.4f,-4.f,rise)+h*1.11f-shift*9;
        float pitch=mix(-8.46f,9.48f,rise)+v*.78f+dip*8;
        cam.setup(eye,yaw,pitch,shift*9+r*.9f+mix(-2.7f,.56f,rise),59.8f,mix(2.38f,35,rise),0.f,1.f);
    }else if(shot==2){
        float q=t/6.f;
        float shift=0,dip=footfall(t,2,shift);
        float dolly=1-powf(1-sat(q),1.65f);
        V eye={-16.8f+8.51f*dolly+shift,10.51f+.16f*dolly+dip+.073f*v,-5.2f+3.6f*dolly+.021f*h};
        float yaw=mix(6.5f,23.2f,smooth(-.35f,6.7f,t))+.43f*h;
        float pitch=mix(-6.3f,20.3f,smooth(.11f,5.8f,t))+.47f*v;
        cam.setup(eye,yaw,pitch,.51f*r+.15f,103.4f,54,.011f,1.f);
    }else if(shot==3){
        float q=t*.25f;
        float react=smooth(.76f,3.64f,t);
        V eye={shrineXZ.x-2.6f-3.3f*q+.06f*h,6.36f+.21f*q+.042f*v,30.f+2.94f*q};
        float yaw=mix(7.5f,16.2f,react)+h*.81f;
        float pitch=mix(10.6f,37.1f,react)+v*.91f;
        cam.setup(eye,yaw,pitch,1.87f-3.4f*react+.8f*r,73.f+4.f*react,17-.58f*react,.011f,1.f);
    }else{
        float q=t/3.f;
        float panic=smooth(.73f,1.67f,t);
        float x=12.3f+q*.71f,z=16.7f+q*.87f;
        float shock=gauss((t-1.51f)/.26f);
        V eye=baseOf(x,z)+Y*(1.06f+.19f*panic)+V(h*.061f-.13f*panic,v*(.041f+.069f*shock),-.19f*panic);
        cam.setup(eye,11.6f-14.f*panic+h*(.81f+2.11f*shock),4.8f+6.8f*panic+v*1.1f+3.4f*shock,2.7f+5.1f*panic+r+r*2.21f*shock,84.f,3.55f,0.f,1.f);
    }
    return cam;
}

