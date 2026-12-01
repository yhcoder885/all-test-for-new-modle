"""Full contiguous axial-radial seam scan after Blender's actual signed Armature and wardrobe shading geometry."""
import bpy,numpy as np,json,sys,argparse,ctypes,hashlib
from pathlib import Path
W='Step 2A continuous tailored waist facing'; J='Step 2A fitted short academy jacket';G='Step 2A fitted gilt jacket hem';H=J+' / navy hull';B='Step 2A inward tucked Oxford blouse'
HEM=[f'J_Sec_Hair{a}_{b:02}'for a in (1,2)for b in range(5,9)]
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def mat(m):return np.asarray(m,dtype='f8')
def read(x,m,dg):
 o=x.evaluated_get(dg);g=o.data;g.calc_loop_triangles();p=np.empty(len(g.vertices)*3,'f4');T=np.empty(len(g.loop_triangles)*3,'i4');g.vertices.foreach_get('co',p);g.loop_triangles.foreach_get('vertices',T);x=m@mat(o.matrix_world);return (p.reshape(-1,3).astype('f8')@x[:3,:3].T+x[:3,3])[T.reshape(-1,3)]
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--sha',required=True);p.add_argument('--report',required=True,type=Path);p.add_argument('--lib',required=True,type=Path);p.add_argument('--probes',type=int,default=360);p.add_argument('--frame',nargs='*',type=int);p.add_argument('--clips',nargs='*');p.add_argument('--op-only',action='store_true',help='contain true outer jacket + blouse only, do not allow narrow trim/ink to hide a gap');q=p.parse_args(sys.argv[sys.argv.index('--')+1:]);assert sha(bpy.data.filepath)==q.sha
 A=q.probes;lib=ctypes.CDLL(str(q.lib.resolve()));arg=np.ctypeslib.ndpointer(dtype='f8',flags='C_CONTIGUOUS');fn=lib.waist;fn.argtypes=[arg,ctypes.c_int,arg,ctypes.c_int,arg,ctypes.c_int,ctypes.c_double,ctypes.c_double,ctypes.c_double,arg];fn.restype=ctypes.c_int
 s=bpy.context.scene;r=s.objects['Armature'];rest=mat(r.data.bones['J_Bip_C_Hips'].matrix_local);groups=json.loads(s['suzu_v8_multiclip_clock']);choices=[g for g in groups if (not q.clips or g['id']in q.clips)];allr={};tabs={};worst=[]
 for a in choices:
  phases=[f for f in range(a['first'],a['endpoint']+1)if not q.frame or f in q.frame];log=[]
  for f in phases:
   s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();R=r.evaluated_get(dg);M=mat(R.matrix_world)@mat(R.pose.bones['J_Bip_C_Hips'].matrix)@np.linalg.inv(rest);I=np.linalg.inv(M)
   X=read(s.objects[W],I,dg);Y=np.ascontiguousarray(np.concatenate([read(s.objects[k],I,dg)for k in ([J,B]if q.op_only else [J,B,G,H])],axis=0));c=np.mean(X.reshape(-1,3),axis=0);t=np.empty((A,5),'f8');res=fn(X,len(X),Y,len(Y),c,A,.015,.18,.03,t)
   assert res==0,(f, res)
   amax=np.degrees(max(2*np.arccos(min(1,abs(float(R.pose.bones[b].matrix_basis.to_quaternion().normalized().w)))) for b in HEM));gap=np.maximum(t[:,0],0);phi=int(np.argmax(gap));F=f-a['first']+1;fr={'phase':F,'scene_frame':f,'max_neutral_basis_angle_degrees':float(amax),'max_bare_waist_gap_mm':1000*float(gap[phi]),'open_radial_planes_over_0p05mm':int((gap>.00005).sum()),'min_axial_jacket_facing_overlap_mm':1000*float(t[:,2].min()),'max_gap_azimuth_degrees':360*phi/A,'waist_facing_top_height_m':[float(t[:,3].min()),float(t[:,3].max())]};log.append(fr);worst.append((fr['max_bare_waist_gap_mm'],a['id'],fr));
   if F in (25,26)or q.frame:tabs[str(f)]=t.tolist()
  if log:allr[a['id']]=log;print('TRUE RADIAL JACKET WAIST',a['id'],len(log),'max gap',max(x['max_bare_waist_gap_mm']for x in log),'min overlap',min(x['min_axial_jacket_facing_overlap_mm']for x in log),'angle',max(x['max_neutral_basis_angle_degrees'] for x in log),flush=True)
 out={'source_sha256':q.sha,'number_pose_samples':sum(len(x) for x in allr.values()),'scope':'Actual preselected opaque torso triangles cut by angular radial planes in Hips relative world. Explicit waist facing, jacket, blouse (plus narrow trim and navy hull if flag not set). Neither arms, thighs, skin, high-waist skirt nor lighting can mask a hole. Continuous Z-segment union bottom-up from facing top to +30mm gap in [0.015,0.18]m radius. Angles sampled at equal steps. Physical visual A/B checked independently.','probes_per_pose':A,'phase1_ledger':allr,'worst_openings':[{**r,'id':k}for _,k,r in sorted(worst,key=lambda x:-x[0])[:25]],'explicit_phase_rays':tabs,'core_only_no_hem_rim_mask':q.op_only};q.report.write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
