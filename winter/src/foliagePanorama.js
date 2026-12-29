// 球面贴面正对亮窗时，低分辨率也能辨出三维山墙、门窗、钟楼和旁边的雪松。
// 先用实际的朝向、间距和窗洞将街景展开，再用挂件位置近似校正反射视差。
// 树灯的亮斑另从每颗挂球附近八盏实际树灯方向求和，随视线在球面上移动。
function glazePanorama(){
  return canvas(1024,512,(c,w,h)=>{
    const sky=c.createLinearGradient(0,0,0,h);
    for(let [at,color] of [[0,"#27334e"],[.21,"#536984"],[.36,"#405676"],[.49,"#718aa3"],
      [.51,"#73839a"],[.57,"#7a8da6"],[.705,"#b7c1cf"],[.82,"#8d9eb7"],[1,"#293449"]])
      sky.addColorStop(at,color);
    c.fillStyle=sky;c.fillRect(0,0,w,h);
    const center=p=>w*(.5+Math.atan2(p.x,p.z)/tau);
    const y=(elevation,r)=>h*(.5-Math.atan2(elevation-2.13,r)/pi);
    const layers=[];
    const asUV=p=>[center(p),y(p.y,Math.hypot(p.x,p.z))];
    function apply(uvs,ink,stroke=0){
      const midpoint=uvs[0][0];
      let repeat=0;
      for(let uv of uvs){
        uv[0]-=w*Math.round((uv[0]-midpoint)/w);
        if(uv[0]<2)repeat=w;
        if(uv[0]>w-2)repeat=-w;
      }
      function trace(offset){
        c.beginPath();
        for(let i=0;i<uvs.length;i++)c[i?"lineTo":"moveTo"](uvs[i][0]+offset,uvs[i][1]);
        if(stroke){
          c.strokeStyle=ink;c.lineWidth=stroke;c.stroke();
        }else{
          c.closePath();c.fillStyle=ink;c.fill();
        }
      }
      trace(0);if(repeat)trace(repeat);
    }
    const path=(points,color,stroke=0)=>apply(points.map(asUV),color,stroke);
    const arc=(x,y,r,color)=>{
      c.beginPath();c.fillStyle=color;c.arc(x,y,r,0,tau);c.fill();
    };
    // 阴影不画整圈。短促的积雪反光只在向街心伸出的厅、灯位、路沿下方。
    for(let [x,z] of [[8,-9],[7.6,10.9],[-8.1,10.9],[-7.32,6.28],[14,-2],[-8.2,25.7]]){
      const r=Math.hypot(x,z);
      halo(c,center({x,z}),y(.01,r*.61),41,"rgba(238,163,92,.49)");
    }
    for(let {g,w:width,h:height,name} of townHouses){
      const p=g.position,base=g.rotation.y;
      for(let side=0;side<4;side++){
        const a=base+side*pi*.5,s=S(a),t=C(a);
        const gable=side%2===0,d=gable?2.8:width*.5,half=gable?width*.5:2.8;
        const face=-(p.x*s+p.z*t)-d;
        if(face<.026)continue;
        const at=(u,y,n=d)=>V(p.x+s*n+t*u,y,p.z+t*n-s*u);
        const r=Math.hypot(p.x+d*s,p.z+d*t);
        layers.push([r,()=>{
          const wall=[at(-half,0),at(-half,height)];
          if(gable)wall.push(at(0,height+.46*width));
          wall.push(at(half,height),at(half,0));
          path(wall,name?"#614338":((side===3||side===0)?"#352c2a":"#2a2827"));
          path([at(-half,.22),at(0,.24),at(half,.22)],"#514d4a",3.);
          path([at(-half,height),at(0,height),at(half,height)],"#201b17",2.4);
          path([at(-half,2.91),at(0,2.91),at(half,2.91)],"#201b19",1.86);
          for(let u of [-half,-.77,.77,half])path([at(u,.38),at(u,height)],"#241b18",1.37);
          const ridge=height+.46*width;
          if(gable){
            path([at(-half-.35,height-.12),at(0,ridge+.19),at(half+.35,height-.12)],"#11131d",5.41);
            path([at(-half-.35,height-.01),at(0,ridge+.26),at(half+.35,height-.01)],"#bfccdf",2.71);
          }else{
            path([at(-3.07,height),at(-3.07,ridge+.27,0),at(3.07,ridge+.27,0),at(3.07,height)],"#788fa9");
            path([at(-3.07,height),at(0,height),at(3.07,height)],"#c5d4e4",2.52);
          }
          if(!side){
            path([at(-.58,.18),at(-.58,2.36),at(.58,2.36),at(.58,.18)],"#17221d");
            path([at(-.55,2.05),at(.55,2.05)],"#92613f",1.33);
            if(name){
              path([at(-half+.11,2.88),at(half-.11,2.88),at(half-.11,2.31,d+.96),at(-half+.11,2.31,d+.96)],"#89232c");
              path([at(-half+.11,2.31,d+.96),at(0,2.31,d+.96),at(half-.11,2.31,d+.96)],"#daa954",1.42);
            }
          }
          for(let pc of windows3D){
            const v=pc.center,dx=v.x-p.x,dz=v.z-p.z;
            if(pc.normal.x*s+pc.normal.z*t<.989||abs(dx*s+dz*t-d)>.135)continue;
            const u=dx*t-dz*s;
            if(abs(u)>half+.16)continue;
            const hw=pc.width*.478,ym=v.y-pc.height*.48,yp=v.y+pc.height*.48;
            const lt=at(u-hw,yp),rt=at(u+hw,yp),lb=at(u-hw,ym),rb=at(u+hw,ym);
            const tint=pc.heat>.8?"#ffd782":"#ad7249";
            path([lb,lt,rt,rb],tint);
            path([lb,lt,rt,rb,lb],"#271510",1.25);
            path([at(u,yp),at(u,ym)],"#492918",1.013);
            path([at(u-hw,v.y+.18),at(u+hw,v.y+.18)],"#72371d",.83);
            path([lb,rb],"#afb8c4",1.22);
            const [x,yy]=asUV(v);
            halo(c,x,yy,clamp(158/r,4,28),"rgba(255,163,56,.412)");
          }
        }]);
      }
    }
    layers.push([11.4,()=>{
      const r=12.04,x=center({x:8,z:-9}),l=33;
      c.fillStyle="#302b32";c.fillRect(x-l,y(11.4,r),l*2,y(0,r)-y(11.4,r));
      for(let i=0;i<2;i++){
        const cx=x+l*(i-.5);
        arc(cx,y(8.7,r),10.3,"#a7764c");arc(cx,y(8.7,r),8.25,"#edbb63");
        apply([[cx-4,y(8.7,r)-6],[cx,y(8.7,r)],[cx+3,y(8.7,r)-7]],"#542e16",1.65);
      }
      apply([[x-l-3,y(11.4,r)],[x,y(15,r)],[x+l+3,y(11.4,r)]],"#112136");
      for(let v of [2.6,7.4,10.1,11.4])
        apply([[x-l,y(v,r)],[x,y(v,r)],[x+l,y(v,r)]],"#9093a4",1.48);
    }]);
    // 街道近旁树木的遮挡也从各棵树实际枝轴取样。
    for(let tr of closeForest){
      const r=Math.hypot(tr.x,tr.z);
      if(r<1||r>14||tr.h<2)continue;
      layers.push([r,()=>{
        path([V(tr.x,0,tr.z),V(tr.x,tr.h,tr.z)],"#322924",2.98);
        for(let br of tr.branches){
          const end=br.prototype.socket.clone().applyMatrix4(br.matrix);
          const t=clamp(25.*br.span/r,.571,7.063);
          path([V().setFromMatrixPosition(br.matrix),br.mid,end],"#10201f",t);
          if(br.prototype.loaded)path([br.mid,end],"#a0abbb",.23*t);
        }
      }]);
    }
    for(let p of emitters){
      const x=center(p),r=Math.hypot(p.x,p.z);
      if(r<2||r>29)continue;
      layers.push([r,()=>{
        const yy=y(p.y,r);
        c.fillStyle='#2d2423';
        if(p.y>3.18&&p.y<4.17)c.fillRect(x-.7,yy,1.4,y(0,r)-yy);
        halo(c,x,yy,min(17.,127./r),"#ff9d2e");
        arc(x,yy,1.8,"#fff4c9");
      }]);
    }
    layers.sort((a,b)=>b[0]-a[0]);
    for(let [,paint] of layers)paint();
  });
}
