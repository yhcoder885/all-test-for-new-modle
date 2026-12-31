// Both sides of the water use these dimensions, in metres.
 V o=house;
 V x(1,0,0),z(0,0,1);
 V tile(.027f,.031f,.033f),plaster(.147f,.119f,.074f),sill(.043f,.032f,.024f),trim(.15f,.136f,.105f),dark(.016f,.014f,.012f);
 R rng(8713u);
 auto beam=[&](V a,V b,float r,V c,int m=POST){
  V along=(b-a)*.5f;V side=norm(abs(a.z-b.z)<.01f?z:x,along);
  box((a+b)*.5f,side*r,norm(side,along)*r,along,c,m);
 };
 constexpr float h=2.81f,rise=2.067f;
 V facade=o-z*3.32f;
 box(o+up*(h*.5f),x*4.59f,up*(h*.5f),z*3.3f,plaster*.42f,CLAP);
 box(o+up*.069f,x*4.81f,up*.22f,z*3.44f,V(.052f,.061f,.059f),CLAP);
 for(int i=0;i<22;i++){
  float y=.22f+(i+.5f)*.121f;
  float d=sm(3.03f,1.75f,y);
  V tint=plaster*rng.f(.73f,1.31f)*(.32f+.59f*d);
  float bow=.015f*rng.s();
  box(facade+up*y-z*bow,x*4.6f,up*.057f,z*.032f,tint,CLAP);
  box(o-x*4.611f+up*y,z*3.33f,up*.057f,x*.045f,tint*.41f,CLAP);
  if(i%8==1)box(facade+up*(y+.061f)-z*.036f,x*4.6f,up*.008f,z*.011f,dark,POST);
 }
 V apex=facade+up*(h+rise);
 tri({facade-x*4.62f+up*h,dark},{facade+x*4.62f+up*h,dark},{apex,dark},CLAP);
 for(int i=-22;i<=22;i++){
  float loc=.199f*i;
  float ht=rise*(1.f-abs(loc)/4.61f);
  box(facade+x*loc+up*(h+ht*.5f)-z*.048f,x*.096f,up*(ht*.5f),z*.034f,plaster*rng.f(.59f,1.01f),CLAP);
 }
 for(int k=-1;k<=1;k+=2){
  V e=o+x*(k*5.05f)+up*(h-.223f);
  V top=o+up*(h+rise);
  panel(e-z*3.99f,e+z*3.99f,top+z*3.99f,top-z*3.99f,tile*1.71f,ROOF);
  box(e-up*.083f,x*.076f,up*.082f,z*4.01f,tile*.68f,ROOF);
  for(int j=0;j<=21;j++){
   V off=z*(j*.37f-3.89f);
   roundBar(e+off,top+off,.023f,.018f,tile*2.78f,ROOF,4);
  }
  beam(e-z*4.02f,top-z*4.02f,.093f,trim,CLAP);
  beam(e-z*3.61f,top-z*3.61f,.137f,dark);
  for(int j=0;j<=14;j++){
   float t=(j+.5f)/15.f;
   V end=e+z*(8.f*t-4.f)-up*.136f;
   beam(end,end-x*(.48f*k)+up*.15f,.051f,sill);
  }
  box(facade+x*(k*4.56f)+up*1.35f-z*.061f,x*.084f,up*1.46f,z*.09f,trim*.67f,CLAP);
  V down=e-z*3.04f;
  roundBar(down,down-x*.314f*k-up*.31f,.063f,.059f,V(.094f,.104f,.105f),POST);
  roundBar(down-x*.314f*k-up*.31f,down-x*.314f*k-up*2.43f,.056f,.053f,V(.135f,.148f,.145f),POST);
 }
 V attic=facade+up*3.67f-z*.103f;
 box(attic,x*.39f,up*.402f,z*.042f,trim,CLAP);
 box(attic-z*.048f,x*.326f,up*.338f,z*.016f,V(.011f),POST);
 for(int j=-3;j<=3;j++)
  box(attic-z*.091f+up*(.081f*j),x*.318f,up*.014f,z*.031f,V(.066f,.071f,.066f),CLAP);
 for(int i=-1;i<=1;i+=2)
  beam(facade+x*(i*2.62f)+up*2.88f-z*.111f,attic+x*(i*.55f)-up*.69f,.061f,dark);
 // Mossed brick chimney with an iron flue and a cracked cap.
 V chimney=o+x*2.53f+z*.27f;
 for(int i=0;i<15;i++){
  box(chimney+up*(3.51f+.123f*i),x*.326f,up*.061f,z*.272f,V(.108f,.069f,.046f)*(.85f+.31f*rng()),CLAP);
 }
 box(chimney+up*5.32f,x*.383f,up*.067f,z*.342f,tile,ROOF);
 roundBar(chimney+up*5.33f,chimney+up*5.82f,.131f,.124f,tile,POST);
 roundBar(chimney+up*5.81f,chimney+up*5.93f,.173f,.169f,tile,POST);
 auto window=[&](V center,bool lit){
  float w=lit?1.027f:.71f;
  V wood=(lit?V(.288f,.13f,.034f):trim*.66f);
  box(center,x*(w+.119f),up*.846f,z*.073f,dark,POST);
  V glass=center-z*.078f;
  if(lit){
   // Uneven, pleated curtain inside. A single tungsten lamp sits off-axis.
   for(int j=0;j<42;j++){
    float u=(j+.5f)/21.f-1.f;
    float shade=1.f-.79f*sm(.68f,.87f,abs(u))+.094f*sinf(u*34.7f)+.051f*nf(u*21,43.f);
    V p=glass+x*(u*w);
    float dip=sm(.41f,-.72f,u)*.16f;
    V c1=V(1.31f,.489f,.099f)*shade;
    V c2=V(2.71f,1.04f,.18f)*(shade*(.83f+dip));
    V c3=V(1.54f,.504f,.087f)*shade;
    V edge=x*(w/42.f+.001f);
    face({p-edge-up*.737f,c1},{p+edge-up*.737f,c1},{p+edge,c2},{p-edge,c2},WIN);
    face({p-edge,c2},{p+edge,c2},{p+edge+up*.746f,c3},{p-edge+up*.746f,c3},WIN);
   }
   V lamp=glass-x*(.27f*w)+up*.116f-z*.005f;
   V orange=V(8.93f,3.35f,.77f);
   panel(lamp-x*.167f-up*.094f,lamp+x*.167f-up*.094f,lamp+x*.113f+up*.135f,lamp-x*.113f+up*.135f,orange,WIN);
   beam(lamp-z*.007f-up*.153f, lamp-z*.007f-up*.71f,.017f,V(.41f,.113f,.018f));
   box(glass-up*.68f-z*.019f+x*.511f,x*.295f,up*.062f,z*.012f,dark,POST);
   V pot=glass-up*.56f-z*.023f+x*.654f;
   box(pot,x*.112f,up*.114f,z*.014f,dark,POST);
   for(int i=0;i<17;i++){
    V bud=pot+V(rng.s()*.203f,rng.f(.163f,.349f),-.009f);
    beam(pot,bud,.012f,dark);
    tri({bud,dark},{bud+up*.043f,dark},{bud+x*(rng.s()*.12f)+up*.078f,dark},POST);
   }
  }else{
   panel(glass-x*w-up*.764f,glass+x*w-up*.764f,glass+x*w+up*.764f,glass-x*w+up*.764f,V(.039f,.057f,.061f),CLAP);
  }
  for(int k:{-1,1}){
   box(glass+x*((w+.043f)*k)-z*.062f,x*.058f,up*.842f,z*.063f,trim,CLAP);
   box(glass+up*(.764f*k)-z*.067f,x*(w+.19f),up*.047f,z*.096f,wood,CLAP);
  }
  for(int k:{-1,1})box(glass+x*(k*w*.31f)-z*.054f,x*.027f,up*.751f,z*.032f,wood*.68f,POST);
  box(glass+up*.151f-z*.063f,x*w,up*.027f,z*.032f,wood*.67f,POST);
  box(glass-up*.855f-z*.119f,x*(w+.238f),up*.048f,z*.195f,trim,CLAP);
 };
 window(facade+up*1.49f-x*1.72f-z*.112f,true);
 window(facade+up*1.46f+x*2.85f-z*.112f,false);
 V door=facade+up*1.23f+x*.517f-z*.126f;
 box(door,x*.672f,up*1.13f,z*.084f,trim*.63f,CLAP);
 box(door-z*.109f,x*.572f,up*1.071f,z*.036f,V(.022f,.023f,.022f),CLAP);
 for(int i=-2;i<=2;i++)
  box(door-z*.162f+x*(.227f*i),x*.103f,up*1.f,z*.011f,V(.033f,.049f,.052f),CLAP);
 box(door-z*.18f+up*.498f,x*.43f,up*.286f,z*.026f,V(.011f,.013f,.015f),CLAP);
 box(door-z*.23f+x*.427f-up*.066f,x*.072f,up*.022f,z*.024f,V(.158f,.136f,.068f),CLAP);
 for(int i=0;i<3;i++)
  box(facade+up*(.033f+i*.071f)+x*.517f-z*(1.72f-i*.411f),x*.94f,up*.065f,z*.265f,plaster*.47f,CLAP);
 V porch=facade+up*2.53f-z*1.516f;
 for(float i:{-3.93f,-.315f,1.44f,3.99f}){
  V post=porch+x*i;
  beam(post-up*2.71f,post,.062f,sill);
  beam(post-up*.37f,post+x*(i<0?.31f:-.31f),.041f,dark);
  box(post-up*2.37f,x*.12f,up*.21f,z*.114f,V(.113f,.105f,.09f),CLAP);
 }
 box(porch,x*4.32f,up*.078f,z*.071f,dark,POST);
 panel(porch-x*4.36f-z*.27f,porch+x*4.36f-z*.27f,facade+x*4.36f+up*2.83f,facade-x*4.36f+up*2.83f,tile,ROOF);
 for(int i=0;i<18;i++){
  V b=porch+x*(i*.455f-4.f);
  beam(b-up*.035f,b+z*1.53f+up*.23f,.038f,tile);
 }
 // A wet lean-to on the left catches the overcast sky. Narrow hanging cords
 // and a water barrel keep the silhouette on a human scale.
 V side=o-x*5.96f-z*.063f;
 box(side+up*.967f,x*1.395f,up*1.21f,z*2.187f,plaster*.326f,CLAP);
 V wall=side-z*2.19f;
 for(int i=0;i<13;i++)
  box(wall+x*(.208f*i-1.26f)+up*1.06f,x*.097f,up*1.074f,z*.031f,sill*rng.f(.54f,1.48f),CLAP);
 V sh=side+up*2.41f;
 panel(sh-x*1.69f-z*2.45f-up*.292f,sh+x*1.58f-z*2.45f+up*.298f,sh+x*1.58f+z*2.45f+up*.298f,sh-x*1.69f+z*2.45f-up*.292f,tile*2.54f,ROOF);
 beam(sh-x*1.69f-z*2.45f-up*.292f,sh+x*1.58f-z*2.45f+up*.298f,.067f,dark);
 V tank=wall-x*.53f-z*.667f;
 roundBar(tank-up*.12f,tank+up*1.05f,.389f,.391f,V(.038f,.061f,.052f),CLAP,11);
 for(int j:{1,4})roundBar(tank+up*(.23f*j),tank+up*(.23f*j+.045f),.413f,.405f,dark,POST,11);
