  // 转角打磨后的木玩具、榉木脚轮和铆压出来的铜圈。采用真实毫米尺寸，锁住曲面纹理。
  function toyBlock(c,x,y,z,w,h,d,kind=32){
   let g=roundStock.clone(),p=g.attributes.position,n=g.attributes.normal;
   let bevel=Math.min(.005,w*.133,h*.142,d*.137);
   for(let j=0;j<p.count;j++){
    p.setXYZ(j,Math.sign(p.getX(j))*(.5*w-bevel)+n.getX(j)*bevel,Math.sign(p.getY(j))*(.5*h-bevel)+n.getY(j)*bevel,Math.sign(p.getZ(j))*(.5*d-bevel)+n.getZ(j)*bevel);
   }
   add(g,c,x,y,z,1,1,1,kind);
  }
  function woodenTrain(x,y,z){
   y+=.003;
   for(let s of [-1,1])toyBlock(0x452d18,x,y+.006,z+.113*s,1.491,.011,.031);
   const wheel=lathe([[.001,-.017],[.042,-.017],[.052,-.013],[.055,-.009],[.055,.01],[.051,.016],[.041,.016],[.039,.013],[.001,.013]],18);
   for(let j=0;j<4;j++){
    let p=x-.532+j*.351,c=j===0?0x164235:j===1?0x952739:j===2?0x154b4e:0xb07430;
    let h=y+.128;
    toyBlock(0x794929,p,h-.047,z,.329,.031,.18);
    toyBlock(0x402516,p,h-.063,z,.309,.011,.173);
    if(j)roll(.016,.004,0xaf7227,p-.176,h-.048,z,4,pi*.5);
    if(j===1){
     toyBlock(c,p,h+.012,z,.293,.092,.181);
     for(let k=-1;k<=1;k++){
      pot(0x543820,p+.08*k,h+.096,z,.04,.224,.04,0,pi/2);
      for(let s of [-1,1])pot(0xb47a47,p+.08*k,h+.096,z+.112*s,.035,.003,.035,33,pi/2);
     }
     pot(0x603a21,p-.043,h+.162,z,.037,.209,.037,0,pi/2);
     pot(0xa46536,p-.043,h+.162,z+.105,.033,.003,.033,33,pi/2);
     for(let u of [-.114,.114])toyBlock(0xe4b369,p+u,h+.009,z+.092,.008,.076,.011,4);
    }else if(j){
     toyBlock(c,p,h+.041,z,.293,.156,.179);
     for(let k=-1;k<=1;k++){
      let u=p+.089*k;
      toyBlock(0x482711,u,h+.056,z+.091,.069,.08,.009);
      toyBlock(0xdfb471,u,h+.056,z+.096,.058,.071,.007);
      toyBlock(0x613622,u,h+.057,z+.1,.004,.07,.004);
      toyBlock(0xc28f45,u,h+.077,z+.1,.064,.004,.007,4);
      toyBlock(0xd0a260,u,h+.012,z+.095,.073,.008,.016);
     }
     toyBlock(0xd2a766,p,h+.122,z,.315,.011,.194);
     toyBlock(0x35251b,p,h+.14,z,.327,.027,.205);
     for(let k of [-1,1])toyBlock(0xe0b472,p,h-.012,z+k*.09,.277,.006,.004,4);
    }else{
     pot(ink,p-.033,h+.046,z,.081,.225,.081,10,0,0,pi*.5);
     for(let u of [-.141,-.094,.021])pot(0xb78642,p+u,h+.046,z,.086,.013,.086,4,0,0,pi/2);
     spun([[.003,.115],[.032,.12],[.032,.137],[.024,.141],[.022,.19],[.037,.214],[.038,.22],[.022,.22],[.021,.198]],14,0x472d18,p-.094,h,z,32);
     pot(bronzeC,p-.094,h+.217,z,.04,.013,.04,4);
     toyBlock(red,p+.103,h+.038,z,.119,.135,.143);
     for(let s of [-1,1])toyBlock(red,p+.102+s*.047,h+.162,z,.025,.129,.143);
     toyBlock(ink,p+.096,h+.234,z,.169,.033,.181);
     toyBlock(0xe4b469,p+.099,h+.22,z,.165,.012,.173,4);
    }
    for(let k of [-1,1]){
     pot(0x392313,p+.09*k,y+.066,z,.015,.247,.015,0,pi/2);
     for(let s of [-1,1]){
      add(wheel,0x64361e,p+.09*k,y+.066,z+.111*s,1,1,1,32,pi*.5*s);
      pot(0xac3323,p+.09*k,y+.066,z+.126*s,.036,.007,.036,10,pi/2);
      pot(0xd79c4e,p+.09*k,y+.066,z+.133*s,.015,.009,.015,4,pi/2);
      toyBlock(0x533221,p+.09*k,y+.066,z+.138*s,.019,.003,.002,4);
     }
    }
   }
  }
  function plush(x,y,z){
   let tan=0xb57c46,ear=0x794431;
   let feltSeed=743;
   const random=()=>((feltSeed=Math.imul(1664525,feltSeed)+1013904223>>>0)>>>8)/16777216;
   const pad=(c,X,Y,Z,r,h,t,shape=0,tilt=0)=>{
    const g=new T.SphereGeometry(1,shape===1?27:17,shape===1?19:12),p=g.attributes.position;
    for(let j=0;j<p.count;j++){
     let u=p.getX(j),v=p.getY(j),w=p.getZ(j);
     // 车缝收紧的弧线、头部两颊和耳窝。绒面纹理沿原裁片 UV 生长。
     let stitch=Math.exp(-u*u/.0026)*(.013+.008*S(v*113.));
     if(shape===1){u*=1-.172*v+.014*S(v*6.);v*=.884+.12*abs(v);w+=.126*max(w,0)*max(-v,0);}
     if(shape===2)w-=.41*Math.exp(-4*(u*u+v*v))*max(w,0);
     if(shape===3){v*=.811+.19*max(-v,0);w+=.127*w*u;}
     let lump=.014*C(u*9+v*6+w*13)+.013*S(v*12+u*6)-stitch;
     p.setXYZ(j,u*(1.+lump),v*(1.+lump),w*(1.+lump));
    }
    g.computeVertexNormals();
    add(g,c,x+X,y+Y,z+Z,r,h,t,19,0,0,tilt);
    if(shape===0)return;
    // 沿面片法线播种长短不齐的外层纤维，只覆盖头、耳、口鼻和躯干。
    let pos=[],norm=[],uv=[];
    let a=V(),b=V(),d=V(),w=V(),N=V(),U=V(),D=V(),scale=V(r,h,t);
    let hairs=shape===1?(Y>.4?902:244):shape===2?92:137;
    for(let j=0;j<hairs;j++){
     let tri=Math.floor(random()*g.index.count/3)*3;
     let m=g.index.getX(tri),i=g.index.getX(tri+1),k=g.index.getX(tri+2);
     a.fromBufferAttribute(p,m);b.fromBufferAttribute(p,i);d.fromBufferAttribute(p,k);
     let u=random(),v=random();
     if(u+v>1){u=1-u;v=1-v;}
     w.copy(a).multiplyScalar(1-u-v).addScaledVector(b,u).addScaledVector(d,v);
     if(w.z<-.4&&random()>.48)continue;
     N.copy(w).divide(scale).normalize();
     D.set(.8*random()-.4,-1.,.66*random()-.33);
     U.crossVectors(D,N).normalize();
     D.crossVectors(N,U).normalize();
     let reach=.0018+random()*.00349,breadth=.00039+random()*.00047;
     let root=w.multiply(scale).addScaledVector(N,-.00037);
     let dis=.197+.76*random();
     for(let s of [-1,1,0]){
      a.copy(root);
      if(s)a.addScaledVector(U,s*breadth);
      else a.addScaledVector(N,reach*.849).addScaledVector(D,reach*dis);
      pos.push(a.x,a.y,a.z);
      norm.push(N.x,N.y,N.z);
      uv.push(.152+.127*s,.514);
     }
    }
    const fur=new T.BufferGeometry();
    for(let [name,data,n] of [['position',pos,3],['normal',norm,3],['uv',uv,2]])
     fur.setAttribute(name,new T.Float32BufferAttribute(data,n));
    add(fur,c,x+X,y+Y,z+Z,1,1,1,43,0,0,tilt);
   };
   pad(tan,0,.208,0,.152,.207,.134,1);
   pad(tan,0,.491,0,.171,.157,.151,1,-.073);
   pad(0xe7bf92,-.004,.451,.134,.088,.067,.066,3);
   const needle=(pts,r,c)=>add(new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(v=>V(...v))),9,r,5),c,x,y,z,1,1,1,13);
   orb3(0x39211c,x-.006,y+.476,z+.195,.029,.019,.014,34);
   needle([[-.006,.47,.198],[-.007,.447,.201],[-.008,.431,.2]],.0026,0x482518);
   for(let s of [-1,1]){
    let y0=.534-.008*s;
    pad(tan,.126*s,.591-.006*s,0,.072,.074,.059,2,-.22*s);
    pad(ear,.126*s,.591-.006*s,.025,.046,.051,.033,2);
    orb3(0x1d1312,x+.074*s,y+y0,z+.133,.016,.018,.016,34);
    orb3(0xead8ae,x+.074*s-.005,y+y0+.006,z+.146,.003,.003,.003,14);
    needle([[-.008,.433,.199],[.005*s-.005,.427,.197],[.018*s-.005,.423,.189],[.031*s-.005,.431,.189]],.0022,0x422418);
    pad(tan,.124*s,.089,.109,.071,.086,.156);
    pad(ear,.124*s,.089,.239,.043,.061,.037,2);
    pad(tan,.159*s,.253,.023,.063,.14,.069,0,.491*s);
    // 绒面蝴蝶结的翻折、结心和下垂丝带。
    const loop=new T.CylinderGeometry(1,1,1,13,5,true),lp=loop.attributes.position;
    for(let j=0;j<lp.count;j++){
     let u=lp.getY(j)+.5,v=lp.getX(j),w=lp.getZ(j);
     let m=.011+.035*Math.pow(u,.754);
     lp.setXYZ(j,s*(.001+.074*u+.011*v*u),.015*u+v*m,.01+w*(.01+m*.346)-.026*u*u+.007*C(v*7));
    }
    loop.computeVertexNormals();
    add(loop,0xba273b,x,y+.365,z+.139,1,1,1,35,0,0,.063*s);
    const tail=new T.PlaneGeometry(1,1,5,7),p=tail.attributes.position;
    for(let j=0;j<p.count;j++){
     let u=.5-p.getY(j),v=p.getX(j);
     p.setXYZ(j,s*(.046*u+.042*v+.013),-.092*u-.025*abs(v)*u,.01*C(7*v)-.009*u+.019*S(6*u));
    }
    tail.computeVertexNormals();
    add(tail,0x8f182e,x,y+.369,z+.149,1,1,1,35);
   }
   orb3(0xa72634,x,y+.363,z+.151,.028,.031,.027,35);
  }
