/* 球座、内槽和压环。从底部毛毡、扣边、圆腹到上方玻璃承口，尺寸共用同一个截面。 */
const homeKind=Object.freeze({
 board:0,burl:1,bronze:2,iron:3,enamel:4,paper:5,paraffin:6,well:9,
 carbon:12,sinew:13,leaf:14,berry:15,ribbon:16,stone:17,bulb:18,
 pane:19,coal:20,twig:21,china:22,runner:23,oak:24,velvet:25,
 thinWax:26,leather:27,wool:28,plaster:29,patina:30,glass:31,page:32,card:33,pin:34,skylight:35
});
const Hm=homeKind;
function homePlank(w,x,y,z,wid,hi,dep,r=.26,rx=0,ry=0,rz=0,axis=-1){
 const span=[wid,hi,dep];
 if(axis<0)axis=span.indexOf(Math.max(...span));
 const a=(axis+1)%3,b=(axis+2)%3,d=span[a]>span[b]?a:b,e=d===a?b:a;
 const orig=w.p.length/3;
 w.board(x,y,z,wid,hi,dep,r,rx,ry,rz);
 const q=new T.Quaternion().setFromEuler(new T.Euler(rx,ry,rz,'YXZ')).invert(),v=V(),n=V(),ctr=V(x,y,z);
 let hash=S(x*5.173+y*28.631-z*1.329)*91143.645;
 const u=hash-Math.floor(hash),sh=C(hash*3.528);
 for(let i=orig;i<w.p.length/3;i++){
  v.fromArray(w.p,3*i).sub(ctr).applyQuaternion(q);
  n.fromArray(w.n,3*i).applyQuaternion(q);
  let side=v.getComponent(d),depth=v.getComponent(e);
  if(abs(n.getComponent(axis))>.82){
   w.uv[2*i]=4.5+.00244*side;
   w.uv[2*i+1]=sh*.066+.00244*depth;
  }else{
   w.uv[2*i]=u+.00261*v.getComponent(axis);
   w.uv[2*i+1]=sh+.00261*(side+.745*depth*signHome(side+n.getComponent(e)));
  }
 }
 return w
}
function signHome(s){return s<0?-1:1}
denUniform.enameled.value=canvas(1536,256,(c,w,h)=>{
 c.fillStyle='#111111';c.fillRect(0,0,w,h);
 c.strokeStyle='#ffffff';c.lineWidth=4;
 for(let y of [14,22,234,242])c.strokeRect(-15,y,w+30,1);
 function pip(x,y,l){
  c.beginPath();c.moveTo(x,y-l);c.lineTo(x+l*.46,y);c.lineTo(x,y+l);c.lineTo(x-l*.46,y);c.closePath();c.fill()
 }
 const z=w/3;
 for(let column=0;column<3;column++){
  const cx=(.5+column)*z;
  winterMark(c,cx,128,column===1?92:74,'#fff');
  c.fillStyle='#d5d5d5';c.lineWidth=3.1;
  for(let s of [-1,1]){
   const antler=(px,py)=>[cx+s*px,128+py];
   c.beginPath();c.moveTo(...antler(94,9));c.bezierCurveTo(...antler(181,35),...antler(179,-12),...antler(237,-4));c.stroke();
   for(let i=0;i<4;i++){
    let px=105+27*i,dy=15-i*5;
    for(let a of [-1,1]){
     c.beginPath();c.moveTo(...antler(px,dy));
     c.quadraticCurveTo(...antler(px+10,dy+a*24),...antler(px+23,dy+a*(i===0?49:37)));
     c.quadraticCurveTo(...antler(px+31,dy+a*18),...antler(px,dy));c.fill();
    }
   }
   pip(cx+s*256,128,11);
  }
 }
});
denUniform.enameled.value.wrapS=T.RepeatWrapping;
denUniform.enameled.value.anisotropy=onCPU?1:8;
{
 const w=new HomeKit(),lathe=(t,k,profile,n=240)=>w.coat(t,k).turn(profile,n);
 lathe(0x251d19,Hm.velvet,[[0,deskHeight],[48.6,deskHeight],[51.1,deskHeight+.025],[51.3,-11.71],[51.33,-11.51],[48.,-11.45],[0,-11.46]],120);
 lathe(0x805235,Hm.burl,[
 [0,-11.61],[50.76,-11.61],[52.84,-11.59],[53.36,-11.535],[53.51,-11.403],[53.51,-11.21],
 [53.50,-11.08],[53.46,-10.997],[53.19,-10.89],[53.19,-10.82],
 [55.11,-10.676],[55.51,-10.572],[55.94,-10.39],[56.226,-10.12],[56.395,-9.786],
 [56.441,-9.494],[56.406,-9.219],[56.294,-8.964],[56.041,-8.668],[55.81,-8.55],
 [55.764,-8.499],[55.664,-8.44],[55.661,-8.273],[55.47,-8.2],[55.08,-8.17],[54.99,-7.998],
 [54.897,-7.72],[54.59,-7.57],[54.34,-7.49],[54.174,-7.427],[53.975,-7.217],
 [53.78,-6.952],[53.59,-6.637],[53.466,-6.307],[53.395,-5.96],[53.349,-5.57],
 [53.327,-5.218],[53.354,-4.772],[53.439,-4.419],[53.617,-4.061],[53.838,-3.759],
 [53.996,-3.585],[54.137,-3.48],[54.164,-3.366],[54.155,-3.253],[54.04,-3.049],
 [53.758,-2.945],[53.599,-2.889],[53.571,-2.754],[53.672,-2.661],[53.671,-2.273],
 [53.593,-2.102],[53.34,-1.982],[52.04,-1.973],[51.645,-1.867],[51.599,-1.688],
 [51.23,-1.481],[51.051,-.801],[50.966,-.696],[0,-.696]
 ]);
 lathe(0xb0783b,Hm.bronze,[[53.43,-2.546],[53.622,-2.522],[53.85,-2.408],[53.882,-2.283],[53.823,-2.038],
 [53.535,-1.843],[52.992,-1.709],[52.755,-1.462],[52.712,-1.204],[52.771,-.789],[52.85,-.633],
 [52.85,-.484],[52.714,-.334],[52.518,-.321],[52.446,-.398],[52.103,-1.476],[51.592,-1.811],[51.66,-2.29]]);
 lathe(0x322622,Hm.iron,[[51.868,-1.527],[52.099,-1.141],[52.352,-.341],[52.422,-.191],[52.334,-.132],[52.164,-.128],[51.965,-.826],[51.81,-1.39]]);
 // 包覆玻璃的内封口。边沿的雪略高于压圈，桌面机位也能看到材料切换。
 lathe(0x879db9,Hm.wool,[[0,-.69],[51.384,-.69],[51.446,-.215],[51.41,-.081],[51.161,-.056],[50.28,-.051],[0,-.056]],168);
 lathe(0xd5ab6b,Hm.bronze,[[54.722,-8.14],[55.085,-8.134],[55.185,-8.033],[55.18,-7.874],[55.06,-7.778],[54.67,-7.779]],208);
 for(let [r,y,d,c] of [[53.51,-11.212,.039],[56.43,-9.412,.052],[55.70,-8.357,.05],[54.17,-7.483,.056],[53.82,-6.728,.083],[53.718,-4.11,.076],[54.13,-3.294,.068],[53.645,-2.783,.057],[52.778,-1.119,.053]]){
   w.coat(c||0xce9352,Hm.bronze).ring(0,y,0,r,d,pi/2,0,0,208);
 }
 w.coat(0x39231d,Hm.enamel).surface(256,12,(u,v)=>{
   let a=tau*u,r=53.783-v*.041-.085*S(v*pi);
   return [r*S(a),-6.78+v*2.71,r*C(a),.76+.24*S(pi*v),8*u+.5625,.026+v*.958];
 },false,true);
 w.finish(baseGroup,'球座 · 斑纹胡桃木与卷边黄铜');
}
