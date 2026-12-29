let listGeo={};
for(let [geo,items] of wardrobe){
 if(!geo.index||geo.index.count<290*3)continue;
 const key=lodName(geo);if(listGeo[key])continue;
 const p=geo.attributes.position;
 let vector=(attr,j)=>attr ? [attr.getX(j),attr.getY(j),attr.getZ(j)]:[0,0,0];
 const a=Array.from({length:p.count},(_,j)=>{
   const pos=vector(p,j),n=vector(geo.attributes.normal,j),color=vector(geo.attributes.color,j);
   return [pos,n.concat([color[0],color[2]])];
 });
 listGeo[key]=[a.flatMap(q=>q[0]),Array.from(geo.index.array),a.flatMap(q=>q[1]),items.length];
}
console.log(JSON.stringify(listGeo));
