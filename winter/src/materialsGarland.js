// 门上为枝尖顺向叠压的冬青和松枝混合花环，窗台用绕线固定。叶面沿中脉分折，锯齿带起伏。
const boundSprig=(()=>{
 const positions=[],colors=[],ids=[];
 function add(p,c){
  positions.push(...p.toArray());colors.push(c.r,c.g,c.b);
  return positions.length/3-1;
 }
 function woodStem(base,tip,r){
  let d=tip.clone().sub(base).normalize(),t=d.clone().cross(V(1,.1,0)).normalize(),b=d.clone().cross(t);
  let n=positions.length/3;
  for(let i=0;i<3;i++){
   let a=i*tau/3,offset=b.clone().multiplyScalar(r*C(a)).addScaledVector(t,r*S(a));
   add(base.clone().add(offset),new T.Color(0x4a2e19));
   add(tip.clone().addScaledVector(offset,.27),new T.Color(0x817447));
   let k=n+2*i,l=n+2*((i+1)%3);ids.push(k,l,k+1,k+1,l,l+1);
  }
 }
 function shoot(base,tip,count,r,theta){
  woodStem(base,tip,.018);
  let d=tip.clone().sub(base).normalize(),t=d.clone().cross(V(1,.1,0)).normalize(),e=d.clone().cross(t);
  for(let j=0;j<count;j++){
   let u=(j+.733)/count,phi=theta+j*2.4017;
   let root=base.clone().lerp(tip,u),w=.021+.009*C(j*5);
   let side=t.clone().multiplyScalar(C(phi)).addScaledVector(e,S(phi));
   let off=t.clone().multiplyScalar(-S(phi)*w).addScaledVector(e,C(phi)*w);
   let dir=side.multiplyScalar(r*(1.126+.192*S(j*4)-.632*u*u)).addScaledVector(d,r*(.36+u*.575));
   let mid=root.clone().addScaledVector(dir,.34).addScaledVector(d,-.017);
   let c=new T.Color([0x4e8057,0x487967,0x365f4f,0x285939,0x2b6141][j%5]).multiplyScalar(.813+.231*u);
   let a=add(mid.clone().add(off),c),b=add(mid.clone().sub(off),c);
   let q=add(root,c.clone().multiplyScalar(.39)),f=add(root.clone().add(dir),c.clone().multiplyScalar(1.61));
   ids.push(q,b,a,a,b,f);
  }
 }
 function holly(base,tip,w,twist,c){
  let d=tip.clone().sub(base).normalize(),t=d.clone().cross(V(.1,.16,1)).normalize(),e=d.clone().cross(t);
  t.applyAxisAngle(d,twist);e.applyAxisAngle(d,twist);
  let row=0;
  for(let i=0;i<=8;i++){
   let u=i/8,p=base.clone().lerp(tip,u).addScaledVector(e,w*.32*S(u*pi));
   let f=[.04,.37,.92,.69,1.09,.62,.828,.338,0][i];
   let tone=new T.Color(c).multiplyScalar(.44+.96*S(.04+u*1.77));
   let n=add(p,tone.clone().multiplyScalar(1.57));
   for(let k of [-1,1])add(p.clone().addScaledVector(t,w*f*k).addScaledVector(e,w*f*(.183+.291*C(i*2.78+k))).addScaledVector(d,w*f*.177),tone.clone().multiplyScalar(.998+.205*k));
   if(i)ids.push(row,row+1,n,n,row+1,n+1,row+2,row,n,n+2,row+2,n);
   row=n;
  }
 }
 shoot(V(),V(.03,1.08,.033),39,.178,1.56);
 shoot(V(.006,.216,.007),V(.315,.653,.176),17,.145,.86);
 shoot(V(.011,.494,.014),V(-.264,.841,.119),16,.158,2.98);
 holly(V(.009,.263,.008),V(-.28,.789,.23),.127,.145,0x468863);
 holly(V(.015,.482,.013),V(.241,.975,.289),.144,-.417,0x498948);
 holly(V(.002,.077,.006),V(.126,.535,.252),.129,.417,0x307557);
 const geo=new T.BufferGeometry();
 geo.setAttribute("position",new T.Float32BufferAttribute(positions,3));
 geo.setAttribute("color",new T.Float32BufferAttribute(colors,3));
 geo.setIndex(ids);geo.computeVertexNormals();geo.userData.tiny=true;
 return geo;
})();
function festive(g,x,y,z,r,a){
 const frame=g!==world&&y<1.059,hang=g!==world&&y>2.201;
 let rot=hang?1.437+.533*S(a*6):frame?-pi*.5+.216*S(a*16):-(a+1.713);
 if(frame){
  let dir=x>0?1:-1;
  rot*=dir;x-=r*.671*dir;
  y+=.031;
 }
 const spin=.486*C(a*17.69+x);
 let thickness=frame?1.136:1.347;
 part(g,boundSprig,0xf5ffeb,x,y,z,r*thickness,r*(frame?1.349:1.133),r*1.079,.245*S(a*8),spin,rot,spruceShade);
 if(!frame&&!hang&&C(a*13.31)>.007){
  part(g,boundSprig,0xfffdd7,x,y,z+.014,r*1.199,r*1.075,r*1.027,.219*C(a*3),-spin,rot-.337,spruceShade);
 }
 if(frame||hang){
  part(g,boundSprig,0xe1efd9,x,y+.002,z+.016,r*.93,r*1.01,r*.835,.37*C(a*6),-spin,rot+.472,spruceShade);
 }
 if(frame){
  strut(g,0x44321e,V(x-.061,.864,z-.028),V(x,y,z),.006);
  strut(g,0x573924,V(x,y,z),V(x+.057,.864,z-.023),.006);
 }
 if(C(a*7.1)>.601){
   let col=0x663414;
   strut(g,col,V(x,y,z),V(x+.008,y+.009,z+.44*r),.004);
   strut(g,col,V(x+.004,y+.004,z+.267*r),V(x+.038,y+.024,z+.376*r),.003);
   stud(g,x+.006,y+.012,z+.447*r,r*.153,0xa91824);
   stud(g,x+.036,y+.023,z+.379*r,r*.135,0xbe2739);
   stud(g,x+.013,y+.017,z+.588*r,r*.032,0x43171a);
 }
 if(S(a*9.14)>.782){
   strut(g,0x543718,V(x,y,z),V(x+.017,y+.018,z+.355*r),.004);
   stud(g,x+.016,y+.023,z+.377*r,r*.138,0xcb8c46);
   glow(g,x+.021,y+.024,z+.509*r,.146,0xffb947);
 }
}
