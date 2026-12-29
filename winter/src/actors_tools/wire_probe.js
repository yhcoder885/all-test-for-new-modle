t=34;
frame(V(5,17,8),V(5,16,-4),59);
cam.updateProjectionMatrix();cam.updateMatrixWorld();
skyPass(t);flyTeam(t);
const geom=towLines.coil.geometry;
const encode=array=>Buffer.from(array.buffer).toString('base64');
const maps=Object.fromEntries(Object.entries(geom.attributes).map(([key,obj])=>[key,[obj.itemSize,encode(obj.array)]]));
const snapshots=[10,18,31,55].map(distance=>{
 const point=(x,y,z)=>V(x,y,z).applyMatrix4(sleigh.matrixWorld);
 frame(point(5.6,.147*distance,distance),point(5.6,.235,0),54);
 cam.updateProjectionMatrix();cam.updateMatrixWorld();
 let modelView=new T.Matrix4().multiplyMatrices(cam.matrixWorldInverse,sleigh.matrixWorld);
 let normals=new T.Matrix3().getNormalMatrix(modelView);
 return [modelView.toArray(),cam.projectionMatrix.toArray(),normals.toArray()];
});
console.log(JSON.stringify({maps,index:encode(geom.index.array),snapshots}));
