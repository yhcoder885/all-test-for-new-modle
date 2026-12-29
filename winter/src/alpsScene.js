// 山体沿实测谷底的极坐标剖面构建，低谷在车站一侧。相邻分块在公共边使用相同的位置和法线。
// 实测海拔先转换到水晶球的微缩空间，不能直接把山谷米数当镇内步行距离。
const highlandStart=seed;
const mountainInfo=/* @INFO@ */;
const highEarth=(()=>{
 const {cols,rows,segments,inner,outer,texHeight,texWidth}=mountainInfo;
 const stride=cols/segments,da=tau/cols,dr=(outer-inner)/rows;
 const binary=s=>{
  if(Uint8Array.fromBase64)return Uint8Array.fromBase64(s);
  const d=atob(s),v=new Uint8Array(d.length);
  for(let i=0;i<v.length;i++)v[i]=d.charCodeAt(i);
  return v;
 };
 const elevation=new Uint16Array(binary('/* @SPINE@ */').buffer),safety=binary('/* @EYE@ */');
 const read=(x,y)=>elevation[clamp(y,0,rows)*cols+(x+cols)%cols]/2048-.5;
 function table(x,z,safe=false){
  const r=Math.hypot(x,z);
  if(r<inner-1||r>outer+(safe?6:0))return 0;
  const width=safe?cols/4:cols;
  const u=(Math.atan2(x,z)/tau+1)*width;
  const v=clamp((r-inner)/dr,.0,rows);
  let ix=Math.floor(u),iz=Math.floor(v);
  function row(j){
   const tex=safe?safety:elevation;
   j=j*width;
   return mix(tex[j+ix%width],tex[j+(ix+1)%width],u-ix);
  }
  let a=mix(row(iz),row(min(rows,iz+1)),v-iz);
  if(!safe)return a/2048-.5;
  return max(0,a*.1-2.4*max(0,r-outer))*smooth(r-inner+1);
 }
 function outsidePosition(p){
  const h=table(p.x,p.z,true);
  if(h<=0.)return p;
  let d=p.y-h;
  if(d<.971)p.y=h+.971*Math.pow(clamp((d+.971)/1.942),2.);
  return p;
 }
 const matt=new T.ShaderMaterial({
  uniforms:{aspectMap:pavements.mountainAspect,cliff:pavements.sedimentary,grain:pavements.minerals,
    snow:texset.snow_02_diff,wind:texset.snow_02_nor_gl,stage:sky.material.uniforms.skyTime},
  vertexShader:`
   varying vec3 WS,N;
   varying vec2 bed;
   void main(){WS=position;N=normal;bed=uv;gl_Position=projectionMatrix*viewMatrix*vec4(WS,1.);}
  `,
  fragmentShader:`/* @BED@ */`
 });
 const data=new Uint16Array(binary('/* @RANGE@ */').buffer);
 let cursor=0;
 const terrain=[];
 for(let sector=0;sector<segments;sector++){
   const n=data[cursor++],f=data[cursor++];
   const position=new Float32Array(n*3),normal=new Int16Array(n*3),uv=new Float32Array(n*2);
   for(let i=0;i<n;i++){
    let id=data[cursor++],x=stride*sector+(id&255),y=id>>8;
    let a=da*(x%cols),s=S(a),c=C(a),r=inner+dr*y;
    let left=read(x-1,y),right=read(x+1,y),near=read(x,y-1),far=read(x,y+1);
    let a0=(left-right)/(2.*r*da),a1=(near-far)/((y===0||y===rows?1.:2.)*dr);
    let scale=32766./Math.sqrt(1.+a0*a0+a1*a1);
    position[3*i]=s*r;position[3*i+1]=read(x,y);position[3*i+2]=c*r;
    normal[3*i]=(c*a0+s*a1)*scale;normal[3*i+1]=scale;normal[3*i+2]=(c*a1-s*a0)*scale;
    uv[2*i]=(2*x+.5)/texWidth;uv[2*i+1]=(2*y+.5)/texHeight;
   }
   const geo=new T.BufferGeometry();
   geo.setAttribute('position',new T.BufferAttribute(position,3));
   geo.setAttribute('normal',new T.BufferAttribute(normal,3,true));
   geo.setAttribute('uv',new T.BufferAttribute(uv,2));
   geo.setIndex(new T.BufferAttribute(data.slice(cursor,cursor+3*f),1));cursor+=3*f;
   geo.computeBoundingBox();geo.computeBoundingSphere();
   let patch=mesh(world,geo,matt);
   patch.renderOrder=51;patch.name='谷脊 '+sector;
   terrain.push(patch);
 }
 if(cursor!==data.length)throw Error('山脊索引不完整');
 return {height:table,safe:outsidePosition,terrain};
})();
seed=highlandStart;
