// 近远共用顶点和照明。对每一条转台经线、圆边与分片曲面计算可省的采样点。
// 省点的容许弦高在摄像机中小于四分之一个像素。角点、边界和薄壁均保留。
const homeVariants=[];
function profileIndices(geo,layout,sx,sy,sz,eps) {
 const pos=geo.attributes.position.array,idx=geo.index?.array;
 if(!idx||idx.length<150)return;
 let n=geo.parameters;
 let u=0,v=0;
 // 规则网格所有面的顺序从原索引读取。球极保留塌缩点，顶点法线不重算。
 if(layout)[u,v]=layout;
 else if(geo.type==='LatheGeometry'){u=n.points.length-1;v=n.segments;}
 else if(geo.type==='TorusGeometry'){u=n.tubularSegments;v=n.radialSegments;}
 else if(geo.type==='TubeGeometry'){u=n.radialSegments;v=n.tubularSegments;}
 else if(geo.type==='SphereGeometry'){u=n.widthSegments;v=n.heightSegments;}
 if(u<=0||v<=0||(u+1)*(v+1)*3!==pos.length)return;
 const rev=(()=>{let [a,b,c]=idx;return ((b%(u+1))-(a%(u+1)))*(Math.floor(c/(u+1))-Math.floor(a/(u+1)))<
   (c%(u+1)-a%(u+1))*(Math.floor(b/(u+1))-Math.floor(a/(u+1)));})();
 const tolerance=eps*eps;
 function subset(n,m,stride,across){
  let list=Array.from({length:n+1},(_,j)=>j);
  if(n<5)return list;
  // 若一个点比其相邻弦所表示的位置偏得过远，则整列保留。
  function permitted(a,j,b){
   for(let k=0;k<=m;k++){
    let h=k*across,x=h+stride*a,y=h+stride*j,z=h+stride*b;
    let dx=(pos[z]-pos[x])*sx,dy=(pos[z+1]-pos[x+1])*sy,dz=(pos[z+2]-pos[x+2])*sz;
    let px=(pos[y]-pos[x])*sx,py=(pos[y+1]-pos[x+1])*sy,pz=(pos[y+2]-pos[x+2])*sz;
    const t=clamp((px*dx+py*dy+pz*dz)/max(1e-12,dx*dx+dy*dy+dz*dz));
    px-=t*dx;py-=t*dy;pz-=t*dz;
    if(px*px+py*py+pz*pz>tolerance)return false;
   }
   return true;
  }
  for(let pass=0;pass<3&&list.length>=7;pass++){
    let next=[0],last=list.length-1,could=true;
    for(let i=1;i<last;i++){
      // 第一轮后还要复查之前所有原始点，避免用连续几次小误差抹平大形。
      let l=list[i-1],r=list[i+1],good=could;
      if(good)for(let j=l+1;j<r;j++)if(!permitted(l,j,r)){good=false;break;}
      if(!good)next.push(list[i]);
      could=!good;
    }
    next.push(n);
    if(next.length===list.length)break;
    list=next;
  }
  return list;
 }
 // 转台剖面有材料边界和接触边，只减圆周采样。纵向封口的连接点保持。
 const x=geo.type==='LatheGeometry'?Array.from({length:u+1},(_,j)=>j):subset(u,v,3,3*(u+1));
 const y=subset(v,u,3*(u+1),3);
 if(x.length===u+1&&y.length===v+1)return;
 const chosen=[];
 for(let j=0;j<y.length-1;j++)for(let i=0;i<x.length-1;i++){
   const a=y[j]*(u+1)+x[i],b=y[j]*(u+1)+x[i+1],c=y[j+1]*(u+1)+x[i],d=y[j+1]*(u+1)+x[i+1];
   if(rev)chosen.push(a,c,b,b,c,d);else chosen.push(a,b,c,b,d,c);
 }
 return chosen;
}
function setHomeFormats(g){
 const a=g.attributes;
 const unit=new Int16Array(a.normal.array.length);
 for(let i=0;i<unit.length;i++)unit[i]=Math.round(32767*clamp(a.normal.array[i],-1.,1.));
 g.setAttribute('normal',new T.BufferAttribute(unit,3,true));
 if(renderer.capabilities.isWebGL2){
  for(let k of ['patina']){
   const tab=a[k],source=tab.array,compact=new Uint16Array(source.length),toHalf=T.DataUtils.toHalfFloat;
   for(let j=0;j<source.length;j++)compact[j]=toHalf(source[j]);
   g.setAttribute(k,new T.Float16BufferAttribute(compact,tab.itemSize));
  }
 }
 g.deleteAttribute('contact');
}
function chooseInterior(eye) {
 const f=eye.userData.focal||eye.projectionMatrix.elements[5]*view.height*.5;
 const point=eye.position;
 for(let {m,hi,lite,margin,sphere} of homeVariants){
   sphere.copy(hi.boundingSphere).applyMatrix4(m.matrixWorld);
   const d=sphere.distanceToPoint(point);
   m.geometry=d* .279>f*margin?lite:hi;
 }
}
