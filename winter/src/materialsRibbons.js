// 带褶的绸带使用连续局部坐标，回环与垂带夹在同一只结扣里。
const braidFabric=new T.MeshLambertMaterial({side:T.DoubleSide});
braidFabric.onBeforeCompile=sh=>{
 sh.uniforms.thread=texset.snow_02_diff;
 sh.vertexShader="varying vec2 pleat;\n"+sh.vertexShader.replace("#include <begin_vertex>","#include <begin_vertex>\npleat=uv;");
 sh.fragmentShader="varying vec2 pleat;uniform sampler2D thread;\n"+sh.fragmentShader.replace("#include <opaque_fragment>",`
  vec3 N=normalize(normal);
  float v=pow(max(0.,1.-abs(N.z)),2.);
  float seam=1.-smoothstep(.027,.043,abs(abs(pleat.x-.5)-.43));
  outgoingLight=outgoingLight*(.48+texture2D(thread,pleat*.447).r)+vec3(.043,.003,.002)+vec3(.173,.07,.044)*v+vec3(.193,.121,.058)*seam;
  #include <opaque_fragment>
 `);
};
const bowDress=[-1,1].map(s=>[0,1].map(loop=>{
 let g=new T.PlaneGeometry(1,1,6,loop?16:9),p=g.attributes.position;
 for(let i=0;i<p.count;i++){
  let q=p.getY(i)+.5,u=p.getX(i),a=tau*q;
  if(loop){
   p.setXYZ(i,s*(.014+.099*(1-C(a))+.024*u*S(a)),.037*(1-C(a))+.082*u+.023*S(a),.074*S(a)-.068*u*C(a)+.008*S(9*u));
  }else{
   p.setXYZ(i,s*(.014+.082*q+.059*S(4*q)+.109*u),-.027-.281*q+.057*abs(u)*q**4,
    .018+.039*S(q*4.77+.57*u)+.017*S(u*6+q)+.012*u);
  }
 }
 g.computeVertexNormals();return g;
}));
function redSash(g,x,y,z,scale=1){
 for(let [k,pieces] of bowDress.entries())for(let geo of pieces)part(g,geo,k===0?0x961224:0xb62231,x,y,z,scale,scale,scale,0,0,.058,braidFabric);
 part(g,ceramic,0x892631,x,y,z,.058*scale,.069*scale,.078*scale,0,.17,.337,braidFabric);
}
