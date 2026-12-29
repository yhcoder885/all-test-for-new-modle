"""在真实构建的静态场景内抽查钟、轮轨、连杆、檐雪与橱窗图块。需 Node.js，无需显示器。
用法  python3 winter/src/materials_verify.py
"""
import json
from pathlib import Path
import struct
import subprocess
import sys

src = Path(__file__).resolve().parent
root = src.parent
sys.path.insert(0, str(root))
from build import join

# 只替换渲染器、纹理解码和 Canvas。沿用烘焙的布局种子和所有房屋、列车、塔钟构造。
checks = r"""
{
 const check=(ok,msg)=>{if(!ok)throw new Error(msg)};
 globalThis.weatherBlend=1;
 for(let film of [true,false]){
  globalThis.mode=film?"film":"walk";
  manualStrike=.341;
  const first=[Infinity,Infinity],gap=[Infinity,Infinity];
  for(let j=0;j<=5900;j++){
   const age=j*.001;
   globalThis.t=28.4+age;
   swingClappers(age);
   let a=[smallStrike.airGap(Math.abs(pendulum.rotation.z)),largeStrike.airGap(Math.abs(towerClapper.rotation.z))];
   for(let i=0;i<2;i++){
    gap[i]=Math.min(gap[i],a[i]);
    if(a[i]<1e-7)first[i]=Math.min(first[i],age);
   }
  }
  let at=film?midnightChime-28.4:manualStrike;
  check(first.every(x=>Math.abs(x-at)<.00101)&&gap.every(x=>x>=-1e-8),"钟舌触壁时刻错误或穿入钟壁");
  console.log("钟舌",mode,"首次接触（秒）",first,"最小解析间距（米）",gap);
 }
 // 对最粗且最长的柴段和原尺寸执手检查换档偏差。计算远景网格到每个省略顶点的距离。
 for(let [name,geo,scale] of [["柴段",splitOak,V(.12637,.565,.12637)],["窗执手",espagnolette,V(1,1,1)]]){
  const idx=geo.userData.distanceIndex,points=geo.attributes.position,tri=[],p=V(),seen=new Set(idx);
  const q=i=>V().fromBufferAttribute(points,i).multiply(scale);
  for(let j=0;j<idx.length;j+=3){
   let f=new T.Triangle(q(idx[j]),q(idx[j+1]),q(idx[j+2]));
   if(f.getArea()>1e-13)tri.push(f);
  }
  let worst=0;
  for(let j=0;j<points.count;j++)if(!seen.has(j)){
   let dist=Infinity,v=q(j);
   for(let f of tri)dist=Math.min(dist,f.closestPointToPoint(v,p).distanceTo(v));
   worst=Math.max(worst,dist);
  }
  check(worst<geo.userData.distanceError,name+" 的远景轮廓与阈值不符");
  console.log("远景",name,"最大顶点偏差（米）",worst);
 }
 const tyres=stockBays.find(i=>i.m.geometry===tyre);
 let links=0,failed=0;
 for(let m of world.children)if(m.material===railPaint){
  const pos=m.geometry.attributes.position,idx=m.geometry.index.array;
  const p=V(),q=V(),r=V();
  for(let j=0;j<idx.length;j+=3){
   p.fromBufferAttribute(pos,idx[j]);
   q.fromBufferAttribute(pos,idx[j+1]);
   r.fromBufferAttribute(pos,idx[j+2]);
   if(p.distanceTo(q)<.21&&p.distanceTo(r)<.21)continue;
   links++;
   const same=(a,b)=>a.distanceTo(b)>.21&&Math.abs(a.y-b.y)<1e-6&&
     Math.abs(Math.hypot(a.x,a.z)-Math.hypot(b.x,b.z))<1e-5;
   if(!same(p,q)&&!same(p,r)&&!same(q,r))failed++;
  }
 }
 check(links>50000&&!failed,"轨条相邻截面未对正");
 console.log("轨道","相邻截面检查面数",links);
 check(tyres?.items.length===32,"缺少轮箍");
 let error=0,radial=0;
 const M=new T.Matrix4(),p=V();
 for(let k=0;k<tyres.items.length;k++){
  M.fromArray(tyres.src,16*k);
  let side=Math.sign(M.elements[6]);
  for(let g of [tyre,runningPool.get(tyre)]){
   let low=Infinity,left=Infinity,right=-Infinity;
   const a=g.attributes.position;
   for(let j=0;j<a.count;j++){
    p.fromBufferAttribute(a,j);
    if(p.y<-.043||p.y>.054)continue;
    p.applyMatrix4(M);
    low=Math.min(low,p.y);
    if(p.y<.356){
     let v=Math.hypot(p.x,p.z)-(33+side*.751);
     left=Math.min(left,v);right=Math.max(right,v);
    }
   }
   check(left<-.0335&&right>.0335,"踏面未覆盖轨头");
   error=Math.max(error,Math.abs(low-.355));
  }
  const e=M.elements;
  radial=Math.max(radial,Math.abs(Math.hypot(e[12],e[14])-33-side*.751));
 }
 check(error<1e-6&&radial<.0016,"踏面偏离设计轨面");
 console.log("轮轨","双档检查",2*tyres.items.length,"最大高度差（米）",error,"最大横移（米）",radial);
 let drift=0;
 for(let i=0;i<=72;i++){
  valvePose(i*Math.PI/36);
  for(let {rods,driver,slideBlock} of valveLinks){
   let from=V(-.7,0,0).applyMatrix4(rods.matrix),to=V(1.826,0,0).applyMatrix4(driver.matrix);
   drift=Math.max(drift,from.distanceTo(driver.position),to.distanceTo(slideBlock.position));
  }
 }
 check(drift<1e-6,"活塞、传动杆和曲柄销未闭合");
 console.log("连杆","每侧 73 个相位，最大端点误差（米）",drift);
 const falls=church.children.find(obj=>obj.geometry?.attributes.dust).geometry.attributes;
 let areas=[0,0,0];
 for(let i=0;i<falls.position.count;i++){
  let y=falls.position.getY(i),z=falls.position.getZ(i);
  let k=y<5?0:y<13?1:2;
  check(y>=[4.265,12.112,15.09][k]&&z>=[2.987,2.728,2.838][k],"落雪起点偏移");
  check(falls.takeoff.getY(i)>=[3.171,2.911,3.062][k],"檐雪未越过承托面");
  areas[k]++;
 }
 check(areas.every(n=>n>20),"漏掉落雪区域");
 console.log("落雪","门头、石檐、屋顶颗数",areas);
 let nRooms=0,charts=0;
 for(let [name,[offset,count,tiles]] of Object.entries(reliefLayout.shops)){
  const room=rooms.find(r=>(r.userData.house?.name===name||r.parent===townHouses.find(q=>q.name===name).g)&&r.position.y<1);
  let g=room?.userData.full||room?.geometry;
  check(g?.attributes.position.count===count,name+" 的烘焙与实物顶点数量不同");
  const field=g.attributes.exposure;
  for(let j=0;j<count;j++){
   const s=Math.abs(field.getX(j)),t=field.getY(j);
   check(s>0&&s<1&&t>0&&t<1,name+" 的接触光图块超出范围");
  }
  nRooms++;charts+=tiles.length;
 }
 check(nRooms===6,"橱窗数量异常");
 console.log("烘焙","店数",nRooms,"表面图块",charts);
 const memory=new Set();
 let resident=0, total=0;
 for(let m of rooms){
  const g=m.userData.full||m.geometry;
  total+=g.attributes.position.count;
  for(let attr of Object.values(g.attributes)){
   let a=attr.data?.array||attr.array;
   if(memory.has(a))continue;
   memory.add(a);resident+=a.byteLength;
  }
 }
 check(resident<=32*total,"室内属性缓冲有重复副本");
 console.log("室内","顶点总数",total,"属性字节数",resident);
 // 直接调用乘车镜头。字面限制取自现场文字的最大排版宽度，外侧金边允许进入画外。
 {
  const keys={};
  let railStart=0,railYaw=0,railPitch=0;
  globalThis.mode="ride";
  let xs=0,ys=0,ratios=0;
  /* @RIDE_CAMERA@ */
  const sign=station.children.find(m=>m.geometry?.type==="PlaneGeometry"&&
      m.geometry.parameters.width>3.81&&m.geometry.parameters.width<3.99&&m.position.z>.09);
  check(sign,"未找到月台正面站名牌");
  sign.updateWorldMatrix(true,false);
  const {width,height}=sign.geometry.parameters;
  for(let i=39;i<=242;i++){
   ratios++;
   cam.aspect=i*.01;
   for(let j=0;j<8;j++){
    railStart=5*j+.735;
    globalThis.t=railStart+.13;
    rideView(.12);cam.updateProjectionMatrix();cam.updateMatrixWorld(true);
    for(let side of [-1,1])for(let h of [22,187]){
     const a=V(side*width*784/2304,height*(.5-h/230),0).applyMatrix4(sign.matrixWorld).project(cam);
     xs=max(xs,abs(a.x));ys=max(ys,abs(a.y));
    }
   }
  }
  check(xs<1&&ys<1,"月台站名超出首帧");
  console.log("乘车","测试宽高比数量",ratios,"首帧字幕边界",xs,ys);
 }
}
"""

def main():
    atlas = json.loads((src / 'materialsCharts.json').read_text(encoding='utf-8'))
    with (src / 'materialsRelief.png').open('rb') as stream:
        stream.seek(16)
        size = struct.unpack('>II', stream.read(8))
    if size != (atlas['width'], atlas['height']):
        raise ValueError('店内遮挡图与索引尺寸不符')
    s = join()
    setup = s[s.index('// 世界坐标'):s.index('// 远近两层雪与暖白蒸汽')]
    setup = setup.replace('/*omitted*/', 'const texfiles={};', 1)
    stub = (root / 'bake/stub.cjs').read_text(encoding='utf-8')
    stub = stub.replace('THREE_PATH', (root / 'assets/three.min.js').as_posix())
    controls=s[s.index("let trainOffset = 0;"):s.index("function animate(t)")]
    rider=controls+s[s.index("function rideView(dt)"):s.index("function leaveTrain()")]
    batch=checks.replace("/* @RIDE_CAMERA@ */",rider)
    subprocess.run(['node', '--max-old-space-size=2500', '-'],
                   input=(stub+'\n'+setup+'\n'+batch).encode('utf-8'), check=True)

if __name__=='__main__':
    main()
