#!/usr/bin/env python3
"""Encode and verify the two optical Suzu V7 deliverables and decoded audit sheets.

Only accepts a full 600 x camera-pair receipt from capture_gate2b.mjs.
This script neither retargets nor edits any render frame. It never reads a raw BVH.
"""
import argparse,csv,hashlib,json,struct,subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1920,1080
VIDS={'front':'motion_final_1080p.mp4','multi':'dance_multiangle_1080p.mp4'}
VIEWS=('front_0','left_45','left_90','back_180')
CROP=((slice(0,540),slice(0,960)),(slice(0,540),slice(960,1920)),(slice(540,1080),slice(0,960)),(slice(540,1080),slice(960,1920)))
HDN='dance_highlight_10fps.mp4'
SHEET='dance_40_frames.jpg'

def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write_json(p,data):
    temp=p.with_suffix('.part.json');temp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n');temp.replace(p)
def protect(ok,m):
    if not ok:raise ValueError(m)
def timing(fr,expected=600,fps=30):
    step=30000//fps
    protect(len(fr)==expected,f'expected {expected} decoded PTS, got {len(fr)}')
    protect(all(int(f['best_effort_timestamp'])==i*step for i,f in enumerate(fr)),f'continuous {fps}Hz presentation lattice failed')
    duration=[f.get('duration',f.get('pkt_duration')) for f in fr]
    protect(all(d is None or int(d)==step for d in duration),f'frame duration not 1/{fps}')
def frameplan(): return [1+(2*j*599+39)//(2*39) for j in range(40)]
def highexcerpt(): return list(range(382,434,3))
def frame_mad(a,b):return float(np.abs(a.astype(np.int16)-b.astype(np.int16)).mean())
def view_matching(a,b):
    w=(a[::2,::2].astype(np.int16)+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2]+2)//4
    d=np.abs(w-b)
    if a.shape==(1080,1920):
        d[:72,:215]=0 # caption is the only grid-only overlay in this cell
        d[-2:,:]=d[:,-2:]=0 # fixed one-pixel quadrant separators
    return float(d.mean())
def q(a):
    return dict(zip(('min','p05','p50','p95','max'),map(float,np.percentile(a,[0,5,50,95,100]))))
def faststart(p):
    atoms=[];at=0
    with open(p,'rb') as f:
        while at<p.stat().st_size:
            f.seek(at); buf=f.read(16);protect(len(buf)>=8,'bad mp4 atom')
            size,tag=struct.unpack('>I4s',buf[:8])
            if size==1:size=struct.unpack('>Q',buf[8:16])[0]
            elif size==0:size=p.stat().st_size-at
            protect(size>=8,'bad mp4 atom size')
            atoms.append(tag);at+=size
    protect(at==p.stat().st_size and b'moov' in atoms and b'mdat' in atoms and atoms.index(b'moov')<atoms.index(b'mdat'),'not a complete faststart mp4')
    return [a.decode('ascii') for a in atoms]
def ffprobe(p,frame=False):
    cmd=['ffprobe','-v','error','-print_format','json','-show_format','-show_streams']
    if frame:cmd += ['-show_frames','-show_entries','stream:format:frame=best_effort_timestamp,duration,pkt_duration']
    return json.loads(sp.check_output(cmd+[str(p)]))
