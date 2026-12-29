// 重放 watch.py 的真实相机位置和时钟，以同一组角色姿态比较两种水面反射提交范围。
// 使用测试平面、固定车厢和给定镜头，仅检查角色与飞行队，不采样渲染器。
{
const prior=seesReflection;
function looseEnvelope(p,r){
 const eye=cam.position;
 if(Math.hypot(eye.x+17,eye.z)>28.6)return false;
 const mirror=V(p.x,.07-p.y,p.z).sub(eye).applyQuaternion(inverseEye);
 const h=Math.tan(cam.fov*pi/360),margin=r*(1.15+.43*h*max(1.,cam.aspect));
 return mirror.z<r&&abs(mirror.x)<max(0,-mirror.z)*h*cam.aspect+margin&&abs(mirror.y)<max(0,-mirror.z)*h+margin;
}
const batch=new Set([...facePasses.flat(),...tailorPasses.flat(),...herdCoats,towLines.coil]);
for(let [geometry,items] of wardrobe){
 for(let m of [items.batch,items.cheap?.batch,items.distant])if(m)batch.add(m);
}
const tallies=[0,0,0,0,0,0];
let largestSaving=0,extra=0,used=0;
for(let q of castSampleList){
 mode='inspect';t=q.time;airOffset=q.air-q.time;airShift=0;
 cam.position.fromArray(q.camera);cam.quaternion.fromArray(q.rotation);
 cam.fov=q.lens;cam.aspect=q.size[0]/q.size[1];
 cam.updateProjectionMatrix();cam.updateMatrixWorld();
 let previous=0;
 for(let [j,test] of [looseEnvelope,prior].entries()){
    seesReflection=test;
    skyPass(t);flyTeam(t);animateCast(t);
    let work=0,groups=0;
    for(let m of batch)if(m.visible&&(m.count??1)){
       const geo=m.geometry;
       work+=(m.count??1)*(geo.index?.count||geo.attributes.position.count)/3;
       groups++;
    }
    tallies[j]+=work;tallies[j+2]+=groups;tallies[j+4]+=people.filter(p=>p.g.userData.near).length;
    if(!j)previous=work;
    else {largestSaving=max(largestSaving,previous-work);extra=max(extra,work-previous);}
 }
 used++;
}
seesReflection=prior;
console.log('姿态样本数',used,'原提交与湖面线段筛选的均值（三角形、批次、人物）',tallies.map(n=>+(n/used).toFixed(2)));
console.log('单次减少与新增三角形数的峰值',largestSaving,extra);
}
