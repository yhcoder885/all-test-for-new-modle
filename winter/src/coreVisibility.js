// 离屏几何的工作量要随实际所占的像素变化。静态模型做分区，共享变体，近处保留原拓扑。
// 可见性只影响 GPU 提交，不改场景中的世界坐标、时间、动画和落脚逻辑。
const shapePool=new Map(),lowIndexPool=new WeakMap();
function indexForDistance(g){
 if(lowIndexPool.has(g))return lowIndexPool.get(g);
 if(g.userData.distanceIndex)return g.userData.distanceIndex;
 const p=g.parameters||{},u=p.widthSegments,v=p.heightSegments;
 let index=null;
 if((g.type==='SphereGeometry'||g.type==='PlaneGeometry')&&u>=8&&v>=3){
  let a=Math.max(5,Math.round(u*.46)),b=Math.max(3,Math.round(v*.45));
  const i=(x,y)=>Math.round(y*v/b)*(u+1)+Math.round(x*u/a);
  index=[];
  for(let y=0;y<b;y++)for(let x=0;x<a;x++){
   let p0=i(x,y),p1=i(x+1,y),p2=i(x,y+1),p3=i(x+1,y+1);
   if(g.type==='SphereGeometry'){
    if(y!==0)index.push(p1,p0,p3);
    if(y!==b-1)index.push(p0,p2,p3);
   }else index.push(p0,p2,p1,p2,p3,p1);
  }
 }else if(g.type==='LatheGeometry'&&p.segments>=10){
  let u=p.segments,v=p.points.length,m=Math.max(6,Math.round(u*.443));
  index=[];
  for(let x=0;x<m;x++)for(let y=0;y<v-1;y++){
   const left=v*Math.round(x*u/m)+y,right=v*Math.round((x+1)*u/m)+y;
   index.push(left,right,left+1,right+1,left+1,right);
  }
 }
 lowIndexPool.set(g,index);
 return index;
}
function geoVariant(g){
 if(shapePool.has(g))return shapePool.get(g);
 let alt=null;
 if(g===roundStock){
  // 顶点着色器识别该标记，边角低于子像素后闭合至零，保持墙段之间严丝合缝。
  alt=new T.BoxGeometry().scale(1.001,1.001,1.001);
 }else{
  let idx=indexForDistance(g);
  if(idx){alt=new T.BufferGeometry();alt.attributes={...g.attributes};alt.setIndex(idx);}
 }
 shapePool.set(g,alt);
 return alt;
}
const facadeTests=[],activeTests=[];
function prepareVisibility(){
 let cursor=0;
 for(let h of townHouses){
  let obj=h.g,a=obj.rotation.y,base=obj.position,w=h.w;
  // 以真实的室内隔墙、洞口之间的砖墙为遮挡面。只在整个包围球的投影能落入实体时剔除。
  let windows=windows3D.slice(cursor,cursor+(h.h>=5.05?16:8));cursor+=windows.length;
  for(let r of rooms)if(r.parent===obj){
   let doors=windows.filter(p=>Math.abs(p.center.y-r.position.y-1.47)<.4);
   if(doors.length)r.userData.portals=doors;
   r.userData.house=h;
   r.userData.full=r.geometry;
  }
  for(let j=0;j<=4;j++){
   let wall=j===4,u=wall?a:a+j*pi*.5,nx=S(u),nz=C(u);
   let d=wall?-1.805:j%2?h.w*.5:2.8;
   let mid=V(base.x+d*nx,0,base.z+d*nz);
   const width=(j%2?2.8:w*.5)-(wall?.19:.16);
   const zone=windows.filter(p=>!wall&&p.normal.x*nx+p.normal.z*nz>.99);
   const cutouts=zone.map(p=>({x:(p.center.x-mid.x)*nz-(p.center.z-mid.z)*nx,y:p.center.y,w:p.width*.5+.055,h:p.height*.5+.055}));
   const end=wall?(h.h>=5.05?Math.min(h.h-.22,5.59):Math.min(h.h-.25,2.84)):h.h-.16;
   let limit=new T.Sphere(V(mid.x,(end+.14)*.5,mid.z),Math.hypot(width,end*.5));
   facadeTests.push({nx,nz,mid,width,base:wall?.17:.54,end,limit,cutouts,wall});
  }
 }
 for(let p of windows3D)if(!p.bounds)p.bounds=new T.Sphere(p.center,Math.hypot(.5*p.width,.5*p.height)+.052);
}
function chooseOccluders(eye){
 const e=eye.position;activeTests.length=0;
 for(let f of facadeTests){
  const x=e.x-f.mid.x,z=e.z-f.mid.z;
  f.ed=f.nx*x+f.nz*z;
  if((!f.wall&&f.ed<.08)||abs(f.ed)<.08||f.limit.distanceToPoint(e)>24||!viewCull.intersectsSphere(f.limit))continue;
  if(eye!==cam&&viewCull.planes[5].distanceToPoint(f.limit.center)<f.limit.radius)continue;
  f.eu=f.nz*x-f.nx*z;f.ey=e.y;f.face=Math.sign(f.ed);f.dist=abs(f.ed);
  activeTests.push(f);
 }
 activeTests.sort((a,b)=>a.dist-b.dist);
}
function behindMasonry(s){
 if(hiddenBySolid(s))return true;
 let c=s.center,r=s.radius+.03;
 if(r>3.18)return false;
 for(let f of activeTests){
  let x=c.x-f.mid.x,z=c.z-f.mid.z,d=-(f.nx*x+f.nz*z)*f.face;
  if(d<r+.094)continue;
  let dz=f.dist+d,k=f.dist/dz,y=f.ey+(c.y-f.ey)*k;
  if(y<=f.base||y>=f.end)continue;
  let du=f.nz*x-f.nx*z-f.eu,u=f.eu+k*du;
  if(abs(u)>=f.width)continue;
  let dr=r*f.dist/(dz-r);
  let h=dr*(1+abs(c.y-f.ey)/dz),w=dr*(1+abs(du)/dz);
  if(abs(u)+w>=f.width||y-h<=f.base||y+h>=f.end)continue;
  let open=false;
  for(let p of f.cutouts)if(abs(u-p.x)<p.w+w&&abs(y-p.y)<p.h+h){open=true;break}
  if(!open)return true;
 }
 return false;
}
// 每件室内物品使用已经旋转到室内坐标的实际包围盒。灯罩、柜面和靠近窗的物件
// 在任何距离都保留能覆盖像素的轮廓。远处只省去不能分辨的瓶口、针脚和餐具等索引段。
function catalogueItem(items,first,last,start,p){
 let a=1e5,b=1e5,c=1e5,d=-1e5,e=-1e5,f=-1e5;
 for(let i=start*3;i<p.length;i+=3){
  let x=p[i],y=p[i+1],z=p[i+2];
  a=min(a,x);d=max(d,x);b=min(b,y);e=max(e,y);c=min(c,z);f=max(f,z);
 }
 let x=d-a,y=e-b,z=f-c,l=Math.hypot(x,y,z);
 let diameter=min(l*.674,Math.sqrt(x*y+y*z+x*z)*1.247+.138*l);
 items.push({first,last,diameter});
}
function prepareRoomLevels(m,g,far,items){
 const other=new T.BufferGeometry();other.attributes={...g.attributes};
 if(!g.boundingSphere)g.computeBoundingSphere();
 other.boundingSphere=g.boundingSphere;
 m.userData.far=other;
 if(!items.length){other.setIndex(far);return}
 // 在同一几何体上只改 drawRange，无须重传索引或切换纹理。稳定排序保持同类叠片的顺序。
 const index=g.attributes.position.count>65534?new Uint32Array(far.length):new Uint16Array(far.length);
 items.sort((a,b)=>b.diameter-a.diameter);
 const threshold=new Float32Array(items.length),counts=new Uint32Array(items.length+1);
 let offset=0;
 for(let i=0;i<items.length;i++){
  let item=items[i];threshold[i]=item.diameter;
  for(let k=item.first;k<item.last;k++)index[offset++]=far[k];
  counts[i+1]=offset;
 }
 if(offset!==far.length)throw new Error('室内分组不连续');
 other.setIndex(new T.BufferAttribute(index,1));m.userData.furniture={threshold,counts};
}
function submitRooms(eye,mirror,all){
 const e=eye.position;
 for(let m of rooms){
  const data=m.userData,
        doors=data.portals;
  if(!doors?.length){m.visible=true;continue}
  let visible=all,nearest=Infinity;
  for(let p of doors){
   let dx=e.x-p.center.x,dz=e.z-p.center.z;
   if(dx*p.normal.x+dz*p.normal.z<-.15||!viewCull.intersectsSphere(p.bounds)||behindMasonry(p.bounds))continue;
   visible=true;
   nearest=Math.min(nearest,p.bounds.distanceToPoint(e));
  }
  if(!visible&&data.house){
   let h=data.house;
   if(Math.hypot(h.g.position.x-e.x,h.g.position.z-e.z)<Math.hypot(h.w*.5,2.8)+.32&&abs(m.position.y+1.58-e.y)<2.4){visible=true;nearest=0}
  }
  m.visible=visible;
  if(!visible||!data.far)continue;
  const focal=eye.userData.focal;
  m.geometry=nearest>(mirror?4.5:Math.max(7,focal*.019))?data.far:data.full;
  if(m.geometry!==data.far||!data.furniture)continue;
  const {threshold,counts}=data.furniture;
  // 从窗平面再退一段余量，以相机前向深度给出投影面积的上界。相机极斜时保留更多。
  const area=(mirror?.956:.713)*max(0,nearest-1.52)/(focal*(1+1/Math.abs(eye.projectionMatrix.elements[0])));
  let lo=0,hi=threshold.length;
  while(hi>lo){
    let mid=(lo+hi)>>>1;
    if(threshold[mid]>=area)lo=mid+1;else hi=mid;
  }
  m.geometry.setDrawRange(0,counts[lo]);
 }
}
function prepareSlices(m,geo,mat,items){
 if(mat===glazing)return;
 const decor=geo===tuft||geo===rivet||geo===flute||geo===pineFoot||geo.userData.tiny===true;
 const frost=mat===snowSkin;
 const alt=(geo.userData.distanceIndex||geo===roundStock||frost||geo===rivet||geo===ped||geo===shard||geo===ball||(typeof ornamentGeo!=="undefined"&&geo===ornamentGeo))?geoVariant(geo):null;
 if(items.length<6&&!decor&&!frost&&!alt)return;
 if(!geo.boundingSphere)geo.computeBoundingSphere();
 if(!geo.boundingBox)geo.computeBoundingBox();
 const ext=geo.boundingBox.getSize(V());
 m.computeBoundingSphere();
 const grid=new Map(),cell=geo===roundStock||frost||decor?1.58:3.35;
 for(let member of items){
  const M=member[0],e=M.elements;
  let k=Math.floor(e[12]/cell)+1000*(Math.floor(e[14]/cell)+1000*Math.floor(e[13]/cell));
  let g=grid.get(k);
  if(!g)grid.set(k,g={bounds:null,objs:[],feature:0,extent:0,girth:0});
  let sphere=geo.boundingSphere.clone().applyMatrix4(M);
  if(!g.bounds)g.bounds=sphere;else g.bounds.union(sphere);
  // 以曲面实际横向尺寸、倒角宽度定屏幕误差。高而窄的转台柱脚只看直径。
  const sx=Math.hypot(e[0],e[1],e[2]),sy=Math.hypot(e[4],e[5],e[6]),sz=Math.hypot(e[8],e[9],e[10]);
  let f=geo.userData.distanceError||(geo===roundStock?Math.min(.012,.125*sx,.125*sy,.125*sz):
    geo===ped?.012:geo===shard?Math.max(sx,sz)*.045:
    geo===rivet||geo===ball?Math.max(sx,sy,sz)*.117:
    frost?Math.max(sx*.024,sy*.087,sz*.031):Math.max(sx,sy,sz)*.082);
  let x=sx*ext.x,y=sy*ext.y,z=sz*ext.z;
  const width=max(x,y,z),thin=Math.min(x,y,z);
  g.extent=Math.max(width,g.extent);
  g.girth=Math.max(g.girth,x+y+z-width-thin);
  g.feature=Math.max(g.feature,f);
  g.objs.push(member);
 }
 const groups=[...grid.values()];let n=0;
 for(let a of groups){
  a.begin=n;
  for(let [M,col] of a.objs){m.setMatrixAt(n,M);m.setColorAt(n++,col)}
  a.end=n;delete a.objs;
 }
 const variants=[m];
 if(alt){
  const mm=new T.InstancedMesh(alt,mat,n);mm.visible=false;mm.boundingSphere=m.boundingSphere;mm.userData.lodProxy=true;
  mm.setColorAt(0,new T.Color(0xffffff));world.add(mm);variants.push(mm);
 }
 for(let a of variants){
  a.instanceMatrix.setUsage(T.DynamicDrawUsage);
  a.instanceColor.setUsage(T.DynamicDrawUsage);
 }
 slices.push({m,groups,size:items.length,variants,decor,frost,geo,limit:decor?(geo===rivet?13:geo===tuft?27:21):Infinity,
  matrices:m.instanceMatrix.array.slice(),colors:m.instanceColor.array.slice()});
}
function clipScene(eye,mirror=false){
 viewCull.setFromProjectionMatrix(matCull.multiplyMatrices(eye.projectionMatrix,eye.matrixWorldInverse));
 const all=!mirror&&renderer.shadowMap.needsUpdate;
 const quality=chosenQuality==='low'?.81:chosenQuality==='high'?1.12:1;
 const refRT=eye===reflected?lakeRT:reflectionRT;
 const focal=eye.userData.focal=Math.abs(eye.projectionMatrix.elements[5])*.5*(mirror?refRT.viewport.w:innerHeight*ratio)*quality;
 stoneScreens.begin(eye,all);
 chooseOccluders(eye);
 if(typeof clipRunningStock==='function')clipRunningStock(eye,mirror);
 for(let {m,geo,groups,size,variants,limit,matrices,colors,decor} of slices){
  if(!all&&(!viewCull.intersectsSphere(m.boundingSphere)||behindMasonry(m.boundingSphere))){
   for(let v of variants)v.visible=false;
   continue;
  }
  const hashes=[0,0],nums=[0,0];
  for(let a of groups){
   a.level=-1;
   if(!all&&(!viewCull.intersectsSphere(a.bounds)||behindMasonry(a.bounds)))continue;
   let dist=a.bounds.distanceToPoint(eye.position);
   if(!all&&decor&&dist>limit*quality*(mirror?.57:1)*clamp(focal/410,.65,2.44))continue;
   // 以小组内最大的长轴和次轴为界，保留能看到的细线、实心灯和窗柱。
   if(!all&&dist>0&&((a.extent*focal<dist*(mirror?1.13:.674))||
      (a.girth*focal<dist*(mirror?.47:.287)&&a.extent*focal<dist*(mirror?3.33:2.36))))continue;
   let lod=(!all&&variants.length>1&&a.feature*focal<(mirror?1.22:.74)*dist)?1:0;
   a.level=lod;nums[lod]+=a.end-a.begin;
   hashes[lod]=(Math.imul(hashes[lod],16777619)^a.end)>>>0;
  }
  for(let i=0;i<variants.length;i++){
   let dst=variants[i],num=nums[i];
   dst.visible=num>0;
   if(!num)continue;
   if(dst.count===num&&dst.userData.hash===hashes[i])continue;
   dst.userData.hash=hashes[i];dst.count=num;
   let A=dst.instanceMatrix.array,B=dst.instanceColor.array;
   if(num===size){A.set(matrices);B.set(colors)}
   else {
    let at=0;
    for(let a of groups)if(a.level===i){
     A.set(matrices.subarray(a.begin*16,a.end*16),at*16);
     B.set(colors.subarray(a.begin*3,a.end*3),at*3);
     at+=a.end-a.begin;
    }
   }
   for(let attr of [dst.instanceMatrix,dst.instanceColor]){
    if(attr.clearUpdateRanges){attr.clearUpdateRanges();attr.addUpdateRange(0,num*attr.itemSize)}
    attr.needsUpdate=true;
   }
  }
 }
