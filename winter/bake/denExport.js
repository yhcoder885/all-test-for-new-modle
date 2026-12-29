{
 den.updateMatrixWorld(true);
 const label=[],payload=[];
 let xv=0,xt=0;
 const word=v=>Buffer.from(new Uint32Array(v).buffer);
 const fp=v=>Buffer.from(new Float32Array(v).buffer);
 den.traverse(m=>{
   if(!m.userData.home)return;
   let geo=m.geometry,pos=geo.attributes.position,n=geo.attributes.normal,k=geo.attributes.patina;
   const normalMatrix=new T.Matrix3().getNormalMatrix(m.matrixWorld);
   const v=V(),q=V(),i=geo.index;
   const raw=new Float32Array(pos.count*7);
   label.push([m.name,pos.count]);xv+=pos.count;xt+=i.count;
   payload.push(word([pos.count,i.count,m.userData.farRoom?1:0]));
   for(let j=0;j<pos.count;j++){
     v.fromBufferAttribute(pos,j).applyMatrix4(m.matrixWorld);
     q.fromBufferAttribute(n,j).applyMatrix3(normalMatrix).normalize();
     if(!Number.isFinite(v.lengthSq()+q.lengthSq()))throw new Error('模型坐标非数 '+m.name+'/'+j);
     raw.set([v.x,v.y,v.z,q.x,q.y,q.z,k.getW(j)],7*j);
   }
   payload.push(Buffer.from(raw.buffer),word(i.array));
 });
 const path=process.argv[2];
 fs.writeFileSync(path+'.den',Buffer.concat([word([0x5345474c,label.length]),fp(homeSources.flatMap(s=>s.toArray())),...payload]));
 fs.writeFileSync(path+'.labels',JSON.stringify(label));
 console.log(label.length,'parts',xv,'vertices',xt/3,'triangles',seed,'seed');
}
