  // 店内小物仍合并进一间房的一次提交。各店用自己的伪随机序列，避免影响室外布局。
  function spun(profile,n,c,x,y,z,type=4){add(lathe(profile,n),c,x,y,z,1,1,1,type);}
  function roll(r,t,c,x,y,z,type=4,rx=0,ry=0){add(new T.TorusGeometry(r,t,5,18),c,x,y,z,1,1,1,type,rx,ry);}
  function deskLamp(x,y,z,k,green=false){
   spun([[0,0],[.116,0],[.121,.012],[.111,.029],[.075,.035],[.068,.048],[.031,.062],[.023,.101],[.014,.107],[.014,.314],[.031,.32],[.034,.344],[.015,.36],[.012,.438]],15,0x9e6f38,x,y,z);
   add(pendantShade,green?0x639464:0xd59a4c,x,y+.424,z,.164,.201,.164,11);
   orb3(0xfed49a,x,y+.327,z,.052,.066,.049,2);
   roll(.16,.005,bronzeC,x,y+.333,z,4,pi/2);
   pot(bronzeC,x,y+.534,z,.053,.024,.053,4);
   pot(0xa37644,x+.061*k,y+.287,z,.0025,.184,.0025,4);
   orb3(bronzeC,x+.061*k,y+.191,z,.012,.017,.012,4);
  }
  function giftBox(x,y,z,w,h,d,c){
   slab(c,x,y+.5*h,z,w,h,d,1);
   slab(c,x,y+h-.014,z,w+.013,.037,d+.013,3);
   slab(bone,x,y+.5*h,z,.036,h+.012,d+.017,3);
   slab(0xd6a464,x,y+.5*h,z,w+.015,h+.014,.031,3);
   for(let k of [-1,1])add(hook,bronzeC,x+.04*k,y+h+.031,z,.043,.018,.042,3,0,.17,.35*k);
  }
  function envelope(x,y,z,w=.201,h=.108,angle=0){
   slab(0xe6d0aa,x,y,z,w,h,.009,1,0,0,angle);
   for(let s of [-1,1])slab(0xad8759,x+s*.246*w,y+h*.195,z+.005,w*.571,.003,.002,1,0,0,s*.5+angle);
   pot(0x9c1d25,x,y-h*.024,z+.007,.017,.005,.017,14,pi/2);
   if(w>.201)slab(0x295440,x+.383*w,y+.297*h,z+.008,.023,.028,.002,1,0,0,angle);
  }
  function parcel(x,y,z,w,h,d){
   let twine=0x6e4831;
   slab(0xb78650,x,y+.5*h,z,w,h,d,1);
   slab(twine,x-.16*w,y+h*.5,z,.006,h+.006,d+.005,0);
   slab(twine,x,y+h*.5,z,w+.005,.006,d+.009,0);
   for(let j=0;j<2;j++)slab(0xb98b54,x+j*.008,y+h+.001,z,w*.51-j*.021,.003,d*.89-j*.018,1);
   slab(0xf3e3c8,x+w*.16,y+h*.591,z+d*.5+.006,.088,.059,.002,1,0,0,.061);
   for(let j=0;j<3;j++)slab(0x503731,x+w*.16,y+h*.706-j*.012,z+d*.5+.0074,j%2?.052:.068,.002,.001,1,0,0,.061);
   slab(0x8a2930,x-.371*w,y+h*.739,z+d*.5+.004,.037,.038,.002,1);
  }
  function leaves(x,y,z,flower=0){
   let bush=flower!==0,H=bush?.131+R()*.069:.231,d=bush?.101:.12;
   if(bush){
    let c=flower===3?0x396775:flower===2?0xb28445:0x975035;
    spun([[.001,0],[.071,0],[.072,.014],[.068,.024],[.094,H-.029],[.1,H-.028],[.102,H-.019],[.102,H-.006],[.097,H],[.091,H],[.089,H-.019]],18,c,x,y,z,10);
    pot(0x3d271b,x,y+H-.017,z,.092,.013,.092,5);
    for(let j=0;j<7;j++){
     let a=tau*j/7;
     add(pepperCut,j%2?0x67412a:0x31281b,x+.067*S(a),y+H-.011,z+.071*C(a),.017,.006,.014,1,0,j);
    }
    for(let j=0;j<2;j++)roll(.089,.004,0xc19b6d,x,y+H-.037-j*.007,z,1,pi/2);
   }else{
    add(clayPot,0x974824,x,y,z,.243,.254,.243,10);
   }
   let count=bush?17:7;
   for(let j=0;j<count;j++){
    let a=2.399*j+x*.446,stem=.017+.019*R();
    let shade=j%2?0x1d5732:0x587c35;
    let k=bush&&j<5;
    if(k)shade=flower===1?0xb22925:flower===3?0xe7c390:0x527b4b;
    let len=(.179+.118*R())*(bush?1:1.179);
    add(flower===2?leafSword:leafHeart,shade,x+stem*S(a),y+H-.019,z+stem*C(a),flower===2?.047:.054+R()*.044,len,len,17,k?.11+R()*.29:.322+.62*j/count,a);
   }
   if(bush)for(let j=0;j<(flower===2?5:3);j++){
    let a=j*2.399+.415,L=.142+.167*R();
    let m=x+.047*S(a),n=z+.044*C(a),t=y+H+L;
    pot(0x54713a,m,y+H+L*.5-.009,n,.005,.019+L,.005,17);
    let palette=flower===1?[0xeebf41,0xffca48]:flower===2?[0x8e2236,0xc23643]:[0xc34b47,0xef6864];
    let width=.022+.007*C(j*3+x),h=.055+.011*S(j*3+z);
    orb3(0x78521f,m,t+.012,n,.012,.019,.012,14);
    for(let r=0;r<6;r++){
     let radius=width*(r%2?.773:1.06);
     add(tulipPetal,palette[r%2],m,t-.013,n,radius,h*(r%2?1.051:.97),radius,17,.031+.118*S(4*r+x),a+r*pi/3);
    }
    if(j%2===0)add(leafSword,0x567736,m,t-.68*L,n,.031,L*.67,L*.67,17,.339,a);
   }
  }
  // 逐个改变面团膨起和割线，刀痕的侧壁法线由实模重算。
  function loaf(x,y,z,a,h,d,turn,c,n){
   const strips=[-1,-.977,-.912,-.821,-.673];
   for(let v of [-.446,0,.446]){
    for(let d of [-.162,-.105,-.062,-.031,.01,.049,.077,.133])strips.push(v+d);
   }
   strips.push(.673,.821,.912,.977,1);
   const bun=new T.PlaneGeometry(1,1,strips.length-1,16),p=bun.attributes.position;
   let bias=.052*S(n*5.31),slope=.214+.065*C(n*4.167);
   for(let i=0;i<p.count;i++){
    let u=strips[i%strips.length],phi=-p.getY(i)*tau;
    let f=sqrt(max(0.,1.-u*u)),v=f*C(phi),w=f*S(phi);
    let delta=Math.min(abs(u),abs(abs(u)-.446));
    let cut=Math.exp(-delta*delta/.00449)*smooth((C(phi)-.456)*1.992);
    let rise=(v<0?v*.584:Math.pow(v,.749))*(.96+.082*S(4*u+6*w+n*2.61))+.503;
    let rough=.022*S(9*u+17*w+n)+.023*C(2*u-9*w+3*n);
    let X=u+f*f*(.236*w+bias+rough);
    p.setXYZ(i,X,Math.max(.0,rise-cut*slope),w*(.981+.069*S(3*u-n)));
    bun.attributes.uv.setXY(i,cut,rough);
   }
   bun.computeVertexNormals();
   add(bun,c,x,y,z,a,h,d,18,0,turn);
  }
  function baker(x,start,side){
   for(let r=0;r<2;r++){
    let y=start+.265*r,z=2.046-.391*r;
    slab(0x593b2c,x,y+.018,z,1.532,.036,.373);
    for(let k of [-1,1]){
     slab(0x8e6b44,x+k*.745,y+.049,z,.026,.061,.367);
     slab(0x76553a,x,y+.047,z+k*.177,1.473,.043,.024);
     if(r)for(let v of [-1,1])pot(0x383438,x+.706*k,start+.136,z+.134*v,.014,.27,.014,4);
    }
    for(let j=-5;j<=5;j++)slab(0xb37c48,x+.136*j,y+.041,z,.014,.014,.32);
    let long=(r===0)!==(side>0),N=long?4:5,L=1.406/N;
    for(let j=0;j<N;j++){
     let u=x+(j-(N-1)*.5)*L+.012*S(j*3.82);
     let c=[0xad551c,0xbd7530,0xb46526,0x944020,0xca7641][(j+r*4+2+side)%5];
     loaf(u,y+.046,z+.036*C(j*5+side),L*(.451+.035*S(j+side)),.092+.014*R(),long?.086:.116,.239*S(7*j+x),c,j+3*side-r);
    }
   }
   for(let j of [-1,1]){
    let u=x+.472*j;
    pot(bronzeC,u,1.071,2.227,.049,.012,.03,4);
    pot(bronzeC,u,1.106,2.242,.007,.064,.007,4,-.22);
    slab(0x844f26,u,1.122,2.258,.221,.114,.012,4,-.224);
    slab(0xf0d59a,u,1.123,2.266,.207,.101,.007,25+(side>0?2:0)+(j>0?1:0),-.224);
   }
  }
  function letterOffice(x,y,z,s){
   let u=x-.321*s;
   if(s<0){
    slab(0x263f34,u,y+.034,z,.407,.064,.289);
    pot(0x2b493e,u,y+.199,z,.161,.159,.161,10,pi/2);
    pot(0xb79154,u,y+.199,z+.069,.149,.029,.149,4,pi/2);
    pot(bone,u,y+.199,z+.084,.136,.007,.136,1,pi/2);
    for(let j=0;j<20;j++){
     let a=j*tau/20;
     slab(ebony,u+.114*S(a),y+.199+.114*C(a),z+.09,.005,j%5?.019:.033,.004,1,0,0,-a);
    }
    pot(ebony,u,y+.199,z+.094,.016,.012,.016,4,pi/2);
    slab(red,u+.034,y+.241,z+.094,.008,.113,.005,1,0,0,-.699);
    pot(0x654525,u,y+.356,z,.026,.097,.026,4);
    spun([[.002,0],[.134,0],[.204,.028],[.214,.037],[.211,.044],[.132,.011],[.001,.01]],20,0x97704b,u,y+.39,z);
    parcel(u-.036,y+.398,z,.211,.145,.112);
   }else{
    deskLamp(u-.146,y,z,s,true);
    for(let j=0;j<3;j++)envelope(u+.208+j*.047,y+.169,z+j*.045,.263,.164,-.04*j);
    slab(0x6d4128,u+.241,y+.06,z,.41,.116,.257);
    slab(0x33261f,u+.241,y+.085,z+.129,.353,.024,.011);
   }
   for(let j=0;j<3;j++)parcel(x+s*(.214+.239*(j%2)),y+(j===2?.175:0),z-.153,.231,.174,.24);
   for(let j=0;j<4;j++)slab(bone,x+s*.155,y+.008+j*.011,z+.122,.246,.013,.169,1,0,.09*j);
   let a=x+s*.533;
   slab(0x3e191a,a,y+.021,z+.147,.155,.041,.101);
   spun([[0,0],[.057,0],[.062,.009],[.06,.026],[.026,.04],[.019,.083],[.034,.093],[.041,.108],[.031,.125],[.002,.133]],11,0x733424,a,y+.041,z+.149,0);
   // 信件分格的侧壁一直延伸至背板，每格有纸张或留空。
   slab(0x402417,x,1.711,.521,1.563,1.454,.046);
   for(let j=0;j<=5;j++)slab(oak,x+(j-2.5)*.304,1.711,.672,.036,1.484,.292);
   for(let j=0;j<=5;j++){
    let h=1.006+j*.276;
    slab(oak,x,h,.679,1.543,.034,.324);
    for(let i=-2;i<=2&&j<5;i++){
     let ax=x+i*.304;
     slab(bronzeC,ax,h,.847,.083,.022,.016,4);
     if(R()<.61){
      slab(bone,ax,h+.035,.665,.235,.029,.14,1,0,.086);
      if(R()<.81)envelope(ax,h+.114,.742,.211,.132,.08*S(j+i));
     }
    }
   }
  }
