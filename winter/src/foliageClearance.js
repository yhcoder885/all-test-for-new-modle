// 枝下净高取自实际承重木轴和雪面的顶点。单针、细梢与挂线不当成实墙。
// 每格 6.25 厘米，平面覆盖近裁剪面、行走摆幅和风摆。高度以厘米保存。
function underBranch(){
  const row=1024,cap=new Uint8Array(row*row),samples=new Uint8Array(row*row);
  cap.fill(255);
  for(let tr of closeForest){
    if(tr.hero||tr.h<2.01&&tr.y===0||Math.hypot(tr.x,tr.z)>32.193)continue;
    for(const b of tr.branches){
      if(b.j<0||b.mid.y-b.bound.radius>2.152||b.mid.y+b.bound.radius<.328)continue;
      const e=b.matrix.elements;
      for(let layer of [1,2,4]){
        if(layer===2&&b.span<1.371)continue;
        const p=b.prototype.forms[layer].attributes.position.array;
        for(let v=0;v<p.length;v+=3){
          const u=p[v],w=p[v+1],l=p[v+2];
          const y=e[1]*u+e[5]*w+e[9]*l+e[13];
          if(y<.328||y>2.152)continue;
          const x=(e[0]*u+e[4]*w+e[8]*l+e[12])*16+512;
          const z=(e[2]*u+e[6]*w+e[10]*l+e[14])*16+512;
          if(x<3||z<3||x>1021||z>1021)continue;
          const i=(x|0)+row*(z|0),height=(y*100)|0;
          if(!samples[i]||samples[i]>height)samples[i]=height;
        }
      }
    }
  }
  for(let k=0;k<samples.length;k++){
    const h=samples[k];
    if(!h)continue;
    for(let j=-2;j<=2;j++)for(let i=-2;i<=2;i++){
      const a=k+j*row+i;
      if(cap[a]>h)cap[a]=h;
    }
  }
  return (x,z)=>{
    if(abs(x)>31||abs(z)>31)return 1.65;
    const h=cap[((x*16+512)|0)+row*((z*16+512)|0)];
    if(h===255)return 1.65;
    const terrain=typeof terrainHeight==="function"?terrainHeight(x,z):0;
    return min(1.65,h*.01-.157-terrain);
  };
}
