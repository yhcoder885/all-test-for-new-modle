{
const eye=[];
for (let j=0;j<=470;j++){
  const k=j/470,a=(3.6+k*4.7-12.26)*.115,m=.29*k+.71*smooth(k),q=a+.188-.19*m;
  eye.push([q,37.83+.68*S(pi*k),1.73+.53*S(k*pi*1.24)]);
}
let out=[];
for(let tree of closeForest){
 const {x,y,z,h}=tree,r=Math.hypot(x,z),a=Math.atan2(x,z);
 if(r<34.9||r>46||a>-.295||a<-.97)continue;
 let m=10,t=0;
 for(let j=0;j<eye.length;j++){
  const [angle,radius]=eye[j];
  let d=Math.hypot(Math.sin(angle)*radius-x,Math.cos(angle)*radius-z);
  if(d<m){m=d;t=j/100+3.6}
 }
 out.push([x,y,z,h,r,a,r-.265*h-39.9,m,t].map(v=>+v.toFixed(3)));
}
console.log('x y z h r theta margin nearest sec');
console.log(out.sort((a,b)=>a[5]-b[5]).map(x=>x.join(' ')).join('\n'))
}
