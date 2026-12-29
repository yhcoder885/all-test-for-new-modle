{
const drawAll=judgeRig;
judgeRig=(node,r)=>{const u=drawAll(node,r);u.near=true;u.ppm=600;return u};
const G=herdCoats[0].geometry,A=G.attributes;
// 最密鹿身中的体表顶点。排除单独添加的外层绒毛与腿蹄最下段。
const vertices=[...new Set(actorData(winterTeam.i[0],Uint16Array))].filter(ix=>A.position.getY(ix)>-.476);
const points=vertices.map(k=>{
  let p=V().fromBufferAttribute(A.position,k),w=V().fromBufferAttribute(A.impact,k),j=V().fromBufferAttribute(A.limb,k);
  if(w.x+w.y+w.z<.003)throw Error('no weights');
  w.divideScalar(w.x+w.y+w.z);
  return [p,w,j];
});
let mismatch=0;
const gap=[],worst=new Array(4).fill(null).map(()=>[1]);
const tmp=V(),sample=V();
const all=team.map(b=>b.bones.map(b=>new T.Matrix4()));
for(let step=0;step<320;step++){
  t=step/8;skyPass(t);flyTeam(t);
  const inverse=sleigh.matrixWorld.clone().invert();
  for(let {path,i,s} of reins){
    const pos=(j,x,y,z)=>V(x,y,z).applyQuaternion(team[j].animal.quaternion).add(team[j].animal.position);
    const anchor=j=>pos(j,.386,.04,.321*s);
    mismatch=Math.max(mismatch,path[0].distanceTo(i?anchor(i-1):handle(s,t)),path[12].distanceTo(pos(i,-.524,.063,.327*s)),path[18].distanceTo(anchor(i)));
  }
  for(let [i,{animal,bones}] of team.entries()){
    const mats=all[i];
    for(let [k,b] of bones.entries())mats[k].multiplyMatrices(inverse,b.node.matrixWorld).multiply(b.rest);
    const centre=animal.position;
    const near=reins.filter(line=>line.i===i||line.i===i+1).flatMap(line=>{
      const {s,links,i:idx}=line;
      const coordinates=line.path;
      const range=[];
      for(let k=0;k<coordinates.length-1;k++){
        let start=coordinates[k],end=coordinates[k+1];
        if(Math.min(start.distanceTo(centre),end.distanceTo(centre))<1.91){
           const d=end.clone().sub(start);
           const lo=Math.min(start.x,end.x)-.063,hi=Math.max(start.x,end.x)+.063;
           range.push({start,axis:d,inv:1./d.lengthSq(),s,idx,k,lo,hi});
        }
      }
      return range;
    });
    let best=.063*.063;
    for(let [p,w,j] of points){
      sample.copy(p).applyMatrix4(mats[j.x]).multiplyScalar(w.x);
      if(w.y>0)sample.addScaledVector(tmp.copy(p).applyMatrix4(mats[j.y]),w.y);
      if(w.z>0)sample.addScaledVector(tmp.copy(p).applyMatrix4(mats[j.z]),w.z);
      for(let r of near){
        if(sample.x<r.lo||sample.x>r.hi)continue;
        const {start,axis,inv:inverse,s,idx,k}=r;
        tmp.copy(sample).sub(start);
        const u=clamp(axis.dot(tmp)*inverse);
        let dist=tmp.addScaledVector(axis,-u).lengthSq();
        if(dist<best)best=dist;
        if(dist<worst[i][0])worst[i]=[dist,t,idx,k,s,p.toArray().map(x=>+x.toFixed(3))];
      }
    }
    gap.push(Math.sqrt(best));
  }
}
gap.sort((a,b)=>a-b);
console.log('40 秒，每秒 8 次。握柄和两处导环端点最大偏差',mismatch);
console.log('绳心到鹿侧体表顶点，最短距离、1%、10% 和中位，超出 63 mm 的值计 63 mm',gap[0],gap[13],gap[128],gap[640]);
console.log('扣除绳半径的净空',gap[0]-.0121);
if(mismatch>1e-6||gap[0]<.02)throw new Error('牵绳过近或离开导环');
judgeRig=drawAll;
}
