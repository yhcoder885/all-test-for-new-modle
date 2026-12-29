{
const draw=inViewOfCast;
inViewOfCast=g=>{g.userData.near=true;g.userData.ppm=390;};
const cloud=[[],[]],bladeBottom=[];
const va=tailorPasses[0][0].geometry.attributes;
for(let k=0;k<va.position.count;k++){
 if(va.garment.getY(k)!==3||va.position.getY(k)>-.794)continue;
 const v=V().fromBufferAttribute(va.position,k);
 const side=Math.sign(v.x);
 cloud[(side+1)/2].push(v.sub(V(.103*side,-.743,0)));
}
const blade=bootBladeTemplate.attributes.position;
for(let k=0;k<blade.count;k++){
 const v=V().fromBufferAttribute(blade,k);
 if(v.y<-.069)bladeBottom.push(v);
}
const data=Array.from({length:21},()=>[]);
const tmp=V();
for(let j=0;j<960;j++){
  t=j/20;
  skyPass(t);flyTeam(t);animateCast(t);
  for(let actor of people.slice(0,21)){
    const {legs,i}=actor;
    let best=1;
    for(let [k,l] of legs.entries()){
       const cloudPts=i<5?bladeBottom:cloud[k];
       for(let v of cloudPts){
         tmp.copy(v).applyMatrix4(l.ankle.matrixWorld);
         best=Math.min(best,tmp.y-terrainHeight(tmp.x,tmp.z));
       }
    }
    data[i].push(best);
  }
}
inViewOfCast=draw;
const groups=[data.slice(0,5).flat(),data.slice(5,13).flat(),data.slice(13).flat()];
console.log('两脚最低点减去地面高程，单位为毫米，百分位 [0,1,5,50,95,99,100]。');
for(let [n,q] of groups.entries()){
  const sorted=q.map(x=>x*1000).sort((a,b)=>a-b);
  const stats=[0,.01,.05,.5,.95,.99,1].map(k=>+sorted[Math.round(k*(sorted.length-1))].toFixed(3));
  console.log(['冰面','两侧街道','树旁'][n],stats);
}
}
