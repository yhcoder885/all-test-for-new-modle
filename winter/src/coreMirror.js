// 齐次裁剪，保留穿过近裁面的冰面或玻璃。沿法线同平面的窗共用一个反射通道。
// 倒影按原始相机投影取样，限制镜像相机视锥和视口后，不改变采样步长或抖动相位。
const pondOutline=[Array.from({length:48},(_,i)=>V(-17+8.031*C(tau*i/48),.035,6.031*S(tau*i/48)))];
function panesForMirror(src){
 const ret=[],N=src.normal,D=N.dot(src.center);
 for(let w of windows3D){
  let p=w.center;
  if(w.normal.dot(N)<.99999||abs(N.dot(p)-D)>.016)continue;
  if(!w.corners){
   let x=N.z*(w.width*.5+.019),z=-N.x*(w.width*.5+.019),y=w.height*.5+.019;
   w.corners=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>V(p.x+a*x,p.y+b*y,p.z+a*z));
  }
  ret.push(w.corners);
 }
 return ret;
}
function cropReflection(eye,rt,base,polygons,pad){
 let left=1,bottom=1,right=-1,top=-1;
 for(let shape of polygons){
  let points=shape.map(p=>new T.Vector4(p.x,p.y,p.z,1).applyMatrix4(base));
  // x/w、y/w 在 ±1 内且 w 为正。只在除 w 前插值。
  for(let side of [v=>v.w+v.x,v=>v.w-v.x,v=>v.w+v.y,v=>v.w-v.y,v=>v.w+v.z]){
   if(!points.length)break;
   let prev=points.at(-1),a=side(prev),out=[];
   for(let p of points){
    let b=side(p);
    if((a<0)!=(b<0))out.push(prev.clone().lerp(p,a/(a-b)));
    if(b>=0)out.push(p);a=b;prev=p;
   }
   points=out;
  }
  for(let v of points){
   if(v.w<1e-5)continue;
   let x=v.x/v.w,y=v.y/v.w;
   left=min(left,x);bottom=min(bottom,y);right=max(right,x);top=max(top,y);
  }
 }
 if(right<=left||top<=bottom)return false;
 const w=rt.width,h=rt.height;
 let x0=max(0,Math.floor(w*(.5+.5*left-pad))-2),x1=min(w,Math.ceil(w*(.5+.5*right+pad))+2);
 let y0=max(0,Math.floor(h*(.5+.5*bottom-pad))-2),y1=min(h,Math.ceil(h*(.5+.5*top+pad))+2);
 let dx=x1-x0,dy=y1-y0;
 if(dx<2||dy<2)return false;
 rt.scissor.set(x0,y0,dx,dy);
 rt.viewport.copy(rt.scissor);
 rt.scissorTest=true;
 const narrow=new T.Matrix4().set(w/dx,0,0,(w-x0-x1)/dx,0,h/dy,0,(h-y0-y1)/dy,0,0,1,0,0,0,0,1);
 eye.projectionMatrix.premultiply(narrow);
 eye.projectionMatrixInverse.copy(eye.projectionMatrix).invert();
 return true;
}