def media_probe(p,frames=600,fps=30):
    m=ffprobe(p,True);s,=m['streams']
    checks={'codec_name':'h264','codec_type':'video','profile':'High','width':W,'height':H,'pix_fmt':'yuv420p','avg_frame_rate':f'{fps}/1',
      'r_frame_rate':f'{fps}/1','color_space':'bt709','color_range':'tv','color_primaries':'bt709','color_transfer':'bt709',
      'time_base':'1/30000','start_pts':0,'duration_ts':frames*(30000//fps)}
    if s.get('has_b_frames') is not None:protect(s['has_b_frames']>=0,'invalid bframes')
    for k,v in checks.items():protect(s.get(k)==v,f'{p.name} unexpected {k}: {s.get(k)} required {v}')
    protect(int(s['nb_frames'])==frames,f'{p.name} wrong count')
    timing(m['frames'],frames,fps)
    return {'file':p.name,'bytes':p.stat().st_size,'sha256':sha(p),'top_level_atoms':faststart(p),
        'duration_seconds':frames/fps,'continuous_exact_pts_at_fps':fps,'number_of_presented_images':frames,**checks}
def bound_capture(opts):
    p=opts.capture/'capture_manifest.json'
    m=json.loads(p.read_text()); items=m['frames']
    protect(not m['nonfinal_scout'] and len(items)==600 and m['fps']==30 and m['asset']['sha256']==opts.glb_sha,'wrong official capture')
    protect(m['role_canvas_px']==[1920,1080] and m['raw_optical_frame_counts']=={'front':600,'multi':600},'not 1200 direct rasters')
    protect(m['lighting']['all_same_orthographic_projection'] and m['lighting']['view_sequence']==['front','left45','left90','back'],'not locked optics')
    protect([r['frame1'] for r in items]==list(range(1,601)),'capture not continuous')
    protect(all(r['source_frame0']==5520+4*j and r['time_fraction']==[j,30] and abs(r['actual_seek_time']-j/30)<1e-8 for j,r in enumerate(items)),'corrupt raw chronology')
    protect(len({r['actual_bones_and_morph_digest'] for r in items})==600,'repeated evaluated pose')
    poses=np.array([r['witness_bone_positions_blender_m']['C_Hips'] for r in items])
    protect(np.max(np.abs(np.ptp(poses,axis=0)-[.98287487,.62072825,.24108112]))<.001,'wrong body motion after portable render')
    qs={n:[] for n in VIDS}
    for x in items:
        for k in VIDS:
            node=x['files'][k]; f=opts.capture/node['file']
            protect(f==opts.capture/'frames'/f'{k}_f{x["frame1"]:04d}.png' and f.is_file(),'missing optic')
            protector=(f.stat().st_size==node['bytes'] and sha(f)==node['sha256'])
            protect(protector,'raw raster hash mismatch: '+str(f))
            qs[k].append(node['sha256'])
    for k in VIDS:
        protect(len(set(qs[k]))==600,'identical raw captured image(s) '+k)
        b=m['empty_studio'][k];protect(sha(opts.capture/b['file'])==b['sha256'],'wrong empty studio reference')
    protect(items[404]['witness_face_weights']['Fcl_EYE_Joy_L']>.999,'lost R30.5 native wink')
    m['verification_summary']={'capture_manifest_sha256':sha(p),'play_frames':len(items),
       'raw_png_fully_rehashed':1200,'body_hip_spans_blender_xyz_m':np.ptp(poses,axis=0).tolist(),
       'face_F58_actual':items[57]['witness_face_weights'],'face_F405_actual':items[404]['witness_face_weights'],
       'view_order_statement':m['lighting']['grid_front']}
    return m
def codec_args(threads=3):
    return ['-c:v','libx264','-preset','fast','-crf','16','-threads',str(threads),'-profile:v','high',
            '-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
            '-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709:fullrange=off','-movflags','+faststart+write_colr','-video_track_timescale','30000','-an']
COLOR='scale=iw:ih:flags=accurate_rnd+full_chroma_int:in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
def encode_full(raster,opt,role):
    p=opt.media/VIDS[role]
    if p.exists():raise ValueError('refuse output override '+str(p))
    tmp=p.with_name(p.stem+'.part.mp4')
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror','-y','-filter_threads','2',
       '-framerate','30','-start_number','1','-i',str(raster/'frames'/f'{role}_f%04d.png'),'-frames:v','600','-fps_mode','passthrough',
       '-vf',COLOR,*codec_args(),str(tmp)]
    sp.run(cmd,check=True)
    media_probe(tmp);tmp.replace(p)
def read_exact(stream,n):
    b=stream.read(n)
    if not b:return None
    protect(len(b)==n,'truncated decoder buffer');return b
def y_decoder(p):
    return sp.Popen(['ffmpeg','-nostdin','-v','error','-xerror','-err_detect','explode','-threads','3','-i',str(p),
      '-map','0:v:0','-an','-vf','extractplanes=y','-pix_fmt','gray','-fps_mode','passthrough','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
def y_still(p):
    b=sp.check_output(['ffmpeg','-loglevel','error','-y','-i',str(p),'-vf',COLOR+',extractplanes=y','-f','rawvideo','pipe:1'])
    return np.frombuffer(b,dtype=np.uint8).reshape((H,W))
def bounds(a,b):
    # Determine silhouette versus the exact empty photo plate. Derived from
    # decoded Y, includes any visible stage shadow; labels subtract off.
    v=np.abs(a.astype(np.int16)-b.astype(np.int16))>18
    if v.shape==(540,960):
        v[:4,:]=v[-4:,:]=v[:,:4]=v[:,-4:]=False
        v[:64,:200]=False # static labels in the tiled record only
    yy,xx=np.nonzero(v)
    protect(len(xx)>800,'missing subject in optical view')
    return (int(xx.min()),int(yy.min()),int(a.shape[1]-1-xx.max()),int(a.shape[0]-1-yy.max()))
def decode_dual(opt):
    A=y_decoder(opt.media/VIDS['front']);B=y_decoder(opt.media/VIDS['multi'])
    studio={k:y_still(opt.capture/'frames'/f'{k}_f0000.png') for k in VIDS}
    prev=None; arr=[]
    try:
        for i in range(600):
            rows=[read_exact(p.stdout,W*H) for p in (A,B)]
            protect(all(r is not None for r in rows),'decoder ended early')
            f,g=[np.frombuffer(r,dtype=np.uint8).reshape((H,W)) for r in rows]
            u={'frame1':i+1,'clip_pts_30000':i*1000,'source_frame0':5520+4*i,'front':'','multi':'',**{v:'' for v in VIEWS}}
            u['front_to_synchronized_grid_top_left_mad']=view_matching(f,g[CROP[0]])
            # Negative control: wrong time from previous phase, not nearest pixel.
            u['prev_front_to_this_grid_mad']=None if prev is None else view_matching(prev[0],g[CROP[0]])
            u['smallest_silhouette_margin_front_px']=min(bounds(f,studio['front']))
            for n,ij in zip(VIEWS,CROP):u[f'smallest_silhouette_margin_{n}_cell_px']=min(bounds(g[ij],studio['multi'][ij]))
            if prev is not None:
                u['front']=frame_mad(f,prev[0]);u['multi']=frame_mad(g,prev[1])
                for n,ij in zip(VIEWS,CROP):u[n]=frame_mad(g[ij],prev[1][ij])
            arr.append(u);prev=(f,g)
        protect(not A.stdout.read(1)and not B.stdout.read(1),'decoded more than 600')
        protect(A.wait()==0 and B.wait()==0,'strict whole-file H264 decode failed')
    finally:
        for p in (A,B):
            p.stdout.close()
            if p.poll() is None:p.terminate();p.wait(timeout=10)
    v=list(VIDS)+list(VIEWS)
    for k in v:protect(all(x[k]>0 for x in arr[1:]),'identical decoded moving frames '+k)
    same=[r['front_to_synchronized_grid_top_left_mad']for r in arr[1:]]
    wrong=[r['prev_front_to_this_grid_mad']for r in arr[1:]]
    protect(max(same)<1.25,'front and grid time or optics do not match')
    protect(np.median(wrong)>np.median(same)*1.5,'chronology negative control failed')
    protect(min(r['smallest_silhouette_margin_front_px']for r in arr)>=10,'whole foreground touched video margin')
    for w in VIEWS:protect(min(r[f'smallest_silhouette_margin_{w}_cell_px']for r in arr)>4,'whole foreground touched quadrant edge: '+w)
    with (opt.audit/'dance_mad_all_600_frames.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(arr[0]));w.writeheader();w.writerows(arr)
    return {'strict_decoded_frames_per_video':len(arr),'adjacent_pairs':599,'luminance_code_max':255,
      'mad_full_timeline_i_minus_1_to_i':{k:q([x[k]for x in arr[1:]]) for k in v},
      'mad_all_30fps_transitions_within_F395_F420':{k:q([x[k]for x in arr[395:420]]) for k in v},
      'grid_front_same_time_luma_MAD':q(same),'grid_front_untimed_previous_luma_MAD_negative_control':q(wrong),
      'min_silhouette_margin_front_px':min(r['smallest_silhouette_margin_front_px']for r in arr),
      'min_silhouette_margin_by_grid_quadrant_px':{x:min(r[f'smallest_silhouette_margin_{x}_cell_px']for r in arr)for x in VIEWS}}
def selected_rgb(video,nums,size=(W,H)):
    w,h=size;n=w*h*3
    filters="select='"+'+'.join(f'eq(n,{i-1})' for i in nums)+"'"
    if size!=(W,H):filters+=f',scale={w}:{h}:flags=lanczos:in_color_matrix=bt709:out_range=pc'
    # ffmpeg's decoder, not the lossless source or flash photos.
    args=['ffmpeg','-v','error','-xerror','-threads','3','-i',str(video),'-vf',filters,'-fps_mode','passthrough',
          '-pix_fmt','rgb24','-f','rawvideo','pipe:1']
    p=sp.Popen(args,stdout=sp.PIPE)
    for _ in nums:
        buf=read_exact(p.stdout,n)
        protect(buf is not None,'sample extraction early EOF')
        yield Image.frombytes('RGB',(w,h),buf)
    protect(not p.stdout.read(1) and p.wait()==0,'sample extraction mismatch')
def font(sz):
    p='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    return ImageFont.truetype(p,sz) if Path(p).is_file() else ImageFont.load_default(size=sz)
def sheet40(opt):
    seq=frameplan()
    tile=(420,236); gap=14; pad=30; stride=(tile[0]+gap,tile[1]+40)
    page=Image.new('RGB',(2*pad+5*stride[0]-gap,134+8*stride[1]+10),'#f0e8f5');d=ImageDraw.Draw(page)
    d.text((pad,24),'SUZU V7  /  20 seconds in 40 actual decoded frames',fill='#352743',font=font(37))
    d.text((pad,79),'Gate 2B  •  1920×1080 / 30 fps  •  600 playback frames  •  46–66 s locked take',fill='#665478',font=font(23))
    for i,img in enumerate(selected_rgb(opt.media/VIDS['front'],seq,tile)):
        f=seq[i];x=pad+i%5*stride[0];y=128+i//5*stride[1]
        page.paste(img,(x,y));d.text((x+8,y+tile[1]+8),f'F{f:03d}   |   {(f-1)/30:06.3f}s',fill='#3d3050',font=font(20))
    p=opt.audit/SHEET;page.save(p,quality=94,subsampling=0)
    return {'samples':seq,'file':p.name,'sha256':sha(p),'size_px':list(page.size)}
def highlight(opt):
    seq=highexcerpt();p=opt.audit/HDN;tmp=p.with_name(p.stem+'.part.mp4')
    args=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror','-y','-filter_threads','2','-threads','3','-i',
      str(opt.media/VIDS['multi']),'-vf',"select='between(n,381,432)*not(mod(n-381,3))',setpts=N/(10*TB)",
      '-r','10','-fps_mode','cfr',*codec_args(2),str(tmp)]
    sp.run(args,check=True);sensor=media_probe(tmp,len(seq),10);tmp.replace(p);sensor['file']=p.name
    return {'source_presentation_frames_1_based':seq,'source_sample_step':3,'play_rate_is_same_timeline':True,**sensor}
def knee_sheet(opt):
    # Sample every actual decoded 30fps frame surrounding the required correction.
    nums=list(range(395,421)); tile=(416,234); gap=8; pad=24; stride=(tile[0]+gap,tile[1]+30)
    w=2*pad+5*stride[0]-gap;h=112+6*stride[1]+12
    page=Image.new('RGB',(w,h),'#f0e8f5');d=ImageDraw.Draw(page)
    d.text((pad,24),'SUZU V7  /  F395–F420  /  all 26 adjacent frames',fill='#352743',font=font(34))
    d.text((pad,72),'True optical four-camera video decode; 30 fps; no audio, pose interpolation or cut.',fill='#665478',font=font(18))
    for j,img in enumerate(selected_rgb(opt.media/VIDS['multi'],nums,(832,468))):
        f=nums[j];x=pad+j%5*stride[0];y=106+j//5*stride[1]
        page.paste(img.resize(tile,Image.Resampling.LANCZOS),(x,y))
        d.text((x+10,y+tile[1]+5),f'F{f:03d}  -  {(f-1)/30:.3f}s',fill='#3d3050',font=font(16))
    p=opt.audit/'dance_F395_F420_continuous.jpg';page.save(p,quality=94,subsampling=0)
    return {'all_native_playback_frames':nums,'file':p.name,'sha256':sha(p)}
def run(o):
    o.capture=o.capture.resolve();o.media=o.media.resolve();o.audit=o.audit.resolve()
    o.media.mkdir(parents=True,exist_ok=True);o.audit.mkdir(parents=True,exist_ok=True)
    m=bound_capture(o)
    print('VERIFIED ORIGIN',m['verification_summary']['capture_manifest_sha256'],flush=True)
    if not o.verify_only:
        with ThreadPoolExecutor(2) as p:
            jobs=[p.submit(encode_full,o.capture,o,k)for k in VIDS]
            for x in jobs:x.result()
    print('DELIVERY MEDIA WRITTEN; START EXACT DECODE',flush=True)
    movies={k:media_probe(o.media/v)for k,v in VIDS.items()}
    decoded=decode_dual(o);print('STRICT 600 x2 DECODES OK',flush=True)
    doc={'scope':'Suzu V7 Gate 2B optical dance QA','canonical_GLB_sha256':o.glb_sha,
        'source_playback_chronology':'source 5520..7916 stride4, total 20 s, endpoint 7920 not a video image',
        'origin':m['verification_summary'],'deliveries':movies,'pixel_QA':decoded,
        'portrait_F58_and_F405_face_weights_are_runtime_values':True,'source_motion_bvh_not_copied':True,
        'decoded_40_stills':sheet40(o),'decoded_all_26_knee_window':knee_sheet(o),'decoded_climax_10fps':highlight(o)}
    write_json(o.audit/'dance_delivery_qa.json',doc)
    print('FINAL GATE2B MEDIA + QA',json.dumps(movies),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--capture',type=Path,required=True);p.add_argument('--glb-sha',required=True);p.add_argument('--media',type=Path,required=True);p.add_argument('--audit',type=Path,required=True);p.add_argument('--verify-only',action='store_true')
    run(p.parse_args())
