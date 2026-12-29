// 皮绳从握环经过每一头鹿的后导环和胸轭。所有支点都在对应的三维骨架上。
// 屏幕宽度不足一个像素时，按圆绳在像素内的覆盖长度计算透明度，避免星空中断续闪动。
function hitchLines(){
 const segments=18,sides=10,row=sides+1,count=(segments+1)*row*reins.length;
 const mesh=new T.BufferGeometry();
 const attr=(name,n)=>{
   const a=new T.BufferAttribute(new Float32Array(count*n),n);
   mesh.setAttribute(name,a.setUsage(T.DynamicDrawUsage));return a;
 };
 const center=attr('position',3),norm=attr('normal',3),tangent=attr('wire',3),uv=attr('uv',2);
 const ix=[];
 for(let [k,line] of reins.entries()){
   line.path=Array.from({length:segments+1},()=>V());
   for(let i=0;i<segments;i++)for(let j=0;j<sides;j++){
     const v=(k*(segments+1)+i)*row+j;
     ix.push(v,v+1,v+row,v+row,v+1,v+row+1);
   }
 }
 mesh.setIndex(ix);
 const height={value:1};
 const mat=new T.ShaderMaterial({
   uniforms:{halfViewport:height},transparent:true,depthWrite:false,
   vertexShader:`
   uniform float halfViewport;
   attribute vec3 wire;
   varying vec2 textureCoord,edge;
   varying vec3 shape;
   void main(){
     vec3 p=(modelViewMatrix*vec4(position,1.)).xyz;
     vec3 n=normalize(normalMatrix*normal);
     vec3 d=normalize(normalMatrix*wire);
     float ppm=halfViewport*projectionMatrix[1][1]/max(.087,-p.z);
     vec3 side=cross(p,d);
     side/=max(.0001,length(side));
     float radius=.0121*ppm;
     float wide=radius+.693;
     float slope=dot(n,side);
     edge=vec2(radius,wide*slope);
     textureCoord=uv;
     shape=normal;
     gl_Position=projectionMatrix*vec4(p+n*wide/ppm,1.);
   }`,
   fragmentShader:`
   varying vec2 textureCoord,edge;
   varying vec3 shape;
   void main(){
     float halfWidth=edge.x;
     float span=clamp(.5+halfWidth-abs(edge.y),0.,1.);
     float cover=min(span,2.*halfWidth);
     float along=textureCoord.x;
     float th=textureCoord.y*6.283185;
     float pitch=sin(th*3.-236.*along)+.47*sin(6.*th+363.*along);
     float weave=.43+.57*smoothstep(.241,1.45,halfWidth);
     float twist=1.-smoothstep(.003,.011,fwidth(along));
     if(cover<.008)discard;
     vec3 leather=mix(vec3(.085,.033,.013),vec3(.302,.108,.027),.5+.41*twist*pitch);
     float light=smoothstep(.024,.192,halfWidth)*(.52+.485*normalize(shape).y);
     vec3 dye=leather*(.337+.812*light*weave);
     dye+=vec3(.019,.014,.013)+vec3(.038,.047,.071)*pow(abs(edge.y)/max(.1,halfWidth+.693),4.);
     gl_FragColor=vec4(dye,cover);
     #include <tonemapping_fragment>
     #include <colorspace_fragment>
   }`
 });
 const coil=new T.Mesh(mesh,mat);
 coil.frustumCulled=false;sleigh.add(coil);
 const dir=V(),out=V(),top=V();
 const sn=[],cs=[];
 for(let i=0;i<=sides;i++){sn.push(S(tau*i/sides));cs.push(C(tau*i/sides));}
 function project(){
   coil.visible=sleigh.userData.near||team.some(q=>q.animal.userData.near)||reins.some(q=>q.links.some(link=>link.userData.near));
   if(!coil.visible)return;
   height.value=innerHeight*ratio*.5;
   let ptr=0;
   for(let {path} of reins){
     let distance=0;
     for(let i=0;i<=segments;i++){
       const p=path[i];
       if(i>0)distance+=p.distanceTo(path[i-1]);
       dir.copy(path[min(i+1,segments)]).sub(path[max(i-1,0)]).normalize();
       out.set(-dir.z,0,dir.x).normalize();top.copy(out).cross(dir);
       for(let j=0;j<=sides;j++){
         const s=sn[j],c=cs[j];
         center.setXYZ(ptr,p.x,p.y,p.z);tangent.setXYZ(ptr,dir.x,dir.y,dir.z);
         norm.setXYZ(ptr,c*top.x+s*out.x,c*top.y,c*top.z+s*out.z);
         uv.setXY(ptr,distance,j/sides);ptr++;
       }
     }
   }
   center.needsUpdate=norm.needsUpdate=tangent.needsUpdate=uv.needsUpdate=true;
 }
 return {project,coil};
}
const towLines=hitchLines();
function poseLines(t){
 const ctrlA=V(),ctrlB=V(),shift=V(),d=V();
 const attach=(index,x,y,z)=>{
    const a=team[index].animal;
    return V(x,y,z).applyQuaternion(a.quaternion).add(a.position);
 };
 const down=V(0,-1,0).applyQuaternion(sleigh.quaternion.clone().invert());
 for(let {i,s,links,path} of reins){
   const start=i?attach(i-1,.386,.04,.321*s):handle(s,t);
   const guide=attach(i,-.524,.063,.327*s);
   const end=attach(i,.386,.04,.321*s);
   ctrlA.set(.454,0,0);
   if(i)ctrlA.applyQuaternion(team[i-1].animal.quaternion);
   ctrlA.add(start);
   ctrlB.set(-.506,0,0).applyQuaternion(team[i].animal.quaternion).add(guide);
   const length=start.distanceTo(guide);
   const droop=(.101+.039*C(t*1.71+i))*(1.-.39*smooth((length-1.61)/.433));
   for(let j=0;j<=12;j++){
     const u=j/12,v=1.-u;
     path[j].copy(start).multiplyScalar(v*v*v).addScaledVector(ctrlA,3*u*v*v)
       .addScaledVector(ctrlB,3*u*u*v).addScaledVector(guide,u*u*u)
       .addScaledVector(down,droop*S(pi*u));
   }
   for(let j=1;j<=6;j++)path[12+j].copy(guide).lerp(end,j/6).addScaledVector(down,.018*S(pi*j/6));
   for(let [k,link] of links.entries()){
     const a=path[3*k],b=path[3*k+3];
     link.position.copy(a).lerp(b,.5);link.scale.y=a.distanceTo(b);
     link.quaternion.setFromUnitVectors(shift.set(0,1,0),d.copy(b).sub(a).normalize());
   }
 }
}
