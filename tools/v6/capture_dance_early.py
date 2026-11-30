#!/usr/bin/env python3
"""Read an already-captured continuous native window while the formal reel continues."""
import argparse
import json
import tempfile
import time
from pathlib import Path

from capture_dance_media import (atomic_json,check,check_raw,FONT_LATIN,joint_match,labels_filter,run,sha,strict_file)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('raw','source-glb','source-blend','native-witness','out'):
        p.add_argument('--'+k,required=True,type=Path)
    p.add_argument('--frame-range',required=True,help='inclusive 1-based Blender F, e.g. 165:195')
    p.add_argument('--view',choices=('multi','front'),default='multi')
    p.add_argument('--wait',type=int,default=240)
    args=p.parse_args()
    start,end=map(int,args.frame_range.split(':'))
    check(1<=start<end<=450 and end-start<100,'Use only a short contiguous native-window excerpt.')
    check('early' in args.out.name.lower() and args.out.suffix=='.mp4'
          and '/previews/v6_gate4/' not in args.out.resolve().as_posix(),'Early excerpt needs its own explicitly early path/name.')
    check(not args.out.exists(),'Refusing to overwrite old excerpt.')
    wanted=range(start-1,end)
    idx=[args.raw/'ready_samples'/f'{k:04d}.json' for k in wanted]
    deadline=time.monotonic()+args.wait
    while not all(p.is_file() for p in idx):
        if time.monotonic()>deadline:raise TimeoutError('Early window not completely rendered.')
        time.sleep(.30)
    sh=sha(args.source_glb)
    m=[json.loads(p.read_text()) for p in idx]
    check(all(x['source_glb_sha256']==sh and x['frame']==k and x['native_blender_frame']==k+1
              and x['source_time_fps30']==[k,30] for x,k in zip(m,wanted)),'window does not refer to given real GLB frames')
    n=json.loads(args.native_witness.read_text())
    check(n['schema']=='suzu_v6_gate4a_blender_joint_witness_v1' and n['blend_sha256']==sha(args.source_blend),
          'native witness/source mismatch')
    match=joint_match(m,[n['samples'][k] for k in wanted])
    check(match['max_joint_error_mm']<.75 and match['max_morph_weight_error']<.0008,'early frames are not authentic G pose')
    for x,k in zip(m,wanted):
        r=check_raw(args.raw,x['files'][args.view])
        check(r.name==f'dance_{args.view}_{k:04d}.png','raw capture filenames not in native phase order')
    args.out.parent.mkdir(parents=True,exist_ok=True)
    filters=(labels_filter(FONT_LATIN) if args.view=='multi' else [])+[
        'scale=in_range=full:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int',
        'format=yuv420p','setsar=1','setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709']
    with tempfile.TemporaryDirectory(dir=args.out.parent,prefix='.early-') as tmp:
        temp=Path(tmp)/args.out.name
        run(['ffmpeg','-nostdin','-v','error','-xerror','-framerate','30','-start_number',str(start-1),
             '-i',str(args.raw/'frames'/f'dance_{args.view}_%04d.png'),'-frames:v',str(end-start+1),
             '-vf',','.join(filters),'-c:v','libx264','-threads','3','-profile:v','high','-preset','fast',
             '-tune','animation','-crf','15','-pix_fmt','yuv420p',
             '-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-an','-movflags','+faststart',str(temp)])
        check(sha(args.source_glb)==sh,'source changed during early export')
        info=strict_file(temp,end-start+1)
        temp.replace(args.out)
    result={'schema':'suzu_v6_gate4a_contiguous_early_preview','not_final':True,'native_blender_frames_inclusive':[start,end],
            'true_glb_source_sha256':sh,'pose_readback':match,'video':info}
    atomic_json(args.out.with_suffix('.json'),result)
    print(args.out,info['sha256'],info['video_frames'],flush=True)

if __name__=='__main__':main()
