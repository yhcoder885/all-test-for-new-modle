// 云杉在三套摄影机共用一套枝序。无论用户是否正在看它，树根和每根枝条的位置都不变。
// 跳过旧工程木料试算占用的随机数，街道与人物沿用自己的布局。
for(let i=0;i<553;i++)rand();
const fir=null,spruce=null,ridgeSpruce=null,closeForest=[];
const needles=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide});
const forestPainter=(()=>{
  const barkD={value:imageMap("grove_diff")},barkN={value:imageMap("grove_nor_gl")};
  const U={
    barkD,barkN,barkRelief:{value:spruceScales()},iceD:texset.snow_02_diff,iceN:texset.snow_02_nor_gl,
    clock:{value:0},wetWind:{value:1},heightLit:{value:15},glowField:{value:null},
    lightsClose:nearestLight, glassClose:glowNear,coverage:{value:null},
  };
  const {up,right,axisZ,dice,qu,point,identQ,newBuffer,wood,needles3D}=alpineNeedlePack();

  // 两种簇生密度、三种长度的枝系模板。米制树体矩阵固定一生，各相机仅分开提交其可见子集。
  function refinedFace(face,k,l,m,u,v,w){
    const x=u>=0,y=v>=0,z=w>=0;
    if(x&&y&&z){
      face(k,u,w);face(u,l,v);face(w,v,m);face(u,v,w);
    }else if(x&&y){
      face(k,u,m);face(u,v,m);face(u,l,v);
    }else if(x&&z){
      face(k,u,w);face(u,l,m);face(u,m,w);
    }else if(y&&z){
      face(k,l,w);face(l,v,w);face(w,v,m);
    }else if(x){face(k,u,m);face(u,l,m);}
    else if(y){face(l,v,k);face(v,m,k);}
    else if(z){face(m,w,l);face(w,k,l);}
    else face(k,l,m);
  }
  function model(length,nodes,loaded,number){
    const rng=dice(81187+number*8191),L=length;
    const spine=[],twigs=[],veins=[],snow=[],pockets=[],softBounds=[];
    let index=-1;
    const core=newBuffer(),fine=newBuffer(),veil=newBuffer(),bed=newBuffer();
    const loft=newBuffer(),compactP=[],compactN=[];
    const edge=.07+.044*rng(),skew=.047*(rng()-.5);
    const sag=.064+.037*rng()+loaded*.071;
    function center(f){
      return V(L*(skew*S(f*2.23*pi)+.012*C(f*15)-.0033*S(f*31)),
        L*(-sag*f-edge*S(f*pi)+.018*f*f+.011*S(f*8.2)),L*f);
    }
    for(let j=0;j<=nodes;j++)spine.push(center(j/nodes));
    const diameter=.008+.0125*L;
    const continuous=new T.CatmullRomCurve3(spine);
    wood(core,continuous.getPoints(nodes*2),t=>diameter*(1-.93*t)*(1+.111*C(t*nodes*tau)),9,.73,1,.17,true);
    function addTwig(a,b,rnd=rng()){
      let vec=b.clone().sub(a), d=vec.length();
      const width=clamp(.044*d+.017,.015,.042)*(length<.68?1.241:1.);
      const q=qu(vec.normalize()).multiply(new T.Quaternion().setFromAxisAngle(axisZ,tau*rnd));
      const tr=new T.Matrix4().compose(a,q,V(width*6.6,width*6.6,d));
      const cover=.78+.22*rng()+.2*a.z/L;
      twigs.push({a,b,d,width,tr,cover,index,factor:14.08*width+1.32*d});
      // 先在短枝的局部坐标中放两组细密针簇，视线接近时由上述空间针完全接替。
      for(let k=0;k<2;k++){
        const X=(k===0?right:up).clone().applyQuaternion(q);
        const N=(k===0?up:right).clone().applyQuaternion(q);
        for(let j=0;j<2;j++){
          let p=point(a,b,j?1.129:-.045);
          for(let i=0;i<2;i++){
            let A=p.clone().addScaledVector(X,(2*i-1)*width*1.38);
            let norm=X.clone().multiplyScalar((2*i-1)*.58).addScaledVector(N,.81);
            let h=veil.vert(A,norm,.025+.95*i,.024+.952*j,2,cover*(.83+j*.21),14.08*width+1.32*d,k+2*loaded);
            if(i&&j)veil.quad(h-3,h-2,h-1,h);
          }
        }
      }
    }
    function tuft(p,q,spread=1){
      addTwig(p,q);
      const stem=q.clone().sub(p);
      let side=V().crossVectors(up,stem).normalize();
      for(let s of [-1,1]){
        let t=.32+rng()*.22,u=point(p,q,t),w=stem.length()*spread*(.39+.33*rng());
        const v=u.clone().addScaledVector(stem,.33+.17*rng()).addScaledVector(side,w*s);
        v.y+=w*(rng()-.41);
        addTwig(u,v);
      }
    }
    for(let j=1;j<nodes;j++){
      let f=j/nodes,origin=spine[j],lean=(.29-.178*f)*L;
      for(let side of [-1,1]){
        const base=continuous.getPoint((j-rng()*.23)/nodes);
        const run=lean*(.788+.45*rng());
        const reach=(.116+.117*rng())*(1-.32*f)*L;
        const rise=(rng()*.15-.049-.047*loaded)*L*(1-.51*f);
        const axial=V(side*run,rise,reach);
        const limb=[base];
        const branches=length>1.7?5:length>.8?3:2;
        for(let u=1;u<=branches;u++){
          let s=u/branches;
          let ap=base.clone().addScaledVector(axial,s);
          ap.y+=L*(.041*s*s-(.032+.006*loaded)*S(pi*s)+.008*S(8*s+j*2.471));
          ap.x+=L*side*(.013*S(8*s+j*1.12)+.009*C(s*11+j*1.51));
          ap.z+=L*(.013*S(7*s+side*j)+.011*C(s*13));
          limb.push(ap);
        }
        // 枝条从枝领向外弯曲，分叉点和雪的支撑点共用同一条枝轴。
        // 松弛过尖的节段，保留新梢的转折。曲率较高的位置单独加环。
        const relaxed=limb.map((p,i)=>i>0&&i<branches?
          p.clone().lerp(point(limb[i-1],limb[i+1],.5),.423):p);
        const bend=new T.CatmullRomCurve3(relaxed);
        const radius=.003+.004*L;
        const swell=(t)=>radius*(1.-.721*t)*(1.+.416*Math.exp(-14*t));
        const chain=[limb[0]],fractions=[0];
        function step(t){
          chain.push(bend.getPoint(t));
          fractions.push(t);
        }
        if(L>1.18){
          const a=relaxed[0].distanceTo(relaxed[1]);
          step(min(.416,radius*2.043/max(.001,a))/branches);
        }
        for(let u=0;u<branches;u++){
          const v=(u+1)/branches,mid=.5*(v+fractions.at(-1));
          const chord=point(chain.at(-1),relaxed[u+1],.5);
          if(chord.distanceToSquared(bend.getPoint(mid))>(swell(mid)*.737)**2)step(mid);
          step(v);
        }
        index=veins.length;veins.push(chain);
        wood(fine,chain,(u,i)=>swell(fractions[i]),5,.82,1,.28+rng(),true);
        // 侧枝长出外斜和垂生的小枝，末梢因趋光而回转向上。
        const forward=axial.clone().normalize();
        const across=V().crossVectors(up,forward).normalize();
        const size=clamp(.168*L,.107,.307);
        for(let u=1;u<branches;u++) {
          for(let fdir of [-1,1]){
            let a=bend.getPoint((u-rng()*.51)/branches);
            let b=a.clone().addScaledVector(across,fdir*size*(.38+.32*rng()))
              .addScaledVector(forward,size*(.44+.46*rng()));
            b.y+=size*(rng()-.48);
            if(u===1&&fdir===side)b.y-=size*.37;
            if(u%2===1&&length>.8)tuft(a,b,.77);else addTwig(a,b);
          }
        }
        let A=limb[branches], B=A.clone().addScaledVector(forward,size*(.43+.31*rng()));
        B.y+=size*(.076+.37*rng());
        tuft(A,B,.71);
        if(length>1.7&&j%2){
          const low=bend.getPoint(2.6/branches);
          let end=low.clone().addScaledVector(forward,size*.67);end.y-=.83*size;
          tuft(low,end,.67);
        }
        if((loaded>.5||j%4===1)&&rng()<(loaded?.77:.28)){
          pockets.push({limb:relaxed,size,side,run});
        }
      }
      index=-1;
      if(j>nodes*.26){
        let a=continuous.getPoint((j+.25*rng())/nodes);
        let offset=.073*L;
        const b=a.clone().add(V(offset*(rng()-.5),offset*(.5+rng()),offset*(.76+.35*rng())));
        tuft(a,b,.85);
      }
    }
    const b=spine[nodes].clone().add(V(-.021,.041,.122).multiplyScalar(L));
    const terminal=point(spine[nodes],b,.55).add(V(L*.007,-L*.011,0));
    const socket=point(terminal,b,.714);
    wood(core,[spine[nodes],terminal,b],
      t=>diameter*(.114-.064*t),6,.795,1,.17,true);
    tuft(spine[nodes-1],b,.86);

    // 先沿长枝铺设被枝杈拦住的雪，再沿一部分侧枝延展，末端退薄、漏出下侧针叶。
    function ridge(chain,width,mass,id){
      const path=new T.CatmullRomCurve3(chain);
      // 中景骨架保存主脊和枝叉承托的方向。近景插入的截面以中景三角面为零位，
      // 当增加的皱褶低于像素时，坐标、法线一起退回该面，和远端几何连续。
      const ns=id?4:8, nr=id?5:6;
      const spans=2*ns,rings=2*nr;
      const phase=rng()*tau;
      const records=[];
      const begin=id?.087+.123*(.5+.5*C(phase)):loaded?.219:.447;
      const end=id?.735+.129*(.5+.5*S(phase)):loaded?.837+.049*C(phase):.686;
      const total=path.getLength()*(end-begin);
      const capRadius=min(total*.341,width*.956+mass*.391);
      let prev;
      for(let i=0;i<=spans;i++){
        const v=i/spans;
        // 两端的额外截面沿切线收口。末截面法线朝向枝梢，避免在侧枝尖端长出尖锥。
        const u=.5-.5*C(v*pi);
        const t=mix(begin,end,u);
        const q=path.getPointAt(t);
        const tangent=path.getTangentAt(t);
        let side=V().crossVectors(up,tangent).normalize();
        const spineUp=V().crossVectors(tangent,side).normalize().lerp(up,.29).normalize();
        const slope=clamp((1-min(u,1-u)*total/capRadius),0,1);
        const rim=Math.sqrt(max(0,1-slope*slope));
        // 越靠枝尖越轻薄，断口有风蚀，雪体沿木轴压进针叶层。
        const slab=.881+.122*S(phase+u*14.6)+.146*C(phase*2-u*24.1)+.074*S(u*37+phase);
        const w=width*rim*slab*(id?1.-.2*u:1.);
        const lift=mass*(.834+.162*S(u*15.8+phase)+.091*C(phase-u*31))*rim;
        const sheltered=.5+.5*C(u*12.73+2*phase);
        const row=[];
        for(let j=0;j<rings;j++){
          const a=tau*j/rings;
          const air=C(a),rise=S(a);
          const broken=.064*S(5*a+u*37.+phase)+.048*C(u*52.-a*3)+.031*C(13*a-u*127.);
          const bitten=1.+.113*S(9*u+phase+2*a)+.098*C(39*u-2*a)+broken;
          const margin=w*air*bitten;
          let p=q.clone().addScaledVector(side,margin+.112*w*S(u*11+phase));
          const sag=lift*(.121+.187*C(phase+u*18+3*a));
          const curl=lift*(.76+.24*sheltered);
          const H=lift*(rise*(rise<0?.922:1.)+.51+.102*C(u*29+a*3)+broken*.78)-sag*abs(air);
          p.addScaledVector(spineUp,H+min(.0032,width*.068)+curl*.152);
          p.z+=.046*w*S(a*2+u*15);
          let N=side.clone().multiplyScalar(air*.79).addScaledVector(spineUp,rise).normalize()
            .multiplyScalar(rim).addScaledVector(tangent,(u<.5?-1:1)*slope).normalize();
          const occlusion=1.-rim*max(0,-rise)*(.194+.156*sheltered);
          const cover=(.752+rim*(.169*S(a)+.613*broken)+.114*v)*occlusion;
          const k=bed.vert(p,N,t,j,3,cover,loaded,v);
          row.push({p,N,k});
          if(!(i%2||j%2)){
            let h=loft.vert(p,N,t,j,3,cover,loaded,v);
            // 封头已经汇成一点。此处只留扇形面，去掉贴在同一条边上的退化三角形。
            if(i&&j){
              if(i>2)loft.tri(h-nr-1,h-1,h-nr);
              if(i<spans)loft.tri(h-1,h,h-nr);
            }
            if(i&&j+2===rings){
              if(i>2)loft.tri(h-nr,h,h-2*nr+1);
              if(i<spans)loft.tri(h,h-nr+1,h-2*nr+1);
            }
          }
        }
        records.push(row);
        if(prev)snow.push([prev,q,w]);
        prev=q;
      }
      for(let i=0;i<spans;i+=4){
        const box=new T.Box3();
        for(let j=i;j<=i+4;j++)for(const pt of records[j])box.expandByPoint(pt.p);
        softBounds.push(box.expandByScalar(.014));
      }
      for(let i=0;i<=spans;i++)for(let j=0;j<rings;j++){
        const A=records[i-(i%2)][(j+(j%2))%rings], B=records[i+(i%2)][j-(j%2)];
        compactP.push(...point(A.p,B.p,.5).toArray());
        compactN.push(...point(A.N,B.N,.5).normalize().toArray());
        const K=records[i][j];
        // 平直的边保留原截面，转折大的边补一个真雪面的样点。相邻三角共享这项判定。
        const chord=point(A.p,B.p,.5),incline=point(A.N,B.N,.5).normalize();
        const deviation=K.p.distanceToSquared(chord);
        const loss=1.-incline.dot(K.N);
        K.refine=deviation>(.0035+.0018*L)**2||loss>.143;
      }
      const capStart=records[0][0].k,capEnd=records[spans][0].k;
      const link=k=>k<capStart+rings?capStart:k>=capEnd?capEnd:k;
      const face=(i,j,k)=>{
        i=link(i);j=link(j);k=link(k);
        if(i!==j&&j!==k&&i!==k)bed.tri(i,j,k);
      };
      const one=(a,b,c,ab,bc,ca)=>refinedFace(face,a.k,b.k,c.k,ab.refine?ab.k:-1,bc.refine?bc.k:-1,ca.refine?ca.k:-1);
      for(let i=0;i<spans;i+=2)for(let j=0;j<rings;j+=2){
        const a=records[i],b=records[i+1],c=records[i+2],q=(j+2)%rings;
        one(a[j],c[j],a[q],b[j],b[j+1],a[j+1]);
        one(c[j],c[q],a[q],c[j+1],b[q],b[j+1]);
      }
    }
    if(loaded||number===4)ridge(spine,L*(loaded?.106:.047),.014+L*(loaded?.047:.014),0);
    for(const p of pockets)ridge(p.limb,clamp(p.run*.281,.034,.133),.011+.085*p.run,1);

    // 两张投影均由实际枝轴生成。远距投影依然逐枝有深度，中央可透空到对侧枝组。
    const treeTop=newBuffer();
    for(let k=0;k<2;k++){
      let spans=1;
      for(let j=0;j<=spans;j++){
        const t=mix(-.032,1.217,j/spans),mid=center(t);
        for(let i=0;i<2;i++){
          // 重合的两斜面沿实际中轴折合，避免平视时仅剩一条窄边。
          const edge=mid.clone(),w=2*i-1,slope=k?-1:1;
          edge.x=L*w*.511;
          edge.y=L*(w*slope*.317-.077);
          const h=treeTop.vert(edge,V(-slope*.507,.861,0),i,j/spans,0,.78+.39*j/spans,loaded,k);
          if(i&&j)treeTop.quad(h-3,h-2,h-1,h);
        }
      }
    }
    const detailBed=bed.geo();
    detailBed.setAttribute("compactP",new T.Float32BufferAttribute(compactP,3));
    detailBed.setAttribute("compactN",new T.Float32BufferAttribute(compactN,3));
    return {L,spine,socket,veins,twigs,snow,loaded,number,softBounds,
      forms:[treeTop.geo(),core.geo(),fine.geo(),veil.geo(),detailBed,loft.geo()]};
  }

  const models=[];
  for(const [l,n] of [[.5,4],[1.31,6],[2.62,9]]){
    models.push(model(l,n,0,models.length),model(l,n,1,models.length+1));
  }

  // RGBA 图集。R 是枝雪、G 是受光深浅、B 是露出的木质，透明度来自针叶自身。
  // 逐层以透明度加权缩小颜色，每个小格分别保持过阈值的面积，避免远处枝冠闪烁、漏光。
  function foliageAtlas(){
    const N=256,W=N*4;
    const atlas=document.createElement("canvas");
    atlas.width=atlas.height=W;
    const c=atlas.getContext("2d",{willReadFrequently:true});
    const rng=dice(542883);
    function stroke(a,b,w,color){
      c.strokeStyle=color;c.lineWidth=w;
      c.beginPath();c.moveTo(a[0],a[1]);c.lineTo(b[0],b[1]);c.stroke();
    }
    function draw(i,callback){
      const x=i%4*N,y=Math.floor(i/4)*N;
      c.save();c.translate(x,y);c.beginPath();c.rect(3,3,N-6,N-6);c.clip();
      c.lineCap='round';c.lineJoin='round';callback();c.restore();
    }
    for(const m of models)for(let axis=0;axis<2;axis++)draw(m.number*2+axis,()=>{
      const L=m.L;
      const pos=p=>[(.5+(.85*p.x/L+(axis?-1:1)*.527*(p.y/L+.077))/1.202)*N,
         (p.z/L+.032)*N/1.249];
      for(let chain of [m.spine,...m.veins]){
        for(let j=1;j<chain.length;j++)stroke(pos(chain[j-1]),pos(chain[j]),(chain===m.spine?6:3)-j/chain.length*2,"rgb(9,80,240)");
      }
      for(let twig of m.twigs){
        const {a,b,width}=twig;
        const v=b.clone().sub(a).normalize();
        const X=V().crossVectors(up,v).normalize(),Y=V().crossVectors(v,X);
        stroke(pos(a),pos(b),1.5,"rgb(0,75,125)");
        for(let i=0;i<34;i++){
          let t=(i+rng())/34,z=i*2.39+rng()*.67;
          let u=point(a,b,t),k=width*(1.23+1.01*rng());
          let q=u.clone().addScaledVector(X,k*C(z)).addScaledVector(Y,k*S(z)).addScaledVector(v,k*.72);
          let slush=m.loaded&&S(z)>.21&&rng()<.23;
          let pigment=Math.round(78+46*rng()+43*t);
          stroke(pos(u),pos(q),1.39+1.19*rng(),"rgb("+(slush?86:0)+","+pigment+",0)");
        }
      }
      for(let [a,b,w] of m.snow){
        let r=w*1.39*N/L;
        stroke(pos(a),pos(b),r,"rgb(215,178,0)");
        for(let j=0;j<6;j++){
          let v=pos(point(a,b,rng()));
          stroke([v[0]+r*(rng()-.5),v[1]],v,r*.36,"rgb(189,201,0)");
        }
      }
    });
    for(let slot=0;slot<4;slot++)draw(12+slot,()=>{
      const axis=slot%2,icy=slot>=2;
      const pos=p=>[(.5+(axis?p.y:p.x)*2.396)*N,(p.z+.045)/1.174*N];
      const sorted=needles3D.leaves.slice().sort((a,b)=>axis?a.end.x-b.end.x:a.end.y-b.end.y);
      // 真实梢轴和投影梢轴都从叶枕开始收细。闭合的芽鞘在最后一轮叶枕之上。
      let n=0;
      for(const leaf of sorted){
        if(n++===43){
          c.fillStyle="rgb(0,103,246)";
          c.beginPath();c.ellipse(.5*N,1.041*N/1.174,.0127*2.396*N,.0298*N/1.174,0.,0,tau);
          c.fill();
          for(let j=0;j<12;j++){
            const t=j/12;
            stroke(pos(V(0,0,t*.976)),pos(V(0,0,(t+1/12)*.976)),16.14-9.32*t,"rgb(0,89,212)");
          }
        }
        const {start,middle,end,w,pigment,frosty}=leaf;
        const control=middle.clone().multiplyScalar(1.539).addScaledVector(start,-.28).addScaledVector(end,-.259);
        const points=new T.QuadraticBezierCurve3(start,control,end).getPoints(6).map(pos);
        // 近梢的蓝通道保存垂直于投影面的偏移，木轴占最上一个取值区间。
        // 同一针簇朝向或背向观察者的部分有不同的反照率；移动到背面时顺序反转。
        const front=clamp(.5+(axis?middle.x:middle.y)*4.57);
        const relief=Math.round(14+124*front);
        const frost=Math.round(frosty*(icy?211:87));
        const color=Math.round(pigment*(icy?121:116));
        const left=[],rightSide=[];
        for(let i=0;i<7;i++){
          const [x,y]=points[i],a=points[max(0,i-1)],b=points[min(6,i+1)];
          const dx=b[0]-a[0],dy=b[1]-a[1];
          const r=w*N*(.646+1.218*S(.281+.809*pi*i/6))*(i===6?.049:1);
          const f=r/max(.01,Math.hypot(dx,dy));
          left.push([x+dy*f,y-dx*f]);rightSide.push([x-dy*f,y+dx*f]);
        }
        c.fillStyle="rgb("+frost+","+color+","+relief+")";
        c.beginPath();c.moveTo(...left[0]);
        for(let i=1;i<7;i++)c.lineTo(...left[i]);
        for(let i=6;i>=0;i--)c.lineTo(...rightSide[i]);
        c.closePath();c.fill();
        stroke(points[0],points[1],w*N*1.8,"rgb(0,"+Math.round(color*.643)+","+Math.round(relief*.771)+")");
        for(let i=1;i<6;i++)stroke(points[i],points[i+1],i===5?.662:1.12,
          "rgb("+frost+","+Math.round(color*(1.071+.062*i))+","+Math.round(relief+.096*(148-relief))+")");
      }
    });
    return reduceNeedles(c,W,4,16);
  }
  /*fronds*/
  function reduceNeedles(c,W,grid,count){
    const base=new Uint8Array(c.getImageData(0,0,W,W).data.buffer);
    const tex=new T.DataTexture(base,W,W);
    let arr=base,mips=[],targets=[];
    for(let size=W;size>=1;size/=2){
      if(size!==W){
        let prev=arr;arr=new Uint8Array(size*size*4);
        const stride=size*8;
        for(let y=0;y<size;y++)for(let x=0;x<size;x++){
          const p=(y*size+x)*4,q=(2*y*size+x)*8;
          const a=prev[q+3],b=prev[q+7],c=prev[q+stride+3],d=prev[q+stride+7];
          const sum=a+b+c+d;
          if(!sum)continue;
          for(let k=0;k<3;k++){
            const j=q+k;
            arr[p+k]=(prev[j]*a+prev[j+4]*b+prev[j+stride]*c+prev[j+stride+4]*d)/sum+.5;
          }
          arr[p+3]=(sum+2)>>2;
        }
      }
      if(size>=grid*4){
        const side=size/grid;
        for(let i=0;i<count;i++){
          let x=(i%grid)*side,y=Math.floor(i/grid)*side;
          const hist=new Uint32Array(256);
          for(let u=y;u<y+side;u++)for(let j=x;j<x+side;j++)hist[arr[(u*size+j)*4+3]]++;
          if(size===W){
            let n=0;for(let a=112;a<=255;a++)n+=hist[a];
            targets[i]=n/(side*side);
          } else {
            let threshold=255,sum=0,goal=targets[i]*side*side;
            while(threshold>0&&sum<goal)sum+=hist[threshold--];
            const scale=clamp((size<128?126:112)/(threshold+1),.82,2.21);
            for(let u=y;u<y+side;u++)for(let j=x;j<x+side;j++){
              let p=(size*u+j)*4+3;
              arr[p]=min(255,Math.round(arr[p]*scale));
            }
          }
        }
      }
      mips.push({data:arr,width:size,height:size});
    }
    tex.mipmaps=mips;
    tex.minFilter=T.LinearMipmapLinearFilter;
    tex.magFilter=T.LinearFilter;
    tex.anisotropy=onCPU?1:2;
    tex.needsUpdate=true;
    return tex;
  }
  U.coverage.value=foliageAtlas();
  const shoulderTexture={value:frondAtlas()};

  // 灯丝在树内的静态漫射场。48 层深度切片，插值采用相邻两片，避免反复遍历四百颗灯。
  function supply(led){
    const data=new Float32Array(288*704);
    for(const bulb of led){
      const x0=(bulb.x+4)*5.875,y0=bulb.y*87/14,z0=(bulb.z+4)*5.875;
      for(let k=max(0,Math.floor(z0)-5);k<=min(47,z0+6);k++){
        const z=(k-z0)/5.875;
        const offset=(k%6)*48+(k/6|0)*88*288;
        for(let j=max(0,Math.floor(y0)-6);j<=min(87,y0+7);j++){
          const y=(j-y0)*14/87;
          for(let i=max(0,Math.floor(x0)-5);i<=min(47,x0+6);i++){
            const x=(i-x0)/5.875;
            const d2=x*x+y*y+z*z;
            if(d2<.86)data[offset+j*288+i]+=.053*(1.-d2/.86)**2/(.027+d2);
          }
        }
      }
    }
    // 汇总实际小梢的投影宽度。月光沿斜向贯穿冠层，天空从上方及侧上方散射；
    // 两种透射率与灯泡场同址，外侧透光的小枝和树内互相遮暗的枝序因此可区分。
    const mass=new Float32Array(data.length),spot=V();
    const idx=(x,y,z)=>x+48*(z%6)+288*(y+88*(z/6|0));
    function splat(m){
      const x=(spot.x+4)*5.875,y=spot.y*87/14,z=(spot.z+4)*5.875;
      const i=Math.floor(x),j=Math.floor(y),k=Math.floor(z);
      if(i<0||j<0||k<0||i>=47||j>=87||k>=47)return;
      for(let u=i;u<=i+1;u++)for(let v=j;v<=j+1;v++)for(let w=k;w<=k+1;w++){
        mass[idx(u,v,w)]+=m*(1-abs(x-u))*(1-abs(y-v))*(1-abs(z-w));
      }
    }
    const hero=closeForest.find(t=>t.hero);
    for(let br of hero.branches){
      for(let twig of br.prototype.twigs){
        spot.copy(twig.a).lerp(twig.b,.54).applyMatrix4(br.matrix);
        splat(twig.width*twig.d*br.scale*br.scale*63.);
      }
      for(let [a,b,w] of br.prototype.snow){
        spot.copy(a).lerp(b,.5).applyMatrix4(br.matrix);
        splat(w*a.distanceTo(b)*br.scale*br.scale*41.);
      }
    }
    const pixels=new Uint8Array(data.length*4);
    for(let y=87;y>=0;y--)for(let z=0;z<48;z++)for(let x=0;x<48;x++){
      const key=idx(x,y,z),o=key*4;
      const left=idx(max(0,x-1),y,z),right=idx(min(47,x+1),y,z);
      const front=idx(x,y,min(47,z+1)),back=idx(x,y,max(0,z-1));
      const cover=.5*mass[key]+.125*(mass[left]+mass[right]+mass[front]+mass[back]);
      let sky=255,moon=255;
      if(y<87&&x>0&&x<47&&z>0&&z<47){
        const k=idx(x,y+1,z)*4;
        const nw=idx(x-1,y+1,z+1)*4;
        const sw=idx(x+1,y+1,z-1)*4;
        const wh=idx(x-1,y+1,z)*4,no=idx(x,y+1,z+1)*4;
        sky=.63*pixels[k+1]+.17*pixels[nw+1]+.14*pixels[sw+1]+15.3;
        moon=.231*pixels[k+2]+.268*pixels[nw+2]+.25*pixels[wh+2]+.251*pixels[no+2];
      }
      pixels[o]=min(255,Math.round(115*data[key]));
      pixels[o+1]=Math.round(sky*Math.exp(-cover*.49));
      pixels[o+2]=Math.round(moon*Math.exp(-cover*.82));
      pixels[o+3]=Math.round(255*Math.exp(-cover*.33));
    }
    const tex=new T.DataTexture(pixels,288,704,T.RGBAFormat);
    tex.minFilter=tex.magFilter=T.LinearFilter;
    tex.needsUpdate=true;U.glowField.value=tex;
  }

  // 由近到远的夹层共用同一套轴心与风场。随投影角尺寸决定能否看清单针，
  // 不以自动画质的渲染比例重排枝条，避免转头或切换画质时冠层结构改变。
  // 与雪场共用阵风的主频率、方向与相位。承重枝延迟回弹，干梢的细振动来自本枝。
  // 附件、灯晕和离枝粉雪调用同一个位置函数，避免各自近似造成错位。
  const gustCode=`
    vec3 spruceWind(vec3 p,vec2 root,float H,float load,float tm,float weather){
      float height=clamp((p.y-(H<2.?.73:0.))/max(.81,H),0.,1.);
      float stretch=min(1.,length(p.xz-root)/clamp(.241*H,.446,2.6316));
      float phase=p.z*.47+p.y*1.03+p.x*.71;
      float lag=.63*load+.41*(1.-stretch);
      float local=tm-lag;
      float wave=local*1.51+phase+stretch*.327;
      float gust=.57*sin(local*.627+p.x*.084+p.z*.052)+.23*cos(p.z*.263-local*.335);
      float freedom=min(1.,.34+.16*H);
      float rate=mix(.274,1.,step(.1,weather));
      float force=(.006+.011*weather)*freedom*stretch*stretch*(1.-.34*load);
      float sway=force*((sin(wave)+.43*sin(1.86*wave))*(.929+.37*gust)+.65*gust);
      float lean=height*height*step(.01,length(root))*(.009+.017*weather)*freedom;
      sway+=lean*(.57*sin(tm*.627+root.x*.084+root.y*.052)+.23*cos(root.y*.263-tm*.335));
      p.xz+=vec2(1.,-.38)*sway*rate;
      p.y+=force*(.55*cos(wave*1.47)+.23*sin(phase+local*3.53))*rate;
      return p;
    }
  `;
  const VS=gustCode+`
    attribute vec4 tag;
    #ifdef SNOW_LOFT
      attribute vec3 compactP;
      attribute vec3 compactN;
    #endif
    uniform float clock,wetWind,heightLit;
    uniform vec4 lightsClose[6],glassClose[8];
    uniform float templateId,eyeScale;
    varying vec4 note;
    varying vec3 P,N,illum;
    varying vec3 restPhase;
    varying vec2 st;
    varying float hero;
    vec3 breeze(vec3 p){
      return spruceWind(p,instanceColor.xy,.01*floor(.5*instanceColor.z),mod(instanceColor.z,2.),clock,wetWind);
    }
    void main(){
      vec3 p=(instanceMatrix*vec4(position,1.)).xyz;
      vec3 localN=normal;
      #if !defined(ATLAS) && !defined(NEEDLE) && !defined(SNOW_LOFT)
      // 露木与图集中的同一根轴交接时，只把亚像素的横截面逐渐交还给投影。
      // 枝轴、端点和依附该枝的所有子梢没有纵向位移。
      if(tag.x==1.&&tag.w>0.){
        float span=templateId<1.5?.5:templateId<3.5?1.31:2.62;
        float grade=clamp(.443+.241*span*length(instanceMatrix[0].xyz),.57,1.);
        float close=distance(cameraPosition,p)*eyeScale/grade;
        float taper=tag.w>.1?smoothstep(3.55,4.852,close):smoothstep(2.997,3.86,close);
        p-=mat3(instanceMatrix)*normal*(mod(tag.w,.1)*taper);
      }
      #endif
      #ifdef SNOW_LOFT
        vec3 compact=(instanceMatrix*vec4(compactP,1.)).xyz;
        float classSize=templateId<1.5?.641:templateId<3.5?.823:1.;
        float scale=clamp(.761+.239*length(instanceMatrix[0].xyz),.827,1.072);
        float morph=smoothstep(1.625,3.43,distance(cameraPosition,compact)*eyeScale/(classSize*scale));
        float closeDetail=1.-smoothstep(.241,.934,distance(cameraPosition,p)*eyeScale);
        p+=mat3(instanceMatrix)*normal*((tag.x-3.)*closeDetail);
        p=mix(p,compact,morph);
        localN=normalize(mix(normal,compactN,morph));
      #endif
      hero=1.-step(.01,length(instanceColor.xy));
      if(hero>.5&&tag.x==4.&&p.y>12.337)
        p.xz-=vec2(.0228,.0257)*smoothstep(12.337,12.588,p.y);
      restPhase=p;
      #ifdef NEEDLE
        float zone=clamp(2.1333*length(instanceMatrix[0].xyz)+1.32*length(instanceMatrix[2].xyz),.22,.709);
        float reach=distance(cameraPosition,p)*max(.657,eyeScale)/zone;
        if(tag.x<6.5){
          float nearEye=distance(cameraPosition,p);
          float open=.064+.021*tag.w+.013*sin(tag.x*143.71);
          float taper=1.-smoothstep(open,open+.042,nearEye);
          float drop=.904+(tag.x-6.);
          taper=max(taper,smoothstep(drop-.127,drop+.001,reach));
          p-=mat3(instanceMatrix)*normal*(uv.x*taper);
        }else if(tag.w>0.){
          // 梢尖和短木轴在图集里仍有对应的木纹，只逐渐把其厚度交给投影。
          float taper=smoothstep(.793,.983,reach);
          vec2 outward=normal.xy/max(.0001,length(normal.xy));
          p-=mat3(instanceMatrix)*vec3(outward,0.)*(tag.w*taper);
        }
      #endif
      P=tag.w< -40.?p:breeze(p);
      if(tag.w< -20.&&tag.w> -40.)P=mix(p,P,smoothstep(.0,.43,position.y));
      #ifdef NEEDLE
        mat3 branch=mat3(instanceMatrix);
        vec3 len2=max(vec3(.000001),vec3(dot(branch[0],branch[0]),dot(branch[1],branch[1]),dot(branch[2],branch[2])));
        N=normalize(branch*(localN/len2));
      #else
        N=normalize(mat3(instanceMatrix)*localN);
      #endif
      note=tag;st=uv;
      #ifdef MID_SPRUCE
        st=(vec2(mod(tag.w,16.),floor(tag.w/16.))+uv)/16.;
      #elif defined(ATLAS)
        if(tag.x>1.)note.z=clamp(tag.z*length(instanceMatrix[0].xyz),.22,.709);
        float page=tag.x<.5?2.*templateId+tag.w:12.+tag.w;
        st=.25*(vec2(mod(page,4.),floor(page/4.))+.008+.984*uv);
      #endif
      #if defined(ATLAS) && !defined(FAR_SPRUCE)
        float twigExtent=templateId<1.5?.5:templateId<3.5?1.31:2.62;
        note.w=clamp(.443+.241*twigExtent*length(instanceMatrix[0].xyz),.57,1.);
      #endif
      #ifdef NEEDLE
        if(tag.x<6.5)st.x=reach;
      #endif
      vec3 light=vec3(.0);
      #ifndef FAR_SPRUCE
        // 按完整的六盏灯的平滑权重累加，不能只取到第四盏。窗光由同一空间内
        // 预计算的辐照度给出，不跟随相机的朝向或橱窗选择次序。
        float incident=0.;
        for(int i=0;i<6;i++){
          vec3 l=lightsClose[i].xyz-p;
          float fall=1./(1.72+dot(l,l));
          float lambert=dot(N,l)*sqrt(fall);
          #if defined(ATLAS) || defined(NEEDLE)
            float side=.72+.39*abs(lambert);
          #else
            float side=.439+.857*max(.0,lambert);
          #endif
          incident+=side*fall*lightsClose[i].w;
        }
        #ifndef SNOW_BOUNCE
          for(int i=0;i<8;i++){
            vec3 w=glassClose[i].xyz-p;
            incident+=.31*glassClose[i].w/(.83+dot(w,w));
          }
        #endif
        light=vec3(.92,.42,.139)*incident*(1.-.69*hero);
      #endif
      illum=light;
      gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);
    }
  `;
  const FS=`
    uniform sampler2D glowField,coverage,barkD,barkN,iceD,iceN,barkRelief;
    uniform float heightLit,clock,templateId,eyeScale;
    varying vec4 note;
    varying vec3 P,N,illum;
    varying vec3 restPhase;
    varying vec2 st;
    varying float hero;
    vec4 bulbSlice(vec2 p,float k){
      vec2 uv=(p+.5+vec2(mod(k,6.),floor(k/6.))*vec2(48.,88.))/vec2(288.,704.);
      return texture2D(glowField,uv);
    }
    vec4 nearBulbs(vec3 p){
      vec3 a=clamp((p+vec3(4.,0.,4.))*vec3(5.875,6.2142857,5.875),vec3(0.),vec3(46.999,86.999,46.999));
      float k=floor(a.z);
      return mix(bulbSlice(a.xy,k),bulbSlice(a.xy,k+1.),fract(a.z));
    }
    vec3 pineTint(float pigment,float facing,float depth) {
      return mix(vec3(.003,.026,.018),vec3(.106,.233,.127),
           smoothstep(.43,1.86,pigment)*(.67+.21*facing))*(.91+.24*depth);
    }
    void main(){
      vec3 E=cameraPosition-P;
      float D=length(E)*eyeScale;
      vec4 stamp=vec4(0.);
      #ifdef ATLAS
        stamp=texture2D(coverage,st,-.28);
        #ifdef FAR_SPRUCE
          float show=smoothstep(9.11,13.18,D);
        #elif defined(MID_SPRUCE)
          float show=smoothstep(2.78,4.391,D/note.w)*(1.-smoothstep(10.115,13.937,D));
        #else
          float needleDistance=length(E)*max(.657,eyeScale);
          float show=(1.-smoothstep(3.73,4.994,D/note.w))*smoothstep(.434,.887,needleDistance/note.z);
        #endif
        if(stamp.a<.402+.61*(1.-show))discard;
      #endif
      #ifdef NEEDLE
        if(note.x<6.5&&st.x>.904+(note.x-6.))discard;
        // 每根针按自己的相位从尖端往根部依次退开，避免近裁面上的粗切面。
        float fade=note.x>6.5?.042:.064+.021*note.w+.013*sin(note.x*143.71);
        if(length(E)<fade)discard;
      #endif
      E=normalize(E);
      vec3 n=normalize(N);
      const vec3 L=vec3(-.429,.809,.401);
      float incidence=dot(n,L);
      vec3 tint=vec3(0.);
      float uplight=clamp(.5+.5*n.y,.0,1.);
      float scatter=.0;
      float glass=0.;
      float ao=note.y;
      float shelf=.0;
      vec4 shaft=vec4(0.,1.,1.,1.);
      float distanceKey=length(P.xz);
      if(hero>.5){
        float lit=smoothstep(P.y-.35,P.y+.61,heightLit);
        float rim=3.66-.283*P.y;
        shaft=nearBulbs(P);
        shelf=lit*(.024+.052*exp(-1.93*abs(rim-distanceKey))+shaft.r*2.56);
      }
      vec3 amber=illum+shelf*vec3(1.38,.56,.16);
      vec3 sky=vec3(.213,.35,.589)*(.47+.54*uplight+.53*max(.0,incidence));
      #ifdef ATLAS
        float frost=stamp.r;
        float reflectance=stamp.g*2.03;
        float thicket=.61+.39*abs(incidence);
        float edge=abs(dot(E,n));
        float wax=.54*pow(max(.0,dot(L,-E)),4.);
        vec3 pine=pineTint(reflectance,thicket,.62)*(.74+.39*reflectance);
        #if !defined(FAR_SPRUCE) && !defined(MID_SPRUCE)
          float front=.5+.5*dot(E,n);
          float height=clamp((stamp.b-.055)*2.056,.0,1.);
          float depth=mix(1.-height,height,front);
          float wood=smoothstep(.572,.813,stamp.b);
          float pore=smoothstep(.9,1.52,reflectance);
          pine*=.688+.372*depth+.198*pore;
          pine=mix(pine,vec3(.094,.057,.027),.826*wood);
          float ridge=pow(abs(dot(n,normalize(L+E))),13.);
          glass=.057*ridge*(.314+depth)*(.55+.45*pore)*(1.-wood);
          amber*=.61+.572*depth;
        #else
          pine=mix(pine,vec3(.097,.061,.032),stamp.b);
        #endif
        #ifdef FAR_SPRUCE
          float salt=smoothstep(6.,10.7,D);
          frost*=salt;
        #else
          frost*=.39;
        #endif
        tint=mix(pine,vec3(.71,.82,1.),frost);
        sky=vec3(.229,.364,.621)*(.5+.48*thicket+.172*edge+wax);
        ao*=.79+.19*thicket;
      #else
        #if !defined(NEEDLE) && !defined(SNOW_LOFT)
        if(note.x>1.29&&note.x<2.51){
          vec3 halfWay=normalize(E+L);
          vec2 relief=texture2D(iceN,st*vec2(2.4,1.475)).rg-.5;
          float stain=texture2D(iceD,st*vec2(1.4,.72)).r;
          float wear=clamp(.821+.233*stain+.122*relief.y,.78,1.174);
          float incidence=abs(dot(n,L));
          float rim=pow(max(.0,1.-abs(dot(E,n))),2.65);
          float flash=abs(dot(normalize(n+.098*vec3(relief,0.)),halfWay));
          float venation=0.;
          if(note.x>2.38){
            // 烧结陶土与青釉盆。台肩的积水形成断续高光，底足的潮色随风雪变深。
            vec2 grain=texture2D(iceN,st*vec2(6.71,3.8)).rg-.5;
            float circle=sin(st.y*577.+2.31*grain.x)*(1.-smoothstep(.001,.009,fwidth(st.y)));
            vec3 terracotta=note.x>2.45?vec3(.087,.194,.172):vec3(.412,.139,.068);
            vec2 lip=vec2(st.x*16.,st.y*10.);
            float fleck=texture2D(barkD,lip).r;
            vec2 press=texture2D(barkN,lip*.3125+vec2(.27,.53)).rg-.5;
            float kiln=smoothstep(.27,.79,.9*stain+.34*press.x);
            tint=terracotta*wear*(.813+.179*kiln+.076*circle+.289*fleck);
            tint.r+=.067*kiln*stain;
            tint*=1.-.193*smoothstep(.526,.818,fleck+grain.x);
            float lobe=abs(dot(normalize(n+.212*vec3(press,grain.x)),halfWay));
            float lower=smoothstep(.043,.186,st.y+grain.x*.131);
            float ring=1.-smoothstep(.005,.008+fwidth(st.y),abs(st.y-.268));
            tint=mix(tint,vec3(.5,.343,.168),ring*.804);
            tint*=.66+.421*lower;
            glass=(pow(lobe,21.)*.117+pow(flash,46.)*.198+rim*.088)*(note.x>2.45?1.217:.53);
            amber+=vec3(.068,.038,.016)*glass;
          }else if(note.x>2.24){
            tint=vec3(1.04,.694,.137)*wear;
            sky+=vec3(.48,.293,.126);
          }else if(note.x>1.63){
            vec2 q=vec2(2.*abs(st.x-.5),st.y);
            float dx=max(.003,fwidth(q.x));
            float edge=1.-smoothstep(.0,.013+dx,abs(q.x-.948));
            float centre=1.-smoothstep(.013,.031+dx,q.x);
            float field=q.y*5.84-q.x*(1.63-.47*q.y)+.38*q.x*q.x;
            float rib=1.-smoothstep(.003,.052+fwidth(field),abs(fract(field)-.5));
            venation=(.164*centre+.078*edge+.093*rib)*(1.-smoothstep(.051,.136,dx));
            tint=mix(vec3(.014,.079,.037),vec3(.077,.229,.079),note.z);
            if(note.x>2.01){
              float flush=smoothstep(.36,.97,st.y)*note.z;
              tint=mix(vec3(.774,.812,.623),vec3(1.,.943,.879),smoothstep(.0,.51,st.y));
              tint=mix(tint,vec3(.837,.381,.364),flush*.613);
              if(note.x>2.14)tint*=vec3(.781,.914,.744);
              float flute=sin(7.1*field+3.84*q.x)*(1.-smoothstep(.19,.49,fwidth(field)));
              tint*=.986+.057*flute;
              venation*=.41;
            }else if(note.x<1.796){
              tint=mix(tint,vec3(.207,.066,.041),smoothstep(.54,.824,note.z)*.711);
            }
            tint*=wear;
            tint+=vec3(.412,.481,.277)*venation;
            float through=pow(max(.0,-dot(E,L)),3.);
            sky+=vec3(.173,.276,.193)*(.234+.562*incidence+through*.491);
            glass=(.179*pow(flash,36.)+.064*rim)*(note.x>2.? .37:1.);
          }else{
            vec3 cane=mix(vec3(.091,.028,.019),vec3(.355,.038,.031),.17+.811*smoothstep(.042,.633,note.z));
            tint=note.x<1.42?cane:vec3(.134,.239,.057);
            vec2 mark=st*vec2(1.01,4.13);
            float scab=texture2D(barkD,mark).r;
            vec2 furrow=texture2D(barkN,mark).rg-.5;
            float node=1.-smoothstep(.028,.127+fwidth(note.z)*2.,abs(fract(note.z*8.+.05*furrow.x+.5)-.5));
            float lenticel=smoothstep(.527,.709,scab+.31*furrow.y)*(1.-smoothstep(.733,1.31,D));
            float light=max(.0,dot(n,vec3(-.776,.055,.627)));
            tint=mix(tint,vec3(.436,.247,.126),lenticel*.681);
            tint*=(.791+.634*scab+.233*relief.x)*(.916+.16*note.z-.31*node);
            sky*=.72+.385*light;
            amber*=.53+.587*light;
            glass=.093*pow(flash,14.)+.021*rim;
          }
          sky*=.791+.46*incidence;
        }else
        #endif
        if(note.x>5.5&&note.x<6.5){
          float shade=abs(incidence);
          float wax=pow(max(0.,dot(n,normalize(E+L))),12.);
          float frost=note.z*(.037+.312*note.w);
          tint=mix(pineTint(note.y,shade,note.w),vec3(.71,.78,.91),frost);
          scatter=(.29+.34*pow(max(0.,dot(-E,L)),3.))*(1.-shade);
          float stripes=1.-smoothstep(.038,.184,abs(abs(fract(st.y)-.5)-.27));
          float visibility=1.-smoothstep(.13,.51,fwidth(st.y));
          float pores=.37+.63*pow(max(.0,cos(note.w*174.)),2.);
          float colour=smoothstep(.023,.29,note.w);
          tint=mix(tint*vec3(1.84,.872,.514),tint,colour);
          tint+=vec3(.028,.041,.035)*stripes*visibility*pores*colour;
          glass=(.11*wax+.031*pow(max(.0,1.-abs(dot(E,n))),3.))*(.46+.54*note.w);
          sky+=vec3(.16,.31,.28)*scatter;
        }else if(note.x>4.5&&note.x<5.5){
          vec2 uv=vec2(P.x+.57*P.y,P.z-.83*P.y);
          vec3 surface=texture2D(barkD,uv*6.58).rgb;
          vec3 mineral=texture2D(iceD,uv*13.27).rgb;
          float dry=mix(.673,1.3,min(1.,P.y*4.));
          float under=smoothstep(.01,.193,P.y);
          n=normalize(n+(mineral-.33)*.113);
          float key=max(.0,dot(n,L));
          if(note.x>4.84){
            tint=mix(vec3(.411,.034,.016),vec3(.837,.094,.022),note.z)*(.714+mineral.r*.47);
            float pore=texture2D(iceN,st*2.).r;
            float skin=pow(max(.0,dot(n,normalize(E+L))),19.);
            float rim=pow(max(.0,1.-abs(dot(n,E))),2.9);
            glass=(.283+.118*pore)*skin+.097*rim;
            tint*=.31+.591*smoothstep(.01,.476,st.y);
            tint*=.631+.487*key;
            sky+=vec3(.341,.153,.074)*(.51+.514*key);
            amber*=.49+.282*key;
          }else if(note.x>4.746){
            tint=vec3(.314,.144,.057)*(.623+.596*surface.g+.71*note.z)*dry;
            sky+=vec3(.143,.132,.092)*(.41+key);
          }else{
            // 含云母的层理沿沉积方向起伏，断面越低越潮湿。
            vec2 orient=vec2(.61*P.x-.74*P.z+.11*P.y,.132*P.z+.053*P.x+P.y);
            vec2 split=texture2D(barkN,orient*vec2(5.83,14.2)).rg-.5;
            float slate=texture2D(barkD,orient*vec2(4.1,17.)+.13*split).g;
            float vein=sin(orient.y*619.+split.x*4.4+slate*7.41+note.z);
            float nearFace=1.-smoothstep(.001,.015,fwidth(orient.y));
            float quartz=nearFace*smoothstep(.16,.78,vein)*smoothstep(.153,.436,slate);
            tint=mix(vec3(.225,.203,.172),vec3(.518,.454,.396),smoothstep(.124,.391,slate));
            tint*=dry*(.413+.682*surface+.414*mineral.r+.843*slate+.061*vein*nearFace);
            tint+=.219*quartz;
            n=normalize(n+vec3(split.x,.612*split.y,split.y)*1.16);
            sky*=.842+.588*max(.0,dot(n,L));
            glass=(.061+.308*(1.-under))*pow(max(.0,dot(n,normalize(E+L))),19.);
          }
          ao*=.748+.252*under;
        }else if(note.x>2.5&&note.x<3.5){
          // 远距交给同一枝的雪色投影。先松开薄缘，再退到正面和沟槽，
          // 防止越过固定半径时整条雪脊一起消失。树根、石面和盆内的雪跟随各自实体。
          float retreat=0.;
          if(note.x<3.041){
            retreat=smoothstep(8.84,10.796,D);
            float support=.249+.074*note.z+.077*note.y+.429*abs(dot(n,E));
            support+=.077*sin(st.x*13.836+note.w*11.17);
            if(retreat>support)discard;
          }
          // 纹理随受风前的枝梢坐标移动。按法线在水平面和两侧的投影之间连续插值，
          // 从雪脊底面看不会把雪粒拉成长条。
          vec3 weight=abs(n);
          weight*=weight;
          weight*=weight;
          weight/=max(.001,weight.x+weight.y+weight.z);
          vec3 q=restPhase*5.214;
          vec2 snowST=vec2(restPhase.x+.68*restPhase.y,restPhase.z-.51*restPhase.y);
          vec3 grit=texture2D(iceD,q.xz).rgb*weight.y
            +texture2D(iceD,q.yz+vec2(.29,.818)).rgb*weight.x
            +texture2D(iceD,q.xy+vec2(.663,.122)).rgb*weight.z;
          vec2 ice=texture2D(iceN,q.xz*.714).rg*weight.y
            +texture2D(iceN,q.yz*.714+vec2(.29,.818)).rg*weight.x
            +texture2D(iceN,q.xy*.714+vec2(.663,.122)).rg*weight.z-.5;
          vec2 m=texture2D(iceN,snowST*17.).rg-.5;
          vec3 frostField=vec3(ice.x+.23*m.x,ice.y*(1.-.597*weight.y),ice.y+.274*m.y);
          n=normalize(n+frostField*1.122);
          float key=max(.0,dot(n,L));
          float sparkle=pow(max(.0,dot(n,normalize(E+L))),72.);
          float edge=pow(max(.0,1.-abs(dot(n,E))),3.);
          float grain=texture2D(iceD,snowST*vec2(8.2,4.3)+vec2(.17,.46)).r;
          tint=vec3(.753,.84,.96)*(.264+.77*grit.g+.27*grain+.43*ice.x+.26*m.y);
          glass=sparkle*.137+.077*edge;
          sky=vec3(.216,.351,.67)*(.335+.461*uplight+.49*key);
          float veins=texture2D(iceD,snowST*vec2(23.7,27.3)+.29).g;
          float crust=smoothstep(.574,.803,veins+.23*grain)*smoothstep(.286,.823,uplight);
          float glimmer=pow(max(.0,dot(normalize(n+vec3(m.x,m.y,-m.y)*.477),normalize(E+L))),104.);
          float gate=1.-smoothstep(.66,2.418,D);
          tint*=(.928+.141*veins+.043*crust)*(1.-.17*retreat);
          glass+=gate*(.264*crust*glimmer+.064*edge*grain);
          float bleach=smoothstep(.536,.821,grit.r*.677+grain*.513+ice.x*.462);
          tint*=.882+.279*bleach+.098*m.y;
          tint=mix(tint,vec3(.542,.674,.874),edge*.165);
          sky+=vec3(.046,.084,.143)*(.14+.743*edge);
          ao*=.814+.206*uplight;
          amber*=.391+.216*uplight;
        }else{
          vec3 fib=texture2D(barkD,st).rgb;
          vec2 rough=texture2D(barkN,st).rg-.5;
          vec2 detail=st*vec2(4.18,3.75)+vec2(.14,.89);
          float grit=texture2D(barkD,detail).r;
          float reach=1.-smoothstep(.69,2.63,D);
          vec2 grain=texture2D(barkN,detail).rg-.5;
          rough+=grain*.477*reach;
          fib*=1.+(grit-.371)*.623*reach;
          // 由几何和圆柱展开 UV 的两个导数恢复木纹方向，枝条转弯时法线不会跳边。
          vec3 tx=cross(dFdy(P),n),ty=cross(n,dFdx(P));
          vec2 uvx=dFdx(st),uvy=dFdy(st);
          vec3 du=tx*uvx.x+ty*uvy.x,dv=tx*uvx.y+ty*uvy.y;
          float inv=inversesqrt(max(1.e-24,max(dot(du,du),dot(dv,dv))));
          float wet=0.;
          vec4 mask=vec4(0.);
          vec4 skin=vec4(0.);
          if(note.x>3.5&&note.x<4.5){
            vec2 plateST=st*vec2(1.0,1.33)+vec2(.015,-.023)+rough*.029+grain*.014;
            mask=texture2D(barkRelief,plateST,-.15);
            vec2 view=vec2(dot(E,du),dot(E,dv))*inv;
            vec2 shift=vec2(.011,.0061)*view*(1.-mask.b)*reach;
            mask=texture2D(barkRelief,plateST-shift,-.19);
            skin=texture2D(barkRelief,plateST*vec2(2.,2.51)+vec2(.216,.391)-shift);
            vec2 ridge=(mask.rg-.5)*1.96+(skin.rg-.5)*reach*.76;
            float split=.62+smoothstep(.096,.542,mask.b)*.433;
            float leaf=.829+.265*mask.a+.173*(skin.b-.311);
            fib*=split*leaf*(.79+.322*smoothstep(.122,.626,mask.b));
            vec2 wrinkle=rough*.413+ridge;
            rough+=wrinkle;
            // 融雪沿下端裂纹渗入，先暗化木质，再加强近地表受光方向的反光。
            float strip=.112*mask.b+.121*mask.a+.066*grit-.017;
            wet=1.-smoothstep(.029,.229,P.y-strip);
            fib*=mix(vec3(1.),vec3(.749,.773,.721),wet);
            float moss=1.-smoothstep(.0,1.94,P.y);
            float bloom=smoothstep(.693,.927,grit+.78*skin.a-.22*mask.a)*moss;
            fib=mix(fib,vec3(.334,.348,.252),bloom*.229);
          }
          n=normalize(n+(du*rough.x+dv*rough.y)*inv*1.813);
          float key=max(.0,dot(n,L));
          tint=pow(fib,vec3(2.06))*vec3(1.92,1.62,1.39);
          tint*=.93+.28*rough.y;
          if(note.x>3.5&&note.x<4.5){
            vec3 algae=texture2D(barkD,st*vec2(2.,.71)).rgb;
            float clumps=smoothstep(.38,.67,algae.g+.13*n.x)*exp(-.76*max(.0,P.y));
            tint=mix(tint,vec3(.074,.095,.036),clumps*.76);
          }
          tint*=note.x>3.5&&note.x<4.5?1.251:note.x>6.5?.864:1.036;
          if(note.x>.976&&note.x<1.05){
            float collar=1.-smoothstep(.11,.29,note.z);
            tint=mix(tint,vec3(.161,.082,.039)*(.487+1.29*grit),.136+.28*note.z);
            tint*=1.-.319*collar;
          }
          if(note.x>.976&&note.x<1.292||note.x>6.5){
            // 冬季的幼枝仍有细小的横向木栓斑，较粗的旧枝偏灰。暗面吸收更多串灯的橙光。
            vec2 scaleST=st*vec2(.984,.633);
            vec2 furrow=texture2D(barkN,scaleST).rg-.5;
            float pore=texture2D(barkD,scaleST+vec2(.225,.457)).g;
            float ring=sin(12.56*st.y+3.*furrow.x);
            float knot=smoothstep(.552,.718,pore+.29*furrow.y);
            float soft=.851+.271*grit+.262*furrow.x;
            float direct=max(.0,dot(n,normalize(vec3(-.763,.442,.69))));
            tint*=soft*(.923+.133*ring*reach);
            tint=mix(tint,vec3(.388,.267,.166),knot*.516*reach);
            float age=smoothstep(.21,.678,pore*.694+grit*.69+.12*furrow.x);
            tint*=.761+.466*age;
            amber*=.434+.454*direct+.23*uplight;
          }
          if(note.x>7.3)tint*=vec3(1.49,1.146,.852);
          sky=vec3(.277,.361,.542)*(.46+.29*uplight+.83*key);
          glass=.038*pow(max(.0,dot(n,normalize(E+L))),21.);
          if(note.x>3.5&&note.x<4.5){
            float shine=pow(max(.0,dot(n,normalize(E+L))),31.);
            float glaze=pow(1.-abs(dot(n,E)),3.);
            glass+=mask.b*(.008+.171*wet)*(.827*shine+.51*glaze);
            float ice=smoothstep(.511,.721,skin.a)*wet*smoothstep(.21,.86,n.y);
            tint=mix(tint,vec3(.43,.49,.621),ice*.74);
          }
        }
      #endif
      if(hero>.5){
        ao*=.52+.507*smoothstep(.15,2.24-.125*P.y,distanceKey);
        if(note.x>3.5&&note.x<4.5)amber+=vec3(.241,.196,.142)*(.43+.62*smoothstep(1.,3.,heightLit));
      }
      #if defined(SNOW_BOUNCE) && !defined(FAR_SPRUCE)
        if(hero<.5){
          vec3 street=streetIrradiance(P+n*.061);
          sky*=.31+.79*street.x;
          float cover=.57+.33*min(1.,street.y);
          float warm=.761+.261*uplight;
          if(note.x>1.29&&note.x<1.455)warm*=.44+.57*max(.0,dot(n,vec3(-.776,.055,.627)));
          if(note.x>4.84&&note.x<5.32)warm*=.37+.416*max(.0,dot(n,L));
          amber=amber*cover+vec3(1.,.434,.17)*street.g*.693*warm;
        }
      #endif
      if(hero>.5&&note.x>3.09&&note.x<3.27){
        sky+=vec3(.137,.198,.281);
        amber+=vec3(.268,.136,.041)*smoothstep(.26,1.86,heightLit);
      }
      float air=.164+.412*shaft.g+.51*shaft.b;
      vec3 col=ao*(.664+.34*shaft.a)*(tint*(sky*air+amber)+glass*vec3(.26,.49,.72));
      if(hero>.5)col+=shaft.b*tint*vec3(.115,.126,.145)*max(.0,incidence);
      gl_FragColor=vec4(col,1.);
    }
  `;
  const mScale={value:1};
  function streetLight(shader){
    if(typeof prepareBounce==="function"){
      prepareBounce(shader);
      shader.vertexShader="#define SNOW_BOUNCE"+String.fromCharCode(10)+shader.vertexShader;
      shader.fragmentShader="#define SNOW_BOUNCE"+String.fromCharCode(10)+shader.fragmentShader;
    }
  }
  function material(modelNo,kind){
    const flags={};
    if(kind===0||kind===3||kind===6)flags.ATLAS=1;
    if(kind===6)flags.MID_SPRUCE=1;
    if(kind===0)flags.FAR_SPRUCE=1;
    if(kind===4)flags.SNOW_LOFT=1;
    if(kind===10)flags.NEEDLE=1;
    return new T.ShaderMaterial({
      defines:flags,uniforms:{...U,coverage:kind===6?shoulderTexture:U.coverage,templateId:{value:modelNo},eyeScale:mScale},
      vertexShader:VS,fragmentShader:FS,side:T.DoubleSide,onBeforeCompile:streetLight
    });
  }

  /*roots*/
  // 根颈外张、树皮纵向比例和短根。树干截面按层扭转，靠外层长出树疤。
  function bole(fine) {
    const middle=fine===2;
    const buf=newBuffer(),chain=[];
    const n=middle?14:fine?38:5;
    for(let i=0;i<=n;i++){
      const u=pow(i/n,1.7);
      chain.push(V(.002*S(14*u),u-.019,.002*S(8*u)));
    }
    wood(buf,chain,(t,i)=>.0018+.0183*(1-pow(i/n,1.7)),middle?14:fine?43:6,.83,4);
    if(fine){
      // 老枝脱落的节疤。最外圈有不连续的树皮愈合边，中间露出一层略暗的截面。
      const rng=dice(3793);
      for(let j=0;j<(middle?0:14);j++){
        const h=.041+rng()*.55,a=j*2.39996+rng();
        const out=V(S(a),0,C(a)),side=V(C(a),0,-S(a));
        const base=V(.002*S(14*h),h-.019,.002*S(8*h));
        const height=.0018+.0183*(1.-h),radius=.0011+rng()*.00287;
        for(let i=0;i<5;i++){
          const rise=[-.81,.25,.71,.73,.65][i],ring=[1.77,1.52,1.04,.74,.001][i];
          for(let k=0;k<=11;k++){
            let ang=k*tau/11, r=radius*ring*(1.+.14*S(ang*3+a));
            const p=base.clone().addScaledVector(out,height+rise*radius)
              .addScaledVector(side,r*C(ang)).addScaledVector(up,r*S(ang)*1.24+rise*radius*.33);
            const normal=out.clone().addScaledVector(side,C(ang)*ring).addScaledVector(up,S(ang)*ring).normalize();
            let m=buf.vert(p,normal,a+.15*C(ang)*ring,h+.15*S(ang)*ring,4,i>2?.46:.81);
            if(k&&i)buf.quad(m-13,m-12,m-1,m);
          }
        }
      }
      buttresses(buf,middle);
    }
    return buf.geo();
  }
  const highStem=bole(true),midStem=bole(2),lowStem=bole(false);
  const plan=gardenPlan();
  const boundsAt=(p,r)=>new T.Sphere(p,r);
  function plant(x,y,z,h,hero=false){
    const rng=dice((413579+Math.round(3331*x+12229*h+912997*z))>>>0);
    const ground=hero?0:y,axis=V(x,ground,z),radius=Math.hypot(x,z);
    const isolated=radius<26;
    const barriers=plan.constraints(x,z,h,ground);
    const canopyCode=2*Math.round(100*h);
    const tr={
      x,y,z,h,hero,branches:[],stem:new T.Matrix4().compose(axis,identQ,V(h,h+.1,h)),
      sphere:boundsAt(V(x,ground+.51*h,z),h*.645+.18),
      color:new T.Color(x,z,canopyCode)
    };
    closeForest.push(tr);
    const flocked=new T.Color(x,z,canopyCode+1);
    const start=rng()*tau;
    const rings=hero?22:h<2?15:isolated?18:13+Math.floor(rng()*6);
    let growth=0;
    const gap=[0];
    for(let j=1;j<rings;j++){
      growth+=.73+.665*rng()-.27*j/rings;
      gap.push(growth);
    }
    const age=rng(),flank=rng()*tau;
    const girth=hero?.237:h<2?.261:isolated?.261:.216+.068*rng();
    const first=hero?.141:h<2?.154:isolated?.103:.115+.173*age;
    for(let j=0;j<rings;j++){
      const layer=gap[j]/growth;
      const step=first+layer*((hero?.944:.967)-first);
      const high=ground+h*step;
      const count=hero?j<17?9+Math.floor(rng()*4):6+Math.floor(rng()*3):
        h<2?9+Math.floor(rng()*3):isolated?7+Math.floor(rng()*3):4+Math.floor(rng()*3);
      let base=start+2.36*j+.38*rng();
      for(let k=0;k<count;k++){
        const angle=base+tau*(k+.388*rng())/count;
        let rel=hero?(.839+.223*rng())*(1.+.036*C(2*angle+j*.4)+.051*S(3*angle+.65*k)):
          (.724+.331*rng())*(1-.144*C(flank-angle)+.072*S(j*1.81+k));
        if(hero&&j%2===1&&rng()<.116)rel*=.521+.163*rng();
        let span=(.95-.85*layer+.312*layer*(1-layer))*h*girth*rel+.107;
        if(hero)span=min(3.102,span);
        if(!hero&&j===0)span*=.83;
        if(h<2&&abs(x)>3.41&&abs(x)<4.68){
          const inward=Math.sign(x)*S(angle);
          const free=max(.115,4.73-abs(x));
          span=min(span,max(.063,(free*.74)/max(.025,inward+.095)));
        }
        if(!hero&&j>0&&rng()<.049)span*=.47;
        const top=j===rings-1;
        const inc=(hero?.057:.032)+(.097+.358*layer)*layer+(.181+.054*layer)*(rng()-.49)
          +(top?(hero?-.235:.589):0);
        const roll=(rng()-.5)*.69;
        const euler=new T.Euler(-inc,angle,roll,"YXZ"),q=new T.Quaternion().setFromEuler(euler);
        const cap=hero?.238:h<2?.399:.51+.14*age;
        const icy=+(rng()<cap+.149*S(angle-1.231)+.191*layer);
        if(radius>25&&radius<46){
          // 确保向轨道探出的侧梢连同雪缘、风摆都在车身包络外。
          const available=abs(radius-33)-1.643;
          span=min(span,max(.086,available*.717));
          // 门廊与背后的石拱比车厢宽。扣除可变坡度、横枝与风摆后，只收短朝墙低枝。
          const heading=Math.atan2(x,z);
          if(heading> -1.51&&heading<-.851&&high-.595*span<6.76){
            const facing=Math.sign(33-radius)*C(heading-angle);
            const side=Math.sqrt(max(.0,1.-facing*facing));
            const ray=max(.604,facing*1.282+.69*side+.062);
            span=min(span,max(.086,(abs(radius-33)-3.786)/ray));
          }
        }
        const startP=V(x+.002*h*(S(14*step)+(1-step)*S(angle)),high+h*(rng()-.5)*.024,
          z+.002*h*(S(8*step)+(1-step)*C(angle)));
        const prototype=models[(span<.79?0:span<1.78?2:4)+icy];
        span=plan.prune(barriers,q,high,span,prototype,startP,x,z);
        const scale=span/prototype.L;
        const matrix=new T.Matrix4().compose(startP,q,V(scale,scale,scale));
        let mid=prototype.spine[Math.floor(prototype.spine.length*.5)].clone().applyMatrix4(matrix);
        const bound=boundsAt(mid,span*.817+.101);
        tr.branches.push({mid,prototype,bound,matrix,scale,angle,tint:icy?flocked:tr.color,span,j});
      }
    }
    return tr;
  }

  // 多视图共用预先分配的实例缓冲。按根、枝和梢三级球裁剪，不靠离镜头最近的个数做预算。
  const streams=[];
  function batch(geometry,number,kind,label,capacity) {
    const mat=material(number,kind);
    const m=new T.InstancedMesh(geometry,mat,capacity);
    m.instanceColor=new T.InstancedBufferAttribute(new Float32Array(capacity*3),3);
    m.instanceMatrix.setUsage(T.DynamicDrawUsage);m.instanceColor.setUsage(T.DynamicDrawUsage);
    m.frustumCulled=false;m.count=0;
    m.userData.foliage=label;
    m.visible=false;
    m.renderOrder=(kind===0||kind===3||kind===6)?1:0;
    m.castShadow=kind===0||kind===8||kind===9;
    if(kind===0){
      // 只在初次烘焙时投影远距枝梢，纹理裁掉针叶之间的空隙。
      const shadow=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side:T.DoubleSide});
      shadow.onBeforeCompile=sh=>{
        sh.uniforms.coverage=U.coverage;
        sh.vertexShader="attribute vec4 tag;varying vec2 shadowAtlas;\n"+sh.vertexShader.replace("#include <uv_vertex>",`
          #include <uv_vertex>
          float page=`+(2*number).toFixed(1)+`+tag.w;
          shadowAtlas=.25*(vec2(mod(page,4.),floor(page/4.))+.008+.984*uv);
        `);
        sh.fragmentShader="uniform sampler2D coverage;varying vec2 shadowAtlas;\n"+sh.fragmentShader
          .replace("#include <alphatest_fragment>","if(texture2D(coverage,shadowAtlas).a<.411)discard;");
      };
      shadow.customProgramCacheKey=()=>"pineDepth"+number;m.customDepthMaterial=shadow;
    }
    world.add(m);
    streams.push(m);
    return m;
  }
  // 包围体之外的树与梢可能被视锥裁掉。比较已提交的矩阵对象及先后次序，
  // 只有首个新增或换位的实例之后才重写缓冲。风吹动的是着色器内的顶点。
  // 贴脸的真针有临时复合矩阵，必须跟随本帧重新上传。主视图和镜中的缓存共用同一条提交序列。
  function restart(m){
    m.count=0;
    m.cursor=0;
    m.dirty=Infinity;
    if(!m.sequence)m.sequence=[];
  }
  function changed(m,key){
    const i=m.cursor++;
    if(m.dirty===Infinity){
      if(key===m.sequence[i])return false;
      m.dirty=m.count;
    }
    m.sequence[i]=key;
    return true;
  }
  function add(m,tr,col) {
    if(!m)return;
    if(m.count===m.instanceMatrix.count){
      const a=m.instanceMatrix.array,b=m.instanceColor.array;
      m.instanceMatrix=new T.InstancedBufferAttribute(new Float32Array(a.length*2),16).setUsage(T.DynamicDrawUsage);
      m.instanceColor=new T.InstancedBufferAttribute(new Float32Array(b.length*2),3).setUsage(T.DynamicDrawUsage);
      m.instanceMatrix.array.set(a);m.instanceColor.array.set(b);m.dirty=0;
    }
    if(changed(m,tr)){
      tr.toArray(m.instanceMatrix.array,m.count*16);
      col.toArray(m.instanceColor.array,m.count*3);
    }
    m.count++;
  }
  function commit(m){
    m.visible=m.count>0;
    if(!m.visible)return;
    m.sequence.length=m.cursor;
    if(m.dirty===Infinity)return;
    for(const attr of [m.instanceMatrix,m.instanceColor]){
      if(attr.clearUpdateRanges){
        let start=m.dirty*attr.itemSize,end=m.count*attr.itemSize;
        for(const a of attr.updateRanges){
          start=min(start,a.start);
          end=max(end,a.start+a.count);
        }
        attr.clearUpdateRanges();attr.addUpdateRange(start,end-start);
      }
      attr.needsUpdate=true;
    }
  }
  const submitter={restart,add,commit};
  /*powder*/
  /*clearance*/
  /*floor*/
  /*garden*/
  let garden;
  let simple,mediumStem,detailed,real,reduced,macro,powder,underwood,clearance;
  // 看得出雪缘的细小褶皱时再细分一层。端点切平面约束中点高度，
  // 每条边仅判定一次。附加的起伏不覆盖几何的原始坐标，退开后先还原粗网格再换批次。
  function softSnow(g){
    const pos=g.attributes.position,count=pos.count;
    const read=name=>{
      const a=g.attributes[name];
      return Array.from({length:count},(_,i)=>V().fromBufferAttribute(a,i));
    };
    const p=read("position"),n=read("normal"),coarseP=read("compactP"),coarseN=read("compactN");
    const tag=g.attributes.tag,st=g.attributes.uv;
    const data=newBuffer(),locations=[],directions=[];
    for(let i=0;i<count;i++){
      data.vert(p[i],n[i],st.getX(i),st.getY(i),3,tag.getY(i),tag.getZ(i),tag.getW(i));
      coarseP[i].toArray(locations,3*i);coarseN[i].toArray(directions,3*i);
    }
    const edges=new Map();
    function midpoint(i,j){
      const id=min(i,j)*count+max(i,j);
      if(edges.has(id))return edges.get(id);
      const delta=p[j].clone().sub(p[i]),length=delta.length();
      const arc=n[j].clone().sub(n[i]).dot(delta);
      if(length<.016||length<.043&&abs(arc)<.009){
        edges.set(id,-1);return -1;
      }
      const at=point(p[i],p[j],.5),normal=point(n[i],n[j],.5).normalize();
      const limit=min(.012,length*.176);
      const salt=S(92.73*at.x+31.1*at.y-81.73*at.z)*C(28.4*at.z+118.67*at.x);
      const variation=clamp(.132*arc+min(.004,.075*length)*salt,-limit,limit);
      const weight=(tag.getY(i)+tag.getY(j))*.5;
      const h=data.vert(at,normal,.5*(st.getX(i)+st.getX(j)),0,
        3+variation,weight,tag.getZ(i),.5*(tag.getW(i)+tag.getW(j)));
      point(coarseP[i],coarseP[j],.5).toArray(locations,3*h);
      point(coarseN[i],coarseN[j],.5).normalize().toArray(directions,3*h);
      edges.set(id,h);return h;
    }
    const index=g.index.array;
    for(let i=0;i<index.length;i+=3){
      const a=index[i],b=index[i+1],c=index[i+2];
      refinedFace(data.tri,a,b,c,midpoint(a,b),midpoint(b,c),midpoint(c,a));
    }
    const geom=data.geo();
    geom.setAttribute("compactP",new T.Float32BufferAttribute(locations,3));
    geom.setAttribute("compactN",new T.Float32BufferAttribute(directions,3));
    return geom;
  }
  function bake(){
    garden=winterPots();
    underwood=edgeGrowth();
    clearance=underBranch();
    for(let model of models){
      const count=closeForest.reduce((s,tr)=>s+tr.branches.filter(b=>b.prototype===model).length,0);
      model.bounds=model.forms.map(g=>{g.computeBoundingBox();return g.boundingBox;});
      if(model.forms[4].index.count)model.soft=batch(softSnow(model.forms[4]),model.number,4,"ripple",32);
      model.batches=model.forms.map((g,kind)=>g.index.count===0?null:
        batch(g,model.number,kind,["crown","limb","fork","tips","load","mantle","fronds"][kind],kind?320:count));
    }
    // 远处整棵树只提交枝组轮廓。按模板预打包，无需每帧逐根变换或重建矩阵。
    for(let tr of closeForest){
      const packs=tr.crowns=[];
      const {x,y,z,h}=tr;
      const r=.099*h+.073;
      tr.stemBox=new T.Box3(V(x-r,y-.1*h,z-r),V(x+r,y+h+.112,z+r));
      tr.ankleBox=new T.Box3(tr.stemBox.min,V(x+r,y+.07*h+.092,z+r));
      for(let m of models){
        const groups=tr.branches.filter(b=>b.prototype===m);
        if(!groups.length)continue;
        const matrices=new Float32Array(groups.length*16),colors=new Float32Array(groups.length*3);
        for(let i=0;i<groups.length;i++){
          groups[i].matrix.toArray(matrices,16*i);
          groups[i].tint.toArray(colors,3*i);
        }
        packs.push({obj:m.batches[0],n:groups.length,matrices,colors});
      }
    }
    treeJewels.prepareGlaze();
    // 让整镇的预热器在第一帧之前上传树皮、透明叶片和反射。相机首次凑近不会补贴图。
    Object.assign(texset,{barkD,barkN,spruceScale:U.barkRelief,branchAlpha:U.coverage,frondAlpha:shoulderTexture,
      pineLight:U.glowField,pineReflection:U.jewelSky,glassWicks:U.jewelWicks,postalTag:U.tagMap});
    powder=preparePowder();
    simple=batch(lowStem,0,8,"bole",closeForest.length);
    mediumStem=batch(midStem,0,9,"stem",closeForest.length);
    detailed=batch(highStem,0,9,"root",closeForest.length);
    real=batch(needles3D.mesh,0,10,"needle",384);
    reduced=batch(needles3D.reduced,0,10,"taper",1152);
    macro=batch(needles3D.near,0,10,"micro",64);
  }
  const probe=new T.Sphere(),placement=new T.Matrix4(),localEye=V(),residual=V();
  function boxDistance(box,p){
    if(!box||box.isEmpty())return 1e6;
    const a=box.min,b=box.max;
    const x=max(0,a.x-p.x,p.x-b.x),y=max(0,a.y-p.y,p.y-b.y),z=max(0,a.z-p.z,p.z-b.z);
    return Math.sqrt(x*x+y*y+z*z);
  }
  // 高倍率下，矩阵化的梢和枝雪会远大于取景框。以主枝自己的坐标架
  // 检查六个裁剪面，另给风摆留出余量。不把宽视野里本来就可见的簇裁掉。
  function facesLens(box,m){
    const a=box.min,b=box.max,o=m.elements;
    for(let j=0;j<6;j++){
      const pl=viewCull.planes[j],v=pl.normal;
      const d=v.x*o[12]+v.y*o[13]+v.z*o[14]+pl.constant;
      const u=v.x*o[0]+v.y*o[1]+v.z*o[2];
      const w=v.x*o[4]+v.y*o[5]+v.z*o[6];
      const t=v.x*o[8]+v.y*o[9]+v.z*o[10];
      if(d+u*(u>0?b.x:a.x)+w*(w>0?b.y:a.y)+t*(t>0?b.z:a.z)<-.087)return false;
    }
    return true;
  }
  function tipFacesLens(matrix,r){
    const a=matrix.elements;
    for(let j=0;j<6;j++){
      const p=viewCull.planes[j],v=p.normal;
      const d=a[12]*v.x+a[13]*v.y+a[14]*v.z+p.constant;
      const k=a[8]*v.x+a[9]*v.y+a[10]*v.z;
      if(d+(k>0?k*1.121:-k*.024)<-r)return false;
    }
    return true;
  }
  function submit(eye,mirror,all){
    U.heightLit.value=rise.value;
    const pos=eye.position;
    const zoom=Math.abs(eye.projectionMatrix.elements[5]);
    const scale=mirror?clamp(372/(eye.userData.focal||222),1.06,2.42):clamp(1.78/zoom,.37,1.56);
    powder.visible=!mirror&&!lowMotion&&Math.hypot(pos.x,pos.z)<43;
    powder.material.uniforms.pointScale.value=zoom*innerHeight*.48*ratio;
    mScale.value=scale;
    for(const stream of streams)restart(stream);
    real.dirty=reduced.dirty=macro.dirty=0;
    const scaleTip=max(.657,scale),invTip=1./scaleTip;
    for(const tr of closeForest){
      if(tr.crop)continue;
      if(!all&&(!viewCull.intersectsSphere(tr.sphere)||typeof behindMasonry==="function"&&behindMasonry(tr.sphere)))continue;
      const treeD=Math.hypot(tr.x-pos.x,tr.z-pos.z)*scale;
      const above=max(0,pos.y-tr.y-tr.h),stemD=Math.sqrt(treeD*treeD+above*above*scale*scale);
      if(all||viewCull.intersectsBox(tr.stemBox)){
        const knee=stemD<(tr.h>2?2.829:1.236)&&viewCull.intersectsBox(tr.ankleBox);
        const shaft=stemD<min(1.457,.487*tr.h);
        add(knee||shaft?detailed:stemD<min(10.52,4.874*tr.h)?mediumStem:simple,tr.stem,tr.color);
      }
      const distant=treeD>tr.h*.52*scale+15.;
      if(distant){
        for(let pack of tr.crowns){
          const m=pack.obj;
          if(changed(m,pack)){
            m.instanceMatrix.array.set(pack.matrices,m.count*16);
            m.instanceColor.array.set(pack.colors,m.count*3);
          }
          m.count+=pack.n;
        }
        continue;
      }
      for(const br of tr.branches){
        if(!all&&!viewCull.intersectsSphere(br.bound))continue;
        const [coarse,core,fine,atlas,load,mantle,fronds]=br.prototype.batches;
        const q=br.matrix,tint=br.tint;
        const r=br.bound.radius;
        const d=pos.distanceTo(br.mid);
        const near=(d-r)*scale;
        if((d+r)*scale>9.07||all)add(coarse,q,tint);
        if(near>14.02)continue;
        if(!all&&typeof behindMasonry==="function"&&behindMasonry(br.bound))continue;
        const bounds=br.prototype.bounds;
        // 梢簇投影的筛选距离取决于整根主枝的长度。幼梢先交给针簇图集，大枝保持独立小梢。
        const degree=clamp(.443+.241*br.span,.57,1.);
        if((d+r)*scale>2.71*degree&&(all||facesLens(bounds[6],q)))add(fronds,q,tint);
        if(near>10.85)continue;
        const el=q.elements,k=1/(br.scale*br.scale);
        const x=pos.x-el[12],y=pos.y-el[13],z=pos.z-el[14];
        localEye.set(k*(x*el[0]+y*el[1]+z*el[2]),
          k*(x*el[4]+y*el[5]+z*el[6]),k*(x*el[8]+y*el[9]+z*el[10]));
        const ext=br.scale*scale;
        if(load){
          const loadDist=boxDistance(bounds[4],localEye)*ext;
          const size=br.prototype.number;
          const grade=size<2?.641:size<4?.823:1.;
          const change=3.46*grade*clamp(.761+.239*br.scale,.827,1.072);
          if(loadDist<10.85&&(all||facesLens(bounds[4],q))){
            let high=false;
            if(loadDist<.958)for(const box of br.prototype.softBounds){
              if(boxDistance(box,localEye)*ext<.958&&(all||facesLens(box,q))){high=true;break;}
            }
            add(high?br.prototype.soft:loadDist<change?load:mantle,q,tint);
          }
        }
        if(near>5.21*degree)continue;
        const sprayDist=boxDistance(bounds[3],localEye)*ext;
        if(sprayDist<5.086*degree&&(all||facesLens(bounds[3],q)))add(atlas,q,tint);
        if(boxDistance(bounds[1],localEye)*ext<4.97*degree&&(all||facesLens(bounds[1],q)))add(core,q,tint);
        if(boxDistance(bounds[2],localEye)*ext<3.94*degree&&(all||facesLens(bounds[2],q)))add(fine,q,tint);
        if(sprayDist>.82)continue;
        for(const twig of br.prototype.twigs){
          probe.center.copy(twig.a).lerp(twig.b,.5).applyMatrix4(q);
          probe.radius=br.scale*(twig.d*.628+twig.width)+.029;
          if(probe.center.distanceToSquared(pos)>(clamp(twig.factor*br.scale,.22,.709)*invTip+probe.radius)**2)continue;
          if(!viewCull.intersectsSphere(probe))continue;
          residual.copy(twig.b).sub(twig.a);
          const k=clamp((localEye.dot(residual)-twig.a.dot(residual))/(twig.d*twig.d));
          const axis=residual.multiplyScalar(k).add(twig.a);
          const span=clamp(twig.factor*br.scale,.22,.709)*invTip;
          const dsq=axis.distanceToSquared(localEye)*br.scale*br.scale;
          const unit=twig.width*br.scale;
          if(dsq>(span+1.22*unit+twig.d*.105*br.scale+.001)**2)continue;
          placement.multiplyMatrices(q,twig.tr);
          // 极窄视野中，大半针梢虽与视锥的包围球相交，实际投影在屏幕外。
          // 用梢轴线段与各裁剪面比较，旋转伸出范围另按针尖直径和风摆放宽。
          const sway=.008+.042*min(1.,(twig.a.z*br.scale+.43)/max(.812,.216*tr.h));
          if(!tipFacesLens(placement,unit*1.31+sway))continue;
          const diameter=clamp(unit*4.76,.083,.163);
          const macroDist=diameter/max(.882,scale)+unit*1.14+.009;
          const fineDist=diameter*2.186/max(.792,scale)+unit*1.26+.016;
          add(dsq<macroDist*macroDist?macro:dsq<fineDist*fineDist?real:reduced,placement,tint);
        }
      }
    }
    underwood.submit(eye,scale);
    garden.submit(eye,scale);
    snowAprons.submit(eye,scale,mirror);
    treeJewels.submit(eye,mirror,scale);
    envelopeDetail(eye,scale);
    for(const m of streams)commit(m);
  }
  function visitSolids(emit){
    const base=highStem;
    for(const tree of closeForest)if(!tree.crop)emit(base,tree.stem,"root");
    if(underwood)underwood.visitSolids(emit);
    if(garden)for(const {kind,mat} of garden.places)emit(garden.family[kind][0].geometry,mat,"garden");
  }
  function tick(){
    U.clock.value=t+townClock;
    U.wetWind.value=lowMotion?.033:.5+.63*weatherBlend;
  }
  return {plant,tick,bake,submit,supply,submitter,visitSolids,optics:U,streetLight,plan,gustCode,get pots(){return garden;},get underwood(){return underwood;},headroom:(x,z)=>clearance?clearance(x,z):1.65};
})();
const updateFirs=forestPainter.tick;
const naturalFir=forestPainter.plant;
// 离线烘焙只读接口。各对象的坐标和矩阵为已经落位的世界值，切换画质不会改变它们。
function visitForestSolids(emit){forestPainter.visitSolids(emit);}

