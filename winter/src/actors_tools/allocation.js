{
 const monitors=[
    ['球外',0,20,123,0,15,0,55,34],
    ['主街',0,1.68,20,0,1.56,0,54,18],
    ['树下',2.3,1.36,6.7,0,1.32,0,61,25],
    ['冰面',-17,1.68,-3,-14,1.1,-1,51,3],
    ['捧礼盒',2.217,1.218,18.839,2.98,1.11,17.759,57,22.55],
    ['追雪橇',4.283,18.03,6.915,4.3,16,-4,49,34]
 ];
 const outfit=new Set(),portraits=facePasses.flat(),fabric=tailorPasses.flat();
 for(let [geometry,items] of wardrobe)for(let m of [items.batch,items.cheap?.batch,items.distant])if(m)outfit.add(m);
 const clusters={portrait:portraits,coat:fabric,details:[...outfit],reindeer:herdCoats,lines:[towLines.coil]};
 function instances(all){
   let work=0,calls=0;
   for(let m of all)if(m.visible&&(m.count??1)){work+=(m.count??1)*(m.geometry.index?.count||m.geometry.attributes.position.count)/3;calls++;}
   return [work,calls];
 }
 function size(all,used=false,seen=new Set()){
   let bytes=0,update=0;
   function include(a){
      if(!a||seen.has(a.array.buffer))return;
      seen.add(a.array.buffer);bytes+=a.array.byteLength;
      if(a.isInstancedBufferAttribute||a.usage===T.DynamicDrawUsage)update+=a.array.byteLength;
   }
   for(let m of all)if(!used||m.visible&&(m.count??1)){
     const g=m.geometry;
     include(g.index);
     for(let a of Object.values(g.attributes))include(a);
     include(m.instanceMatrix);include(m.instanceColor);
   }
   return [bytes,update];
 }
 function tickCost(n){
   let w=[];
   for(let [label,x,y,z,xx,yy,zz,fov,when] of monitors){
     frame(V(x,y,z),V(xx,yy,zz),fov);cam.updateProjectionMatrix();cam.updateMatrixWorld();
     let begin=process.cpuUsage(),t0=performance.now();
     for(let k=0;k<n;k++){
       let s=when+.9*k/n;
       t=s;skyPass(t);flyTeam(t);animateCast(t);
     }
     const wall=performance.now()-t0;
     const cpu=process.cpuUsage(begin);
     let time=(cpu.user+cpu.system)/n/1000;
     w.push({label,cpu:+time.toFixed(3),wall:+(wall/n).toFixed(3),groups:Object.fromEntries(Object.entries(clusters).map(([name,meshes])=>[name,instances(meshes)])),visible:people.filter(a=>a.g.userData.near).length,
      buffers:size(Object.values(clusters).flat(),true)});
   }
   return w;
 }
 const packed={};
 for(let key in clusters)packed[key]=size(clusters[key]);
 console.log('键为部件，两个数为去重后的全部属性与索引大小、以动态方式更新的属性大小。单位字节。');
 console.log('arrayBytes',JSON.stringify(packed),'poses',coatAtlas.image.data.byteLength+stagPalette.image.data.byteLength);
 tickCost(22);
 const stats=Array.from({length:5},()=>tickCost(72));
 const mid=a=>a.sort((x,y)=>x-y)[2];
 console.log('固定 600×390 测试相机，按每视角 5 组、每组 72 次取组均值的中位数。CPU 时间包含 Node 进程调度的计算任务，墙钟含等待。单位毫秒。');
 console.log('名称、CPU、墙钟、视野内人数、三角形总数、预计常规提交批次、动态几何字节、各组的三角形数与批次数。');
 for(let j=0;j<monitors.length;j++){
   const a=stats[2][j],groups=Object.values(a.groups);
   const time=mid(stats.map(rows=>rows[j].cpu)),wall=mid(stats.map(rows=>rows[j].wall));
   console.log(a.label,time,wall,a.visible,groups.reduce((s,w)=>s+w[0],0),groups.reduce((s,w)=>s+w[1],0),a.buffers[1],JSON.stringify(a.groups));
 }
}
