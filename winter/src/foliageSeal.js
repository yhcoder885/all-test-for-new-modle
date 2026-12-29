// 树底与桌面的同款雪花印记。Canvas 与冲压模共享线段，半径为一个臂尖到中心的距离。
function winterRays(draw){
  for(let i=0;i<6;i++){
    const a=tau*i/6,s=S(a),c=C(a);
    const ray=(u,v)=>[s*u+c*v,c*u-s*v];
    draw(ray(.12,0),ray(.985,0),.065);
    for(const side of [-1,1]){
      draw(ray(.51,0),ray(.761,.213*side),.058);
      draw(ray(.714,0),ray(.855,.13*side),.046);
    }
    const angle=a+pi/3;
    draw(ray(.245,0),[.245*S(angle),.245*C(angle)],.058);
    draw(ray(.428,.239),ray(.516,.299),.062);
  }
}
function winterMark(ctx,x,y,r,ink="#eab85e"){
  ctx.save();ctx.translate(x,y);ctx.scale(r,-r);ctx.lineCap="round";ctx.strokeStyle=ink;
  winterRays((a,b,w)=>{
    ctx.lineWidth=w;ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.stroke();
  });
  ctx.restore();
}
function winterSeal(radius=1){
  const seal=new T.Group(),p=[],idx=[],color=[],n=111;
  // 蜡液先沿纸面摊开，再沿冲模的外圈挤出弯月面。外缘保留手工灌蜡的不对称。
  const cross=[[.00001,.0],[.896,.002],[.952,.013],[.987,.038],[.999,.064],[.994,.096],
    [.963,.129],[.914,.148],[.884,.151],[.853,.168],[.832,.192],[.81,.202],[.789,.205],
    [.766,.191],[.751,.166],[.737,.127],[.72,.114],[.696,.113],[.664,.121],[.613,.123],
    [.384,.129],[.00001,.133]];
  for(let i=0;i<cross.length;i++){
    let [r,z]=cross[i];
    for(let j=0;j<n;j++){
      const a=tau*j/n;
      const wobble=.067*S(3*a+.53)+.041*C(7*a)+.019*S(13*a+1.74)+.009*S(17*a+1.01);
      const weight=i<=6?1.:i<10?(10-i)*.191:.061;
      const puddle=Math.pow(max(.0,C(2*a-1.444)),9.2);
      const rb=r*(1.+weight*(wobble+.036*puddle));
      const lip=i<10?.061*S(5*a)+.035*C(19*a):0.;
      const h=z*(1.+wobble*.272+weight*(lip-.037*puddle));
      p.push(rb*S(a),rb*C(a),h);
      // 薄缘透红，最深的压痕发暗。压面渐趋匀净，避免圆心处发散出星芒。
      const tint=(.201*S(12*a+i*.536)+.078*C(6*a-i*.513)+.041*S(17*a+i*.137))*r;
      const edge=.37*Math.pow(max(0,S((.66+.37*wobble)*pi)),2)*smooth((r-.826)/.127);
      const lipGlow=i>9&&i<15?.18+.123*S(4*a-i*.069):0.;
      const depth=i===16?.472:i===17?.641:i===15?.773:1.;
      const burn=(.938+tint+edge+lipGlow)*depth;
      color.push(.538*burn,.0158*burn+edge*.0147,.0113*burn);
      if(i){
        const right=n*i+j,left=n*i+(j+1)%n;
        idx.push(right-n,right,left-n,right,left,left-n);
      }
    }
  }
  const wax=new T.BufferGeometry();
  wax.setAttribute("position",new T.Float32BufferAttribute(p,3));
  wax.setAttribute("color",new T.Float32BufferAttribute(color,3));
  wax.setIndex(idx);wax.computeVertexNormals();
  // 平面压印周围溢出的蜡沿高于中心，雕刻面保留圆润的滚边。
  const plate=new T.MeshStandardMaterial({color:0xffc558,metalness:.327,roughness:.278,emissive:0x56320e});
  const waxM=new T.MeshStandardMaterial({vertexColors:true,roughness:.283,side:T.DoubleSide,emissive:0x330302});
  seal.add(new T.Mesh(wax,waxM));
  // 金属笔画是沿端点圆弧滚出的窄脊，笔画中心略高，内接角各留偏差，侧看有圆钝的厚度。
  const q=[],j=[],normals=[];
  let stroke=0;
  winterRays(([x,y],[u,v],width)=>{
    const radius=width*.342,ang=Math.atan2(v-y,u-x);
    const lift=.0012*(stroke++%7);
    const first=q.length/3,count=14;
    for(const [h,r,nz] of [[.081,.924,.002],[.145,1,.213],[.158,.901,.75],[.162,.66,.978]]){
      for(let end=0;end<2;end++)for(let i=0;i<7;i++){
        const a=ang+pi*(i/6+(end?1.5:.5));
        const ax=.657*(end?u:x)+C(a)*r*radius;
        const ay=.657*(end?v:y)+S(a)*r*radius;
        const altitude=h+lift-.017*(ax*ax+ay*ay);
        const slope=Math.sqrt(1.-nz*nz);
        q.push(ax,ay,altitude);
        normals.push(C(a)*slope,S(a)*slope,nz);
        let k=q.length/3-1,b=k+(i===6&&end?-13:1);
        if(k>=first+count)j.push(k-count,b-count,k,b-count,b,k);
      }
    }
    const ox=.3285*(x+u),oy=.3285*(y+v);
    const center=q.length/3;
    q.push(ox,oy,.165+lift-.017*(ox*ox+oy*oy));
    normals.push(0,0,1);
    for(let i=0;i<count;i++)j.push(center,center-count+i,center-count+(i+1)%count);
  });
  const mark=new T.BufferGeometry();
  mark.setAttribute("position",new T.Float32BufferAttribute(q,3));
  mark.setAttribute("normal",new T.Float32BufferAttribute(normals,3));
  mark.setIndex(j);
  plate.side=T.DoubleSide;
  seal.add(new T.Mesh(mark,plate));
  seal.scale.setScalar(radius);
  return seal;
}

