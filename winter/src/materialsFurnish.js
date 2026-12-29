  // 板壁、踢脚板、书柜。高处住宅和背街保留各自生活陈设。
  const cafe=shop==="CAFÉ"&&!level;
  const shopDisplay=shop&&!level;
  const roomWood=[0x5e321a,0x795033,0x543026,0x683632][(index+level)%4];
  const schemes={"BAKERY":[20,0xc8a676],"NOËL":[21,0x58705d],"TOYS":[22,0x78a3a3],"POST":[23,0x898e98],"FLORA":[24,0x8f976d]};
  const wallpaper=cafe?0x638065:shopDisplay?schemes[shop][1]:[0xa57c4a,0xbba27c,0x769084,0x826349][(index+level)%4];
  const cutoff=Math.min(2.96,top-.091);
  slab(wallpaper,0,cutoff*.5,-1.805,w-.22,cutoff,.15,12);
  for(let i of [-1,1]){
   slab(ebony,0,.162,i*(i<0?1.68:2.54),w-.22,.214,.087);
   slab(ebony,i*(w*.5-.225),.162,0,.072,.214,5.32);
   slab(roomWood,0,cutoff-.138,i*(i<0?1.689:2.54),w-.25,.122,.148);
  }
  for(let n=-3;n<=3;n++)slab(roomWood,n*.895,cutoff*.5,-1.711,.047,cutoff,.054);
  for(let n=0;n<3;n++)slab(roomWood,0,.27+n*.194,-1.702,w-.23,.172,.058);
  slab(0x704323,0,.811,-1.683,w-.231,.042,.11);
  // 背窗后有暖灯、旧木盒和收好的布。后隔断与窗台之间约 0.75 m。
  for(let side of [-1,1]){
   let x=side*ax;
   slab(0x805335,x,1.019,-2.21,1.213,.069,.487);
   for(let q of [-1,1])slab(ebony,x+.503*q,.53,-2.21,.056,.957,.365);
   for(let n=0;n<3;n++){
    let q=x+side*.259,w=.297+R()*.069,a=.08+.036*n;
    slab(pick(),q,1.079+.056*n,-2.231,w,.054,.242,8,0,a);
    slab(0xcbb388,q,1.08+.056*n,-2.237,w-.013,.041,.242,1,0,a);
   }
   if(!level&&shop){
    deskLamp(x-side*.315,1.054,-2.213,side,index%2===0);
   }
  }
  function print(x,y,z,width,height,type){
   slab(0x623513,x,y,z-.013,width+.072,height+.069,.041);
   slab(0xdec8a2,x,y,z+.012,width+.025,height+.022,.024,1);
   slab(bone,x,y,z+.027,width,height,.014,type);
  }
  for(let b of [-1,1]){
   let x=b*1.754;
   const shelves=cafe||(shopDisplay&&b>0)||(!shopDisplay&&(index+level+(b>0?1:0))%3===0);
   if(!shelves){
    print(x,1.645,-1.634,shopDisplay?.916:1.066,shopDisplay?.916:.836,shopDisplay?schemes[shop][0]:16);
    slab(roomWood,x,.543,-1.434,1.597,.902,.53);
    slab(0x986745,x,1.022,-1.428,1.657,.066,.571);
    for(let k=0;k<4;k++){
     slab(roomWood,x,.219+.213*k,-1.148,1.466,.18,.041);
     for(let j of [-1,1])pot(bronzeC,x+j*.435,.217+.213*k,-1.111,.025,.057,.025,4,pi/2);
    }
    continue;
   }
   const rows=level&&top<2.61?4:5;
   let ht=.244+rows*.453;
   slab(0x2d1a16,x,ht*.5,-1.639,1.603,ht,.117);
   for(let q of [-1,1])slab(roomWood,x+.771*q,ht*.5,-1.418,.074,ht,.403);
   slab(0x734225,x,ht+.019,-1.413,1.691,.086,.49);
   slab(0x452819,x,.152,-1.389,1.59,.171,.485);
   for(let r=0;r<rows;r++){
    let y=.241+r*.453;
    slab(roomWood,x,y,-1.387,1.547,.045,.471);
    if(cafe)slab(0x975631,x,y-.013,-1.149,1.55,.023,.018);
    if(cafe&&((b>0&&r===2)||(b<0&&r===3))){
     // 咖啡罐和小瓷盅替代重复书墙
     for(let n=-2;n<=2;n++){
      let c=x+.266*n;
      let a=.172+R()*.106;
      pot(n%2?0xb57039:0x315240,c,y+.023+a*.5,-1.361,.088,a,.088,4);
      pot(bronzeC,c,y+.031+a,-1.361,.092,.023,.092,4);
      pot(bronzeC,c,y+.049+a,-1.361,.029,.019,.029,4);
      slab(0xdec992,c,y+.041+a*.44,-1.276,.111,.064,.012,n%2?29:30);
     }
     continue;
    }
    if(shopDisplay&&!cafe){
     if(shop==="POST"){
      // 空格与已包扎的邮件分开，横向堆叠的邮件让墙后有实际进深。
      for(let u=-2;u<=2;u++){
       const X=x+u*.291;
       if(u<2)slab(0x4d2c19,X+.145,y+.221,-1.387,.023,.412,.424);
       if((r*3+u)%4===1)continue;
       let high=2+Math.floor(4*R());
       for(let n=0;n<high;n++){
        slab(n%2?0x916743:0xd4b685,X,y+.052+.057*n,-1.367,.235,.054,.351,1,0,.09*S(n+r));
        slab(0x693c29,X+.037,y+.052+.057*n,-1.37,.011,.055,.381,1);
       }
      }
      continue;
     }
     if(shop==="BAKERY"){
      // 陶罐与叠放的白瓷盘、茶碗。
      for(let u=-2;u<=2;u++){
       let X=x+u*.294,clr=u%2?0xc2b791:0xac794d;
       if((r+u)%2===0){
        for(let n=0;n<4;n++){
         let rad=.118-.006*n;
         pot(0xe2cdab,X,y+.043+.037*n,-1.382,rad,.036,rad,10);
         pot(0x713729,X,y+.057+.037*n,-1.382,rad+.003,.008,rad+.003,10);
        }
       }else{
        let h=.183+R()*.133;
        pot(clr,X,y+.023+h*.5,-1.353,.111,h,.111,10);
        pot(0x695732,X,y+.039+h,-1.353,.117,.042,.117,10);
        pot(0xb48a48,X,y+.067+h,-1.353,.028,.028,.028,4);
        slab(0xd3b483,X,y+.167,-1.25,.111,.063,.009,29+((u+4)%2));
       }
      }
      continue;
     }
     for(let u=-2;u<=2;u++){
      let X=x+u*.294,Y=y+.024;
      if((u+r)%5===3)continue;
      if(shop==="FLORA"){
       // 收纳陶盆，沿架面错落穿插几株刚发叶的盆苗。
       let H=.133+.032*C(r*6+u);
       add(clayPot,u%2?0x834831:0xad7441,X,Y,-1.391,.214,H,.214,10);
       if((u+r)%3===0){
        add(clayPot,0x884329,X,Y+H*.41,-1.391,.183,H,.183,10);
       }else for(let j=0;j<5;j++)add(leafHeart,j%2?0x355334:0x445f2a,X,Y+H*.86,-1.391,.043,.139+.067*R(),.173,17,.46+R()*.24,j*2.399);
      }else if(shop==="NOËL"&&r%2===0){
       let H=.139+R()*.16;
       pot(u%2?0x942526:0xeacda1,X,Y+H*.5,-1.378,.092,H,.092,3);
       pot(0x2e1911,X,Y+H+.015,-1.378,.004,.035,.004,1);
       pot(0xb48a48,X,Y+H*.42,-1.378,.094,.016,.094,4);
      }else{
       let h=.143+.169*R(),w=.192+.065*R();
       slab(pick(),X,Y+h*.5,-1.366,w,h,.301,0);
       slab(pick(),X,Y+h,-1.366,w+.008,.028,.314,1);
       slab(0xb88b50,X-w*.144,Y+h*.5,-1.366,.024,h+.032,.318,3);
      }
     }
     continue;
    }
    let cursor=-.72;
    if(cafe&&(r+b+1)%2===0){
     for(let q=0;q<3;q++)slab(pick(),x-.528,y+.055+.064*q,-1.336,.336,.062,.283,8,0,.13*q);
     cursor=-.344;
    }
    let count=0;
    while(cursor<.653&&count++<23){
     let thick=.049+R()*.067,H=.248+R()*.129;
     if(cursor+thick>.727)break;
     let tilt=cursor<-.49?.062:0;
     let off=cursor+thick*.5;
     slab(pick(),x+off,y+.024+H*.5,-1.348+.036*R(),thick,H,.236,8,0,0,tilt);
     cursor+=thick+.004+R()*.006;
    }
   }
  }
  if(cafe)print(0,2.016,-1.583,1.117,.919,15);
