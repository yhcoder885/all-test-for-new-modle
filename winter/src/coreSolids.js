// 同帧的低分辨率遮挡测试，不回读 WebGL，也不沿用上一个镜头的深度。
// 只用实墙、屋面等带实体厚度的不透明材料，投影一个内收的中面。
// 一个格子四个角全被单张板覆盖才记深度。Z 取板最远角，查询取包围球最近处，宁可多画。
const stoneScreens=(()=>{
 const W=112,H=68,depth=new Float32Array(W*H);
 const panels=[],X=new Float64Array(4),Y=new Float64Array(4);
 let matrix=null,near=0,fw=0,fh=0,limitX=0,limitY=0;
 const settings={active:true};
 function add(m,margin){
   const e=m.elements,u=[V(),V(),V()];
   for(let i=0;i<3;i++)u[i].setFromMatrixColumn(m,i);
   u.sort((a,b)=>b.lengthSq()-a.lengthSq());
   const a=u[0].length(),b=u[1].length();
   if(b<.61||a*b<2.52||Math.abs(u[0].dot(u[1]))>.0001*a*b)return;
   // 行走或绕行时，藏在边缘后的布料、树叶仍会动，边缘留出斜视安全量。
   u[0].multiplyScalar(.5-(margin+.019)/a);
   u[1].multiplyScalar(.5-(margin+.019)/b);
   const c=V(e[12],e[13],e[14]),p=[];
   for(let i=0;i<4;i++){
    const q=c.clone().addScaledVector(u[0],i===0||i===3?1:-1).addScaledVector(u[1],i<2?1:-1);
    p.push(q.x,q.y,q.z);
   }
   panels.push({s:new T.Sphere(c,.5*Math.sqrt(a*a+b*b)),p});
 }
 function paint(p){
   let m=matrix,left=W,right=0,bottom=H,top=0,far=0;
   for(let i=0;i<4;i++){
     let x=p[3*i],y=p[3*i+1],z=p[3*i+2];
     let w=m[3]*x+m[7]*y+m[11]*z+m[15];
     if(w<near||m[2]*x+m[6]*y+m[10]*z+m[14]+w<.0003)return;
     far=max(far,w);
     let u=X[i]=.5*W*(1+(m[0]*x+m[4]*y+m[8]*z+m[12])/w);
     let v=Y[i]=.5*H*(1+(m[1]*x+m[5]*y+m[9]*z+m[13])/w);
     left=min(left,u);right=max(right,u);bottom=min(bottom,v);top=max(top,v);
   }
   let y0=max(0,Math.ceil(bottom+.011)),end=min(H,Math.floor(top-.011));
   if(right-left<1.02||end<=y0)return;
   let sign=(X[1]-X[0])*(Y[3]-Y[0])>(X[3]-X[0])*(Y[1]-Y[0])?1:-1;
   for(let j=y0;j<end;j++){
     let lo=max(0,left),hi=min(W,right);
     for(let i=0;i<4;i++){
       let dx=sign*(X[(i+1)&3]-X[i]),dy=sign*(Y[(i+1)&3]-Y[i]);
       let g=dx*(j+(dx<0?1.018:-.018)-Y[i]);
       if(dy>1e-6)hi=min(hi,X[i]+g/dy-.018);
       else if(dy< -1e-6)lo=max(lo,X[i]+g/dy+.018);
       else if(g<.001){hi=-1;break}
     }
     const last=W*j+Math.floor(hi);
     for(let index=W*j+Math.ceil(lo);index<last;index++)depth[index]=min(depth[index],far+.024);
   }
 }
 function begin(eye,all){
   if(all||!settings.active){matrix=null;return}
   matrix=matCull.elements;
   near=max(.061,eye.near||0);
   depth.fill(1e6);
   const m=matrix;
   fw=Math.hypot(m[0],m[4],m[8]);fh=Math.hypot(m[1],m[5],m[9]);
   limitX=2/W;limitY=2/H;
   for(let i=0;i<panels.length;i++){
     const {s,p}=panels[i];if(viewCull.intersectsSphere(s))paint(p);
   }
 }
 function hidden(ball){
   if(!matrix||!settings.active)return false;
   let m=matrix,{x,y,z}=ball.center,r=ball.radius+.045;
   let w=m[3]*x+m[7]*y+m[11]*z+m[15],z0=w-r;
   if(z0<near)return false;
   let cx=(m[0]*x+m[4]*y+m[8]*z+m[12])/w;
   let cy=(m[1]*x+m[5]*y+m[9]*z+m[13])/w;
   // 投影包络基于齐次分子的行长，不要求中心投影，不会把裁剪过的窗反射误当成正视锥。
   let dx=(fw+abs(cx))*r/z0+.00008,dy=(fh+abs(cy))*r/z0+.00008;
   let x0=max(0,Math.floor((1+cx-dx)/limitX)),x1=min(W-1,Math.floor((1+cx+dx)/limitX));
   let y0=max(0,Math.floor((1+cy-dy)/limitY)),y1=min(H-1,Math.floor((1+cy+dy)/limitY));
   if(x0>x1||y0>y1||depth[y0*W+x0]>=z0||depth[y1*W+x1]>=z0)return false;
   for(let i=y0;i<=y1;i++){
     for(let j=i*W+x0,last=i*W+x1;j<=last;j++)if(depth[j]>=z0)return false;
   }
   return true;
 }
 return {add,begin,hidden,settings,panels,depth};
})();
function hiddenBySolid(s){return stoneScreens.hidden(s)}
