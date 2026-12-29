// 根肩从主干的木质沟槽分出，先抬高、转折，露出几段厚树皮，向外伏入积雪。
// 角度从表面朝上的点量，纹理缝放在背土侧。弧长和半径都参与展开，末梢缩细时木纹不会拉长。
function buttresses(buf,middle){
  function surface(path,radius,seed,steps,sides,tag){
    const rings=[],points=[],distance=[0];
    const basis=u=>{
      const at=path(u),axis=path(u+.001).sub(path(u-.001)).normalize();
      const across=V().crossVectors(up,axis).normalize(),face=V().crossVectors(axis,across);
      const r=radius(u);
      return {u,at,across,face,r};
    };
    const offset=({u,at,across,face,r},theta)=>{
      const grain=theta+.181*S(7*u+seed)+.06*C(13*u-seed);
      const groove=.072*S(5*grain+seed)+.05*C(3*theta+u*6)+.024*S(9*grain+.7*seed)+.026*S(16*u+2*theta);
      const w=r*(.982+groove);
      const width=1.067+.144*S(3.930*u+seed);
      const lift=1.052+.164*S(4.34*u+1.16-seed);
      return at.clone().addScaledVector(across,S(theta)*width*w).addScaledVector(face,C(theta)*lift*w);
    };
    const coords=(u,v)=>offset(basis(u),v);
    for(let j=0;j<=steps;j++){
      const u=j/steps,frame=basis(u);
      rings.push(frame);
      if(j)distance[j]=distance[j-1]+frame.at.distanceTo(rings[j-1].at);
      const ring=[];
      for(let i=0;i<=sides;i++)ring.push(offset(frame,tau*(i/sides-.5)));
      points.push(ring);
    }
    for(let j=0;j<=steps;j++){
      const {u,r}=rings[j],row=points[j];
      for(let i=0;i<=sides;i++){
        const theta=tau*(i/sides-.5);
        const az=row[i===sides?1:i+1].clone().sub(row[i===0?sides-1:i-1]);
        const dir=points[min(steps,j+1)][i].clone().sub(points[max(j-1,0)][i]);
        const n=dir.cross(az).normalize();
        const s=theta*r/.046+.197*seed;
        const t=distance[j]/.058+seed*.263;
        const shade=.673+.184*S(pi*u)+.057*S(theta*4+2*u);
        const k=buf.vert(row[i],n,s,t,tag,shade,u);
        if(i&&j)buf.quad(k-sides-2,k-1,k-sides-1,k);
      }
    }
    return coords;
  }
  // 粉雪压在根脊的向阳面，越靠近细根越薄。两个端面沿树皮退下，留下不连续的碎边。
  function ledge(sample,a,b,drift,seed){
    const steps=middle?4:14,cols=middle?3:8;
    const face=[];
    for(let j=0;j<=steps;j++){
      let u=j/steps;
      const jolt=.223*C(9*u+seed)+.079*S(13*u-1.8*seed);
      const width=.742+.133*C(9*u+2.31*seed)+.11*S(5.27*u+seed);
      const weight=pow(max(.0,S(pi*u)),.56);
      let row=[];
      for(let i=0;i<=cols;i++){
        const k=i/cols,v=2*k-1;
        const edge=pow(max(.0,S(pi*k)),.642);
        const t=mix(a,b,u)+(.011*C(15*k+u+seed)+.027*S(seed*2+6.23*k))*abs(v);
        const theta=drift+jolt+v*width*(.687+.311*weight);
        let p=sample(t,theta);
        let ridge=weight*edge;
        p.y+=ridge*(.00198+.00061*C(10*u+seed)+.00029*S(17*k-1.34*u*seed))-.00063;
        row.push(p);
      }
      face.push(row);
    }
    for(let j=0;j<=steps;j++)for(let i=0;i<=cols;i++){
      const dir=face[min(steps,j+1)][i].clone().sub(face[max(0,j-1)][i]);
      const side=face[j][min(cols,i+1)].clone().sub(face[j][max(0,i-1)]);
      const normal=dir.cross(side).normalize();
      const k=buf.vert(face[j][i],normal,j/steps,i/cols,3.15,.617+.234*S(pi*i/cols));
      if(i&&j)buf.quad(k-cols-2,k-1,k-cols-1,k);
    }
  }
  for(let i=0;i<7;i++){
    let t=tau*i/7+.092*S(3.14*i+.73)+.064*C(i*3.638);
    const axis=V(C(t),0,S(t)),side=V(-S(t),0,C(t));
    const seed=i*2.37+.314;
    const run=.0664+.0116*S(t*3+.17)+.0061*C(t*4.33);
    const arch=.0023+.00123*C(i*5.12+.19);
    const knee=.47+.116*S(i*8.28);
    const path=u=>{
      const knuckle=Math.exp(-((u-knee)**2)*27.7);
      const sway=.0079*S(i*3.12+.61+4.2*u)+.00356*C(10.21*u-1.317*seed);
      const p=axis.clone().multiplyScalar(.0087+run*(u+.019*S(9*u+seed)))
        .addScaledVector(side,sway*u);
      const drop=.0151*pow(max(.0,(u-.598)/.402),1.523);
      p.y=.0278*Math.exp(-6.947*u)+.005-.006*u+arch*knuckle+.00114*S(14.64*u-seed)-drop;
      return p;
    };
    const diam=1.+.117*S(seed);
    const radius=u=>diam*(.00128+.0117*pow(max(.0,1-u),1.17))*
      (.973+.066*S(19*u+t)+.147*Math.exp(-((u-knee)**2)*66));
    const sample=surface(path,radius,seed,middle?6:19,middle?8:19,4.13);
    if(middle){
      if(i!==4)ledge(sample,.303+.061*S(seed),.701+.091*C(seed),.191+.206*S(seed),seed);
      continue;
    }
    const sign=i%2?1:-1;
    // 侧根长短、方向互不相同，起点埋进母根，细端下潜到未融的硬土中。
    if(i!==2){
      const foot=.357+.073*S(seed);
      const start=path(foot),runoff=path(foot+.146).sub(start);
      const branch=u=>{
        const s=runoff.clone().multiplyScalar(.429+u*.332).addScaledVector(side,.021*sign+.009*C(seed)).normalize();
        const p=start.clone().addScaledVector(s,u*(.027+.007*S(seed)));
        p.y=start.y+(arch-.00013)*S(pi*u)+.00127*S(7*u-seed)*u-.0114*u-.0062*u**3;
        return p;
      };
      surface(branch,u=>.00441*(1.-.886*u),seed+.671,10,9,4.22);
    }
    if(i!==4)ledge(sample,.303+.061*S(seed),.701+.091*C(seed),.191+.206*S(seed),seed);
  }
}
