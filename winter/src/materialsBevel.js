// 每个角的三个端点分别归一到三张相邻面。在顶点着色器里沿实际的米制倒角半径展开。
// 平面法向保持恒定，沿圆边插值。24 顶点取代了每个面各 16 顶点的连续网格。
function chamferGeometry(){
 const pos=[],n=[],idx=[];
 for(let k=0;k<8;k++)for(let a=0;a<3;a++)for(let j=0;j<3;j++){
  let sign=k>>j&1?1:-1;
  pos.push(sign*(a===j?.5:.485)); n.push(a===j?sign:0);
 }
 function triangle(i,j,k){
  const v=a=>V().fromArray(pos,a*3),g=v(i);
  if(v(j).sub(g).cross(v(k).sub(g)).dot(g)>0)idx.push(i,j,k);else idx.push(k,j,i);
 }
 function quad(i,j,k,l){triangle(i,j,k);triangle(i,k,l)}
 for(let k=0;k<8;k++)triangle(3*k,3*k+1,3*k+2);
 for(let a=0;a<3;a++){
  let b=(a+1)%3,d=(a+2)%3;
  for(let k=0;k<8;k++)if(!(k&(1<<a))){
   const j=k+(1<<a);
   quad(k*3+b,k*3+d,j*3+d,j*3+b);
  }
  for(let k of [0,1<<a])quad(3*k+a,3*(k+(1<<b))+a,3*(k+(1<<b)+(1<<d))+a,3*(k+(1<<d))+a);
 }
 const g=new T.BufferGeometry();
 g.setAttribute("position",new T.Float32BufferAttribute(pos,3));
 g.setAttribute("normal",new T.Float32BufferAttribute(n,3));
 g.setIndex(idx);
 return g;
}
