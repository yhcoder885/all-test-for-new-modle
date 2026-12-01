#!/usr/bin/env python3
"""Encode and audit the actual 360 native V7 optical images. Nothing is rescaled or generated here."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,struct
import numpy as np
from PIL import Image,ImageDraw

COUNT=360; W=1920;H=1080;FPS=30;L=W*H
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(p,d):
    s=p.with_suffix('.pending');s.write_text(json.dumps(d,indent=2)+'\n');s.replace(p)
def exact(stream,count):
    b=bytearray()
    while len(b)<count:
        a=stream.read(count-len(b))
        if not a:break
        b+=a
    return b

def source_check(a,manifest):
    rr=manifest['frames'];fst=manifest['basis']
    assert fst==a.expected_blend_sha and manifest['static_optic_hash']==a.expected_optic_sha
    assert manifest['original_3d_images_no_interpolation_no_resizing']
    assert manifest['local_only_zero_external_requests']
    assert manifest['pixels']==[W,H] and manifest['fps']==30
    assert manifest['render_count']==len(rr)==COUNT and manifest['fully_wrapped']
    assert [x['frame0'] for x in rr]==list(range(COUNT)) and len({r['sha256'] for r in rr})==COUNT
    for i,r in enumerate(rr):
        assert r['file']==f'frames/f{i:03}.png'
        assert r['yaw_blender_deg']==-i and r['time']==[i,30]
        x0,y0,x1,y1=r['projected_full_extent_xyxy_px']
        assert 21<=x0<x1<=W-21 and 21<=y0<y1<=H-21, (i,x0,y0,x1,y1)
        p=a.capture/r['file']
        with p.open('rb') as f:header=f.read(24)
        assert header[:8]==bytes.fromhex('89504e470d0a1a0a') and struct.unpack('>II',header[16:24])==(W,H)
        assert r['bytes']==p.stat().st_size and r['sha256']==sha(p),i
    assert not list((a.capture/'frames').glob('*.pending'))
    return rr

def encode(capture,out,crf):
    tmp=out.with_suffix('.pending.mp4')
    ff=['ffmpeg','-hide_banner','-v','error','-xerror','-y','-nostdin','-threads','2',
        '-framerate','30','-start_number','0','-i',str(capture/'frames/f%03d.png'),
        '-frames:v','360','-an','-filter_threads','1','-vf',
        'scale=iw:ih:out_color_matrix=bt709:out_range=tv,format=yuv420p',
        '-c:v','libx264','-profile:v','high','-level:v','4.2','-threads','2',
        '-preset','medium','-crf',str(crf),'-maxrate','6200k','-bufsize','12400k',
        '-g','90','-keyint_min','90','-sc_threshold','0','-video_track_timescale','90000',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
        '-movflags','+faststart', str(tmp)]
    subprocess.run(ff,check=True)
    tmp.replace(out)

def inspect(a,file):
    q=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-show_frames','-of','json',str(file)]))
    assert len(q['streams'])==1
    s=q['streams'][0]
    assert (s['codec_name'],s['width'],s['height'],s['pix_fmt'],s['r_frame_rate'],s['avg_frame_rate'],s['time_base'])==('h264',W,H,'yuv420p','30/1','30/1','1/90000')
    assert s['nb_frames']=='360' and s['duration_ts']==1080000 and float(s['duration'])==12.
    p=[f['best_effort_timestamp'] for f in q['frames']]
    assert p==list(range(0,1080000,3000))
    cmd=['ffmpeg','-v','error','-xerror','-threads','2','-i',str(file),'-map','0:v:0','-f','rawvideo','-pix_fmt','yuv420p','-']
    sim=subprocess.Popen(cmd,stdout=subprocess.PIPE)
    first=last=None;mad=[];hashes=set()
    for i in range(COUNT):
        b=exact(sim.stdout,L*3//2)
        if len(b)!=L*3//2:raise AssertionError('Premature exact frame decode at '+str(i))
        hashes.add(hashlib.sha256(b).hexdigest())
        v=np.frombuffer(b,dtype=np.uint8,count=L).astype(np.int16)
        if i==0:first=v
        if last is not None:mad.append(float(np.abs(v-last).mean()))
        last=v
    if sim.stdout.read(1) or sim.wait():raise RuntimeError('Extra decoded frame or decode error')
    med=float(np.median(mad)); seam=float(np.abs(last-first).mean())
    assert len(hashes)==COUNT,(len(hashes),COUNT)
    assert min(mad)>.012 and max(mad)<2.5*med and .40<seam/med<2.30, (min(mad),med,max(mad),seam)
    return {'profile':s['profile'],'codec':s['codec_name'],'native_px':[W,H],
      'origin_fps':FPS,'decoded_frames':360,'duration_seconds':12.0,'PTS_first_tick':p[0],
      'PTS_last_tick':p[-1], 'PTS_step_ticks':3000,'PTS_timescale':90000,'decode_errors':0,
      'decoded_frame_sha_unique':len(hashes),'luma_MAD_min_median_max':[min(mad),med,max(mad)],
      'seam_y_MAD_359_to_0':seam,'near_zero_duplicate_transitions':sum(m<.012 for m in mad),
      'seam_to_median_ratio':seam/med,'all_forward_luma_MAD':mad}

def board(c,output):
    frames=[0,30,60,90,120,150,180,210,240,270,300,330]
    w,h=480,270;im=Image.new('RGB',(w*4,(h+24)*3),'#f5effa');dr=ImageDraw.Draw(im)
    for i,n in enumerate(frames):
        img=Image.open(c/'frames'/f'f{n:03d}.png').convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
        x=(i%4)*w;y=(i//4)*(h+24);im.paste(img,(x,y));dr.text((x+12,y+h+3),f'{n:03d} degrees   {n/30:04.1f}s',fill='#645773')
    im.save(output,optimize=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--capture',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--expected-blend-sha',required=True)
    p.add_argument('--expected-optic-sha',required=True)
    a=p.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    manifest=a.capture/'turntable_capture.json';j=json.loads(manifest.read_text())
    rr=source_check(a,j)
    file=a.out/'turntable_final_1080p.mp4'
    tried=[]
    for c in (17,18,19,20):
        encode(a.capture,file,c)
        tried.append([c,file.stat().st_size])
        if file.stat().st_size<8_490_000:break
    if file.stat().st_size>=8_490_000:raise RuntimeError('Still too large for intact project video embedding')
    r=inspect(a,file)
    r.update(source_blend_sha256=j['basis'],source_optic_sha256=j['static_optic_hash'],
        original_capture_manifest_sha256=sha(manifest),png_shape_hashes_verified=360,frames_per_turn=360,
        angular_granularity_deg=1.0,first_camera_yaw=0,last_camera_yaw=-359,
        preserved_exact_locked_v7_pose=True,fit_px_min_max_x=[
            min(q['projected_full_extent_xyxy_px'][0]for q in rr),max(q['projected_full_extent_xyxy_px'][2]for q in rr)],
        fit_px_min_max_y=[
            min(q['projected_full_extent_xyxy_px'][1]for q in rr),max(q['projected_full_extent_xyxy_px'][3]for q in rr)],
        out_bytes=file.stat().st_size,file_sha256=sha(file),encoder_attempts_crf_length=tried)
    dump(a.out/'turntable_verified.json',r)
    board(a.capture,a.out/'turntable_12_true_angles.png')
    print(json.dumps({k:v for k,v in r.items()if k!='all_forward_luma_MAD'},indent=2),flush=True)
if __name__=='__main__':main()
