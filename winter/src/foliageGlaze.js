// 周围屋顶、窗格和灯带从树心向外投到经纬图，挂球依自己的高度和半径做近似视差修正。
// 灯点另存相对位置，灯珠的反光随球面法线和视线移动，临近光源不会跟着相机列表跳变。
function prepareGlaze(){
  const texture=glazePanorama();
  texture.wrapS=T.RepeatWrapping;
  optics.jewelSky.value=texture;
  const depth=bauble.frames.length>128?256:128;
  const pos=new Uint8Array(8*depth*4);
  for(let i=0;i<bauble.frames.length;i++){
    const f=bauble.frames[i];
    const near=led.slice().sort((a,b)=>f.p.distanceToSquared(a)-f.p.distanceToSquared(b));
    f.matrix.elements[11]=(i+.5)/depth;
    for(let j=0;j<8;j++){
      let d=near[j].clone().sub(f.p),k=i*32+j*4;
      for(let a=0;a<3;a++)pos[k+a]=clamp(Math.round(d.getComponent(a)*63.5+127.5),0,255);
      pos[k+3]=min(255,Math.round(255*.517/(.416+d.lengthSq())));
    }
  }
  const tap=new T.DataTexture(pos,8,depth,T.RGBAFormat);
  tap.needsUpdate=true;
  optics.jewelWicks.value=tap;
}

