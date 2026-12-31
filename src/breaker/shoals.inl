// Whitewater, moisture and a sudden backlit blast at the beacon foot.
// Included by the Spray class. One continuous birth stream per impact site.
void shoal(V center,float radius,float event,float scale,float apex,bool hero=false){
 float t=g-event;
 if(t< -2.f||t>8.f)return;
 float duration=hero?2.32f:1.16f;
 int n=hero?44:14;
 for(int j=0;j<n;j++){
  Rand r(75321u+j*312321u+uint(fabsf(center.x*317.f+center.z*179.f)));
  float angle=tau*(j+r.r())/n;V side=yaw(angle);
  V root=center+side*(radius*r.r(.87f,1.32f));
  float blast=sq(.34f+.66f*sq(cosf(angle-.43f)))+.27f;
  if(hero)blast=.62f+.38f*sinf(angle+1.1f);
  float start=duration*r.r(-.18f,.46f);
  float force=blast*r.r(.63f,1.43f);
  for(int k=0;k<(hero?16:6);k++){
   float age=t-start-(k+r.r())*(hero?.047f:.112f);
   float air=hero?r.r(1.47f,2.71f):r.r(.98f,1.76f);
   float up=apex*r.r(.71f,1.17f);
   float roll=r.r(.5f,1.7f);
   float impulse=r.r(.14f,.61f);
   float bright=r.r(.72f,1.4f);
   if(age<0||age>air)continue;
   float phase=age/air;
   float lift=smooth(.0f,.16f,phase)*smooth(1.f,.44f,phase);
   V launch=side*(scale*impulse*force*2.17f)+V(-1.43f,up*(.62f+.62f*force),-1.34f);
   V a(-4.92f,-10.46f,-1.73f);
   V origin=root+launch*age+a*(.5f*age*age);
   V velocity=launch+a*age;
   float q=sat(origin.y/(apex+1.e-4f));
   float turbulence=.56f+.35f*fb3(V(origin.x*.27f,origin.y*.24f-age*2.3f,origin.z*.24f),4);
   if(hero&&origin.y>5.f)origin.x+=scale*.45f*smooth(5.f,23.f,origin.y)*fb(origin.y*.12f-age*3.31f,origin.z*.11f,3);
   V col=mix(V(.086f,.166f,.187f),V(.56f,.675f,.661f),.16f+.71f*q)*(bright*(.52f+.77f*turbulence));
   float wind=smooth(.61f,1.53f,age);
   V slip=V(-1.3f-age*1.02f,.21f,-1.68f)*wind;
   origin+=slip;
   velocity+=V(-1.83f,0,-1.33f)*wind;
   float size=scale*roll*(.38f+.53f*phase)*(1.f-.27f*q);
   float alpha=lift*(.27f+.29f*force)*(.86f+.33f*turbulence);
   if(hero)alpha*=smooth(-.27f,.67f,t);
   Rand spray(k*3134421u+j*7678103u);
   V eye=camera.project(origin);float pad=3.1f*size*camera.f/max(.1f,eye.z);
   if(eye.z<.12f||eye.x<-pad||eye.x>f.w+pad||eye.y<-pad||eye.y>f.h+pad)continue;
   float breakUp=.2f+.78f*smooth(-.08f,.58f,turbulence);
   if(hero){
    V jet=origin-unit(origin-center)*(.62f*size);
    emit(jet,velocity,.98f*size,col,alpha*.42f,.023f,int(spray.state)&15,2.71f);
   }
   plume(spray,origin,velocity,size,alpha*breakUp,col,hero?4:3,0);
   for(int e=0;e<(hero?34:9);e++){
    V d=spray.vec()*size;
    V frag=origin+V(d.x,d.y*1.62f,d.z)*(1.13f+phase*.56f);
    V v=velocity+d;
    float h=spray.r(.021f,.167f)*size;
    emit(frag,v,h,col*spray.r(.4f,1.54f),alpha*spray.r(.52f,1.29f),.012f,int(spray.state)&15,1.63f);
    if(hero&&e<23){
     V spine=unit(v)*size*spray.r(.31f,1.93f);
     for(int b=0;b<12;b++){
      float p=spray.r();V wobble=spray.vec()*size*(p*.092f+.027f);
      V pt=frag+spine*p+wobble;
      emit(pt,v+spine*1.7f,spray.r(.01f,.061f)*size*(.94f-.38f*p),col*spray.r(.83f,2.27f),alpha*spray.r(.43f,1.21f),.014f,-1,1.83f);
     }
    }
   }
   for(int e=0;e<(hero?132:42);e++){
    V d=spray.vec()*size;
    V frag=origin+V(d.x,1.31f*d.y,d.z)*(1.63f+phase*1.26f);
    V v=velocity+d;
    float h=spray.r(.006f,.036f)*size;
    emit(frag,v,h,col*spray.r(.79f,2.34f),alpha*spray.r(.78f,1.52f),.014f,-1,spray.r(1.17f,2.16f));
   }
  }
 }
}
void foot(){
 // Low, scudding fog over the rocks gives incoming gusts a real direction.
 int k0=int(floorf(g*.51f));
 for(int k=k0-3;k<=k0;k++)for(int j=0;j<137;j++){
  Rand r(6247823u*k+294733u*j+342u);
  float born=(k+r.r())/.51f,age=g-born;
  if(age<0||age>5.79f)continue;
  V start(r.r(-163.f,208.f),r.r(1.52f,11.61f),r.r(31.f,248.f));
  V v(r.r(-14.21f,-6.11f),r.r(-.13f,1.24f),r.r(-4.76f,-1.46f));
  float width=r.r(3.1f,12.24f);
  float k=smooth(.0f,.8f,age)*smooth(5.79f,1.83f,age);
  V p=start+v*age;
  V cloud=V(.21f,.292f,.31f)*r.r(.71f,1.38f);
  float opacity=k*r.r(.024f,.139f);
  emit(p,v,width,cloud,opacity,.016f,int(r.state)&15,r.r(1.47f,3.61f));
 }
 // Anchored breakers and spray trails at high waves crossing open water.
 if(f.shot==1||f.shot==2){
  for(int i=0;i<9;i++){
   Rand r(743819u*i+56313u);
   float x=r.r(-44.f,43.f);
   float z=r.r(21.8f,71.8f);
   shoal(V(x,1.36f,z),2.23f,1.23f*i+1.66f,1.22f,6.63f);
  }
  shoal(V(-43.f,.43f,81.f),6.26f,3.29f,2.76f,9.2f);
  shoal(V(-58.f,.23f,91.f),8.57f,7.43f,2.36f,12.57f);
  shoal(V(-15.f,1.23f,33.f),2.7f,10.24f,1.31f,7.43f);
  shoal(V(-8.31f,1.43f,12.57f),2.3f,10.52f,.91f,7.69f);
  shoal(V(12.81f,1.17f,28.6f),2.6f,6.64f,1.14f,7.61f);
 }
 if(f.shot<4)for(int i=0;i<7;i++){
  shoal(LBASE+V(3.1f*sinf(i*3.25f),1.54f,.33f),8.2f,2.01f*i+.37f,2.67f,8.1f+2.71f*h01(i*326u));
 }
 if(f.shot==3){
  shoal(LBASE+V(2.43f,1.4f,-4.66f),8.7f,13.31f,2.24f,14.68f,true);
  // The first burst catches the left-hand edge. Seconds later the wall
  // itself drowns both the gallery and the lens.
  shoal(LBASE+V(-10.72f,2.4f,-3.26f),3.2f,12.72f,2.61f,19.64f,true);
  shoal(LBASE+V(7.87f,3.28f,-3.46f),5.43f,13.71f,3.84f,25.56f,true);
  shoal(LBASE+V(1.1f,2.65f,-5.76f),6.69f,14.04f,4.28f,35.6f,true);
 }
}
void sprayLine(){
 if(f.shot<1||f.shot>2)return;
 // Individual, advected whitecaps along the actual orbital crest positions.
 int nx=f.quality?367:236,nz=f.quality?269:203;
 for(int y=0;y<nz;y++){
  float z=12.1f+float(y)*137.7f/nz;
  for(int x=0;x<nx;x++){
   uint tag=339121u*x+y*7313u;
   Rand r(tag);float u=(x+.38f*r.s())/nx;
   float xx=2.f*(u-.501f)*137.f;
   if(fabsf(xx)>z*1.27f+2.f)continue;
   auto a=wave.sea(xx,z);
   float strength=smooth(.35f,.93f,a.k.y)*smooth(.13f,2.21f,a.p.y);
   if(strength<.04f)continue;
   V color=mix(V(.16f,.25f,.27f),V(.54f,.643f,.627f),r.r());
   V jet(r.r(-6.4f,-2.f),r.r(.14f,2.9f),r.r(-8.f,-3.f));
   V root=a.p+U*.074f;
   float radius=.16f+.44f*r.r();
   float phase=fract(g*1.87f+r.r());
   emit(root+jet*.034f,jet,radius,color,.34f*strength,.016f,int(tag)&15,1.61f);
   for(int j=0;j<7;j++){
    float b=fract(phase+r.r());V v=jet+r.vec();
    emit(root+v*(b*.121f),v,radius*r.r(.031f,.172f),color*r.r(.87f,1.71f),
         .7f*strength*smooth(0.f,.31f,b)*smooth(1.f,.53f,b),.016f,-1,1.27f);
   }
  }
 }
}
