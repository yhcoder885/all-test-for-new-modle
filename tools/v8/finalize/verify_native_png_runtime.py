"""Recompute all 1542 actual native RGB16 fabric poses in the same JS runtime as browser; compare independent Blender .blend real positions AND normals."""
import argparse,os,json,subprocess,sys
from pathlib import Path
import numpy as np
from optimize_exact import checksum
D=Path(__file__).resolve().parent
def main():
 a=argparse.ArgumentParser();a.add_argument('directory',type=Path);a.add_argument('--report',type=Path,required=True);p=a.parse_args();v=p.directory;M=json.loads((v/'atlas.json').read_text());B=v/'textures.bin';X=np.load(v/'actually_cold_prenormal_source.npz');cold={k:X[k]for k in X.files};N=0;rep={};spec=['position','normal']
 with subprocess.Popen(['node',D/'native_witness_worker.mjs',v/'atlas.json',B],stdout=subprocess.PIPE)as s:
  for name,z in M['frames'].items():
   record={k:{u:{'bitwise_identical_components':0,'total_components':0,'max_component':0.,'max_vector':0.,'sum_squared':0.,'worst_frame1':None,'worst_vertex':None}for u in spec}for k in M['mesh']}
   for f in range(z['frames']):
    for k,raw in M['mesh'].items():
     n=raw['vertices'];assert n>0
     for tag,pr in zip(spec,'pn'):
      buf=s.stdout.read(12*n);assert len(buf)==12*n;got=np.frombuffer(buf,'<f4').reshape(-1,3);y=cold[pr+k][N];dif=(got.astype('f8')-y);vlen=np.linalg.norm(dif,axis=1);T=record[k][tag];T['bitwise_identical_components']+=int(np.sum(got.view('u4')==y.view('u4')));T['total_components']+=3*n;T['max_component']=max(T['max_component'],float(abs(dif).max()));T['sum_squared']+=float(np.sum(vlen**2));worst=int(np.argmax(vlen));dv=float(vlen[worst]);
      if dv>T['max_vector']:T.update(max_vector=dv,worst_frame1=f+1,worst_vertex=worst)
    N+=1
   for q in record.values():
    for T in q.values():T['rms_vector']=(T.pop('sum_squared')*3/T['total_components'])**.5
   rep[name]=record;print('COLD BLENDER P/N PARITY',name,z['frames'],[(k,round(t['position']['max_vector']*1e6,4),round(t['normal']['max_vector'],7))for k,t in record.items()],flush=True)
   p.report.write_text(json.dumps({'all_native_1542_checked':N==1542,'phase_count':N,'native_sha256':M['native_sha256'],'untouched_png_bitstream_sha256':checksum(B),'cold_blender_reference_sha256':checksum(v/'actually_cold_prenormal_source.npz'),'clip_phase_frame_coordinate_unit':'pre-Hips raw native meters; normals component vector','per_clip':rep},indent=2)+'\n')
  assert s.wait()==0 and N==1542
if __name__=='__main__':main()
