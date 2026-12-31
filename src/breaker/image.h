#pragma once
#include "shade.h"
struct Image {
 int w,h;
 vector<V> pix;
 vector<float> depth;
 vector<uint8_t> rgb;
 Image(int W,int H):w(W),h(H),pix(w*h),depth(w*h),rgb(w*h*3){}
 void write(float gain){
  #pragma omp parallel for schedule(static)
  for(int i=0;i<w*h;i++){
   V q=channelTone(pix[i]*gain);
   rgb[i*3]=uint8_t(255.f*display(q.x)+.5f);
   rgb[i*3+1]=uint8_t(255.f*display(q.y)+.5f);
   rgb[i*3+2]=uint8_t(255.f*display(q.z)+.5f);
  }
  fwrite(rgb.data(),1,rgb.size(),stdout);
 }
};