// 早于树体创建的窗饰、花环也使用同一副枝梢。首次调用时准备，只保留一套母型。
function alpineNeedlePack(){
  if(alpineNeedlePack.batch)return alpineNeedlePack.batch;
  const up=V(0,1,0),right=V(1,0,0),axisZ=V(0,0,1);
  const dice=(n)=>()=>{n=(Math.imul(n,1664525)+1013904223)>>>0;return n/4294967296;};
  const qu=(dir)=>new T.Quaternion().setFromUnitVectors(axisZ,dir);
  const point=(a,b,t)=>a.clone().lerp(b,t);
  const identQ=new T.Quaternion();
  function newBuffer(){
    const p=[],n=[],uv=[],meta=[],idx=[];
    return {
      vert(a,b,u,v,id,cover=1,bias=0,w=0){
        p.push(a.x,a.y,a.z);n.push(b.x,b.y,b.z);uv.push(u,v);
        meta.push(id,cover,bias,w);return uv.length/2-1;
      },
      quad(a,b,c,d){idx.push(a,b,c,b,d,c);},
      tri(a,b,c){idx.push(a,b,c);},
      geo(){
        const g=new T.BufferGeometry();
        for(const [name,data,count] of [["position",p,3],["normal",n,3],["uv",uv,2],["tag",meta,4]])
          g.setAttribute(name,new T.Float32BufferAttribute(data,count));
        g.setIndex(idx);g.computeBoundingSphere();return g;
      },
    };
  }

  // 枝轴截面使用平行移动的局部参考架，枝岔的第一圈压进母枝，不会露出端面。
  function wood(buf,chain,radius,sides,weight,id=1,phase=.17,taper=false) {
    let run=0,roll=0,prev=null,prevX=null;
    const root=radius(0,0);
    const texLength=id===4?.118:id>4&&id<4.5?.084:root>.05?1.52:.161+root*12;
    for(let j=0;j<chain.length;j++) {
      const v=j/(chain.length-1);
      const q=chain[j],r=radius(v,j);
      if(j>0){
        const d=chain[j].distanceTo(chain[j-1]);
        run+=d;
        // 幼枝越来越细，按段计算木纹的轴向长度，避免用粗枝的纹理比例涂到枝尖。
        if(id===1)roll+=d/max(.021,.493*tau*(radius((j-1)/(chain.length-1),j-1)+r)*1.382);
      }
      const d=chain[min(chain.length-1,j+1)].clone().sub(chain[max(0,j-1)]).normalize();
      let x=prevX?prevX.clone().addScaledVector(d,-d.dot(prevX)).normalize():
        V().crossVectors(abs(d.y)>.925?axisZ:up,d).normalize();
      const y=V().crossVectors(d,x);
      prevX=x;
      for(let i=0;i<=sides;i++){
        const f=i/sides,a=f*tau;
        let dir=x.clone().multiplyScalar(C(a)).addScaledVector(y,S(a));
        let w=r*(1+.042*S(a*3+run*5)+.028*C(8*a+run*3.8));
        if(id===4)w*=1+(.491+.213*C(6*a)+.153*S(11*a+2.3))*Math.exp(-23*max(0,q.y));
        const edge=q.clone().addScaledVector(dir,w);
        if(id===4&&sides>20){
          const throat=Math.exp(-3.81*max(.0,q.y));
          const angle=11*a+32*run+.24*S(113*run+a);
          const flute=.023*S(angle)+.012*C(17*a-15*run);
          edge.addScaledVector(dir,r*flute*(.76+.81*throat));
          const tx=x.clone().multiplyScalar(-S(a)).addScaledVector(y,C(a));
          dir.addScaledVector(tx,.194*S(17*a-15*run)-.225*C(angle))
            .addScaledVector(d,.111*throat-.13*C(angle)).normalize();
        }
        const k=buf.vert(edge,dir,(id===4?2:1)*f+phase,(id===1?roll:run/texLength)+phase*.47,id,weight*(.85+.15*v),v,taper?(sides>5?.1:0)+w:id===7?w:0);
        if(j&&i)buf.quad(k-sides-2,k-sides-1,k-1,k);
        prev=k;
      }
    }
  }

  // 每枝的单针沿枝轴螺旋排列。近处由弯曲渐尖的实面组成，远处先对同一批针作两个正交方向积分。
  // 枝上芽鞘不会直接消失。针叶离身时直径约 1 到 2 毫米，中心射线为深色，靠端部偏蓝。
  function tipBud(buf,fine){
    // 小梢末端是已经闭合的越冬芽。褐色芽鳞在细针轴前端相互搭接。
    const m=fine?11:6;
    const ring=fine?[[.968,.004],[.981,.011],[.993,.015],[1.008,.013],[1.023,.006],[1.027,.0002]]:
      [[.956,.004],[.99,.011],[1.026,.0001]];
    for(let i=0;i<ring.length;i++){
      const [z,r]=ring[i];
      for(let k=0;k<=m;k++){
        const a=tau*k/m+i*.247;
        const curl=1.+.116*S(a*4+i);
        const p=V(r*curl*C(a),r*curl*S(a),z);
        const n=V(C(a),S(a),.54*(i+1-ring.length*.5)).normalize();
        const q=buf.vert(p,n,k/m,z*13.,7.431,.726+.142*C(a*3+i),0,r*curl);
        if(i&&k)buf.quad(q-m-2,q-m-1,q-1,q);
      }
    }
  }
  function makeTips(){
    const rnd=dice(19144),tip=newBuffer(),leaves=[];
    wood(tip,[V(0,0,-.02),V(0,0,.28),V(0,0,.71),V(0,0,.97)],u=>.014-.008*u,6,.89,7,.34);
    for(let j=0;j<86;j++){
      const t=.012+.958*(j+rnd())/86,az=j*2.399963+.45*rnd();
      const lateral=V(C(az),S(az),0), side=V(-S(az),C(az),0);
      const r=(.104+.078*rnd())*(1-.55*t*t*t);
      const start=V(.003*C(az),.003*S(az),t);
      const middle=start.clone().addScaledVector(lateral,r*.54).add(V(0,.004,.023+.018*rnd()));
      const end=start.clone().addScaledVector(lateral,r).add(V(0,.012,.056+.062*rnd()+.022*t));
      const pigment=.74+.43*rnd()+.36*t;
      const frosty=S(az)>.24&&rnd()<.32?rnd():0;
      const w=.00465+.00177*rnd(),turn=6.+.094*S(12.44*j);
      let a,b;
      const axis=end.clone().sub(start).normalize(),edge=V().crossVectors(axis,side).normalize();
      for(let i=0;i<2;i++){
        let k;
        for(let n=0;n<3;n++) {
          const angle=tau*n/3;
          const N=side.clone().multiplyScalar(C(angle)).addScaledVector(edge,S(angle));
          const at=(i?middle:start).clone().addScaledVector(N,w*(i?.94:.85));
          k=tip.vert(at,N,w*(i?.94:.85),n,turn,(i?1.12:.63)*pigment,frosty,i?.25:0);
        }
        if(!i)a=k-2; else b=k-2;
      }
      const c=tip.vert(end,axis,0,.5,turn,1.41*pigment,frosty,1);
      for(let n=0;n<3;n++){
        const l=(n+1)%3;
        tip.quad(a+n,a+l,b+n,b+l);tip.tri(b+n,b+l,c);
      }
      leaves.push({start,middle,end,w,pigment,frosty});
    }
    tipBud(tip,false);
    const near=crystalTips(leaves);
    const simplified=newBuffer();
    wood(simplified,[V(0,0,-.02),V(0,0,.966)],u=>.014-.008*u,5,.89,7,.34);
    // 叶枕小于像素时让同一根针的基部合到一点，保留三棱截面、尖端和独立的迎光色。
    for(let j=0;j<leaves.length;j++){
      const {start,middle,end,w,pigment,frosty}=leaves[j];
      const radial=V(start.x,start.y,0).normalize(),side=V(-radial.y,radial.x,0);
      const axis=end.clone().sub(start).normalize(),edge=V().crossVectors(axis,side).normalize();
      const turn=6.+.094*S(12.44*j);
      const a=simplified.vert(start,radial,0,.5,turn,.663*pigment,frosty,0);
      for(let i=0;i<3;i++){
        const theta=tau*i/3;
        const normal=side.clone().multiplyScalar(C(theta)).addScaledVector(edge,S(theta));
        const at=middle.clone().addScaledVector(normal,w*1.181);
        simplified.vert(at,normal,w*1.181,i,turn,1.13*pigment,frosty,.25);
      }
      const c=simplified.vert(end,axis,0,.5,turn,1.41*pigment,frosty,1);
      for(let i=0;i<3;i++){
        const b=a+i+1,d=a+(i+1)%3+1;
        simplified.tri(a,d,b);simplified.tri(b,d,c);
      }
    }
    return {mesh:tip.geo(),near,leaves,reduced:simplified.geo()};
  }
  // 数厘米处可以读出叶枕、针叶的四棱截面、较浅的气孔带和末梢的微弯。
  // 只在某一枚短梢真正接近相机时，才提交它的精细表面。
  function crystalTips(leaves){
    const buf=newBuffer();
    const stalk=[];
    for(let i=0;i<=8;i++)stalk.push(V(.001*S(5.1*i),.0011*C(2.1*i),-.02+1.003*i/8));
    wood(buf,stalk,t=>.0147-.0082*t,10,.94,7,.34);
    tipBud(buf,true);
    for(let j=0;j<leaves.length;j++){
      const {start,middle,end,w,pigment,frosty}=leaves[j];
      const radial=V(start.x,start.y,0).normalize();
      const lateral=V(-radial.y,radial.x,0);
      const root=.0147-.0082*start.z;
      const anchor=start.clone().addScaledVector(radial,root*.513);
      const neck=start.clone().addScaledVector(radial,root*1.148).addScaledVector(axisZ,.0032);
      wood(buf,[anchor,neck],t=>w*(1.59-.476*t),5,.734,7,S(5.13*j));
      const control=middle.clone().multiplyScalar(1.539).addScaledVector(start,-.28).addScaledVector(end,-.259);
      control.z=mix(start.z,end.z,.22+.071*C(j));
      const curve=new T.QuadraticBezierCurve3(point(anchor,neck,.721),control,end);
      const turn=6.+.094*S(12.44*j);
      let previous=[];
      for(let [u,amount] of [[0,.777],[.183,.948],[.418,1.],[.711,.831],[.864,.617],[.959,.292]]){
        const dir=curve.getTangent(u);
        const tx=lateral.clone().applyAxisAngle(dir,.13*S(j)+.331*u);
        const ty=V().crossVectors(dir,tx).normalize();
        const base=curve.getPoint(u);
        const row=[];
        for(let i=0;i<=4;i++){
          const a=i*pi*.5;
          const N=tx.clone().multiplyScalar(C(a)).addScaledVector(ty,S(a)*.838).normalize();
          const p=base.clone().addScaledVector(N,w*amount*(1.-.23*abs(S(a))));
          const norm=N.clone().addScaledVector(dir,.378*u*u).normalize();
          const q=buf.vert(p,norm,w*amount*(1.-.23*abs(S(a))),i,turn,mix(.788,1.416,u)*pigment,frosty,u);
          if(i&&previous.length)buf.quad(previous[i-1],previous[i],q-1,q);
          row.push(q);
        }
        previous=row;
      }
      const k=buf.vert(end,curve.getTangent(1),0.,.5,turn,1.41*pigment,frosty,1.);
      for(let i=1;i<=4;i++)buf.tri(previous[i-1],previous[i],k);
    }
    return buf.geo();
  }
  const needles3D=makeTips();

  return alpineNeedlePack.batch={up,right,axisZ,dice,qu,point,identQ,newBuffer,wood,needles3D}
}
function spruceSprig(length=.16,radius=.022,detail=1){
  const g=alpineNeedlePack().needles3D.mesh;
  const step=Math.round(1/clamp(detail,.2,1.));
  const p=[],n=[],uv=[],col=[],idx=[],table=new Map();
  const raw=g.attributes,w=6.6*radius;
  function corner(i){
    if(table.has(i))return table.get(i);
    const id=p.length/3;table.set(i,id);
    const v=V().fromBufferAttribute(raw.position,i);
    const dir=V().fromBufferAttribute(raw.normal,i);
    const tip=raw.tag.getW(i),frost=raw.tag.getZ(i);
    const age=raw.tag.getY(i);
    if(step>1){
      const factor=raw.tag.getX(i)>6.5?.012:.0044;
      v.addScaledVector(dir,factor*.727*(Math.sqrt(step)-1.));
    }
    p.push(w*v.x,length*v.z,-w*v.y);
    n.push(...V(dir.x/w,dir.z/length,-dir.y/w).normalize().toArray());
    uv.push(raw.uv.getX(i),raw.uv.getY(i));
    if(raw.tag.getX(i)>6.5)col.push(.109,.058,.024);
    else {
      const glow=.069*frost*tip;
      col.push(.073*age+.019*tip+glow,.291*age+.059*tip+glow,.156*age+.084*tip+.14*frost);
    }
    return id;
  }
  for(let i=0;i<g.index.count;i+=3){
    if(i>=108+86*27&&step>1)continue;
    if(i>=108&&Math.floor((i-108)/27)%step!==0)continue;
    for(let j=0;j<3;j++)idx.push(corner(g.index.getX(i+j)));
  }
  const stem=new T.BufferGeometry();
  for(const [name,q,size] of [["position",p,3],["normal",n,3],["uv",uv,2],["color",col,3]])
    stem.setAttribute(name,new T.Float32BufferAttribute(q,size));
  stem.setIndex(idx);stem.computeBoundingSphere();
  return stem;
}
