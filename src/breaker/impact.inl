// A foaming curtain tears from the local shoulder. Ballistic splinters fall
// behind the larger spray mass as wind catches the individual filaments.
void closeBreaker(){
 const float t=f.t;
 int last=(int)floorf(t*12.f);
 for(int i=-82;i<=82;i++)for(int k=last-17;k<=last;k++){
  uint seed=k*1014391u+i*297440279u+1986u;
  Rand r(seed);
  float birth=(k+r.r())/12.f;
  float age=t-birth;
  if(age<0||age>1.42f)continue;
  float x=(i+r.s()*.47f)*1.16f;
  auto section=wave.blow(x,birth);
  float s=r.r(.58f,1.016f);
  V base=wave.impact(section,s,birth);
  float force=.73f+.33f*fb(x*.067f+birth*.27f,5.12f+.66f*birth,3);
  V v=V(-6.36f+r.s()*4.15f,r.r(-5.13f,8.92f)*force,-39.21f-r.r(1.1f,10.04f));
  V a(-3.74f,-9.81f,1.61f);
  V origin=base+v*age+a*(.5f*age*age);
  v+=a*age;
  V p=camera.project(origin);
  if(p.z<2.73f)continue;
  float size=(.56f+.81f*age)*r.r(.74f,1.69f);
  float pad=3.5f*size*camera.f/p.z;
  if(p.x<-pad||p.x>f.w+pad||p.y<-pad||p.y>f.h+pad)continue;
  float lit=smooth(16.f,41.f,origin.y)*(.9f+.33f*force);
  V c=mix(V(.043f,.11f,.134f),V(.43f,.581f,.601f),lit)*r.r(.61f,1.14f);
  float alpha=smooth(.01f,.23f,age)*smooth(1.4f,.63f,age)*(.12f+.22f*force);
  plume(r,origin,v,size,alpha,c,4,0);
  for(int j=0;j<9;j++){
   V rot=r.vec();V velocity=v+rot*3.41f;
   V q=origin+rot*(size+age*1.3f);
   emit(q,velocity,size*r.r(.039f,.193f),c*r.r(.82f,1.71f),alpha*r.r(.57f,1.39f),.019f,int(r.state)&15,1.64f);
   V spine=unit(v+Z*31.f);
   for(int l=0;l<8;l++){
    float ph=r.r();
    V pt=q+(spine*ph+r.vec()*(.04f+.31f*ph))*1.41f;
    emit(pt,velocity,size*r.r(.019f,.081f),c*r.r(.69f,1.97f),alpha*r.r(.72f,1.34f),.017f,-1,1.78f);
   }
  }
 }
}
void spindrift(){
 float amount=f.shot==4?1.f+.71f*smooth(.2f,1.37f,f.t):.39f;
 float speed=f.shot==4?1.76f:1.f;
 int current=int(floorf(g*11.44f));
 for(int k=current-10;k<=current;k++){
  int count=(f.shot==4?119:34);
  for(int i=0;i<count;i++){
   Rand r(k*413961u+i*379733u+233813u);
   float born=(k+r.r())/11.44f;
   float age=g-born;
   if(age<0||age>.882f)continue;
   float t=g-born;
   float depth=r.r(1.57f,14.42f);
   V v=V(-1.1f-r.r(2.73f,7.64f),r.r(-.83f,2.24f),-r.r(2.4f,9.62f))*speed;
   // Use the camera at the instant this sheet was emitted rather than
   // its current basis. Near flecks keep their world trajectory on a tilt.
   Camera release=take(f,born+.27f-g);
   V seed=release.dir(f.w*r.r(-.13f,1.26f),f.h*r.r(-.37f,1.35f));
   V p=release.p+seed*depth+v*(age-.41f)-U*(3.3f*age*age);
   float alpha=smooth(.01f,.16f,t)*smooth(.88f,.63f,t)*amount;
   V c=V(.36f,.464f,.502f)*r.r(.61f,1.74f);
   emit(p,v-U*(6.6f*age),r.r(.0026f,.0123f),c,r.r(.39f,.97f)*alpha,.013f,-1,1.f);
  }
 }
}
void curtains(){
 // Refracting spray blown from the body of the burst. Concentrated in
 // broken, arching sheets along the impact front instead of a uniform cloud.
 float t=f.t;
 for(int i=0;i<334;i++){
  Rand r(837417u*i+95137u);
  V dir=unit(V(r.s()*1.57f,r.r(.19f,1.57f),r.r(-.13f,1.3f)));
  float arrival=1.37f+.11f*noise(dir.x*2.84f,dir.z*1.36f)+.09f*dir.x+r.s()*.104f;
  float life=t-arrival;
  if(life<-.66f||life>.52f)continue;
  float scale=r.r(1.61f,5.81f);
  V front=V(.5f,9.61f,8.18f)+dir*(4.64f-24.f*life);
  V velocity=dir*(-24.f)+V(-3.72f,-1.79f,-2.61f);
  V center=front+V(-3.72f,-1.79f,-2.61f)*life;
  float intensity=smooth(-.65f,.03f,life)*smooth(.52f,.18f,life);
  float tone=.39f+.42f*dir.y+.19f*noise(dir.x*4.17f,dir.z*4.27f);
  V color=V(.37f,.542f,.624f)*(tone*r.r(.67f,1.32f));
  V sc=camera.project(center);
  if(sc.z<2.81f)continue;
  float fade=smooth(2.81f,6.14f,sc.z);
  float alpha=(.083f+.176f*smooth(1.02f,1.56f,t))*intensity*fade;
  float radius=min(scale,sc.z*.19f);
  emit(center,velocity,radius,color,alpha,.014f,int(r.state)&15,1.42f);
  for(int j=0;j<17;j++){
   V delta=r.vec()*radius;V pt=center+delta;
   V v=velocity+delta*1.86f;
   float a=r.r(.037f,.18f);
   emit(pt,v,radius*a,color*r.r(.64f,1.7f),alpha*r.r(.43f,1.63f),.017f,int(r.state)&15,1.83f);
   for(int b=0;b<12;b++){
    V ext=r.vec()*radius;
    V q=pt+ext*.35f;
    emit(q,v+ext*1.13f,radius*r.r(.0047f,.033f),color*r.r(.81f,2.44f),alpha*r.r(.42f,2.53f),.014f,-1,r.r(1.27f,3.16f));
   }
  }
 }
}
