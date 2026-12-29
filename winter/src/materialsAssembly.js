// 整列车以恒曲率运动。把相对位置不变的车体合批到以机车方位为旋角的坐标系。
// 轮组用另一批矩阵，每帧按实际滚动相位更新，活塞、乘客和连杆各自保留运动。
const vehicleAnchor=group(train),vehicleGroups=new Map(),wheelPasses=[];
const rollerFrame=new T.Matrix4(),rollerZ=new T.Matrix4();
function poolVehicle(owner,geo,material,items){
 const link=owner.userData.linkage?owner:null,roll=!!link||wheelsets.includes(owner);
 const i=cars.indexOf(roll?owner.parent:owner);
 if(i===-1||!roll&&material!==enginePaint&&material!==carriagePanel&&material!==carriageGlass&&material!==saloonLights&&material!==capPaint&&material!==stockPlate)return false;
 const key=[roll?1:0,geo.id,material.id].join("_");
 let record=vehicleGroups.get(key);
 if(!record)vehicleGroups.set(key,record={parts:[],geo,material,roll});
 const yaw=-.195*i;
 let transform=new T.Matrix4().makeRotationY(yaw);
 transform.setPosition(33*S(yaw),0,33*C(yaw));
 if(roll&&!link)transform.multiply(new T.Matrix4().makeTranslation(owner.position.x,.82,owner.position.z));
 record.parts.push({transform,items,link});
 return true;
}
function fuseRollingParts(){
 for(let {parts,geo,material,roll} of vehicleGroups.values()){
  const m=new T.InstancedMesh(geo,material,parts.reduce((n,r)=>n+r.items.length,0));
  let j=0;
  for(let {transform,items,link} of parts){
   const basis=link?rollerZ.multiplyMatrices(transform,link.matrix):transform;
   for(let [mat,col] of items){
    m.setMatrixAt(j,rollerFrame.multiplyMatrices(basis,mat));
    m.setColorAt(j++,col);
   }
  }
  vehicleAnchor.add(m);
  prepareRunningStock(m,vehicleAnchor,geo);
  // 轮箍是轴对称回转面。外轮廓固定在有顶点恰好接触轨顶的相位，钢面斑驳仍按轮角滚动。
  // 辐条、曲柄销和配重直接随整轴转动。
  if((!roll||geo===tyre)&&j>6)runningBays(m,geo);
  if(roll&&geo!==tyre){
   m.instanceMatrix.setUsage(T.DynamicDrawUsage);
   if(!m.boundingSphere)m.computeBoundingSphere();
   m.boundingSphere.radius+=.532;
   wheelPasses.push({m,parts});
  }
 }
 vehicleGroups.clear();
}
function turnAssemblies(a,phase){
 vehicleAnchor.rotation.y=a;
 rollingPhase.value.set(C(phase),S(phase));
 rollerZ.makeRotationZ(phase);
 const tmp=rollerFrame;
 for(let {m,parts} of wheelPasses){
  let j=0;
  for(let {transform,items,link} of parts){
   let basis=tmp.multiplyMatrices(transform,link?link.matrix:rollerZ);
   for(let [mat] of items){
    m.setMatrixAt(j++,temp.matrix.multiplyMatrices(basis,mat));
   }
  }
  m.instanceMatrix.needsUpdate=true;
 }
}
