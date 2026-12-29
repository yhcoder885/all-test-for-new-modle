"""Full decoder pass, presentation timestamp audit and contact sheets.
Run on the final MP4s, with no dependence on the renderer or cached pictures.
"""
import argparse
import csv
from fractions import Fraction
from pathlib import Path
import hashlib
import json
import re
import subprocess as sp

from PIL import Image
import numpy as np
from master import video, web, CAP
from shoot import OUT, CUTS, notice

FRAMES = 1800
RATE = 30
SHEET = [0,15,24,49,75,127,164,235,286,366,402,461,
         512,565,605,664,737,738,808,850,889,907,945,997,
         1026,1062,1115,1158,1196,1224,1262,1317,1349,1350,1364,1395,
         1428,1463,1504,1566,1601,1616,1648,1668,1705,1737,1744,1799]
W,H = 416,208
EDITS = (738,1350)


def tracks(path):
    meta = json.loads(sp.check_output([
        'ffprobe','-v','error','-show_entries',
        'stream=codec_name,avg_frame_rate,duration,nb_frames,width,height,sample_rate,channels,time_base,'
        'pix_fmt,color_space,color_transfer,color_primaries,start_time',
        '-of','json',path]))['streams']
    v,a = meta
    assert (v['width'],v['height'],v['avg_frame_rate'],v['pix_fmt']) == (2160,1080,'30/1','yuv420p')
    assert v['color_space'] == v['color_transfer'] == v['color_primaries'] == 'bt709'
    assert v['codec_name'] == 'h264' and a['codec_name'] == 'aac'
    assert v['nb_frames'] == '1800' and a['sample_rate'] == '48000' and a['channels'] == 2
    for track in meta:
        assert abs(float(track['duration'])-60) <= .0001 and abs(float(track['start_time'])) < .0001
    pts = sp.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','packet=pts','-of','csv=p=0',path])
    numbers = np.fromstring(pts.decode(),dtype=np.int64,sep='\n')
    time = Fraction(v['time_base'])
    assert np.array_equal(np.sort(numbers)*time.numerator*RATE, np.arange(FRAMES)*time.denominator)
    with path.open('rb') as stream:
        header = stream.read(96)
        assert b'moov' in header and b'mdat' not in header
        stream.seek(0)
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    return meta,digest


def sound(path):
    r = sp.run(['ffmpeg','-hide_banner','-nostats','-xerror','-i',path,
                '-map','0:a:0','-af','ebur128=peak=true','-f','null','-'],
               stderr=sp.PIPE,check=True).stderr.decode().split('Summary:')[-1]
    metrics = {k:float(re.search(k+r':\s*(-?\d+\.?\d*)',r).group(1)) for k in ['I','LRA','Peak']}
    assert -21.5 <= metrics['I'] <= -14.0 and metrics['Peak'] < -.6
    return {'LUFS':metrics['I'], 'LRA_LU':metrics['LRA'], 'dBTP':metrics['Peak']}


def pixels(path):
    film = sp.Popen(['ffmpeg','-v','error','-xerror','-threads','2','-i',path,'-map','0:v:0',
                     '-filter_threads','1','-vf',f'scale={W}:{H}:flags=area',
                     '-pix_fmt','rgb24','-fps_mode','passthrough','-f','rawvideo','-'],stdout=sp.PIPE)
    deck = Image.new('RGB', ((W+2)*4-2,(H+2)*12-2), (12,12,12))
    levels, deltas, local = [], [], []
    with path.with_suffix('.csv').open('w') as file:
        rows = csv.writer(file)
        rows.writerow(('frame','sec','mean_rgb','frame_delta','max_local_delta'))
        for i in range(FRAMES):
            buf = film.stdout.read(W*H*3)
            assert len(buf)==W*H*3, f'early end at {i}'
            pic = np.frombuffer(buf,np.uint8).reshape(H,W,3)
            if i in SHEET:
                k = SHEET.index(i)
                deck.paste(Image.fromarray(pic),((W+2)*(k%4),(H+2)*(k//4)))
            x = pic.astype(np.float32)
            levels.append(float(x.mean()))
            if i:
                delta = np.abs(x-previous)
                deltas.append(float(delta.mean()))
                local.append(float(delta.reshape(13,16,26,16,3).mean(axis=(1,3,4)).max()))
            previous = x
            rows.writerow((i,f'{i/RATE:.6f}',f'{levels[-1]:.3f}',
                           f'{deltas[-1]:.3f}' if i else '',f'{local[-1]:.3f}' if i else ''))
    assert not film.stdout.read() and film.wait() == 0
    deck.save(path.with_suffix('.jpg'), quality=95)
    repeats = np.flatnonzero(np.asarray(deltas) == 0)+1
    assert not len(repeats),f'Duplicate frame indices {repeats}'
    assert min(levels)>3 and max(levels)<251
    def ranks(items):
        return {int(i+1):round(items[i],3) for i in reversed(np.argsort(items)[-10:])}
    return dict(frame_count=FRAMES, exact_cadence=True, identical=[], mean_range=[min(levels),max(levels)],
                biggest_frame_changes=ranks(deltas), biggest_local_changes=ranks(local),
                segment_starts={i:round(deltas[i-1],3) for i in CUTS[1:-1]}, planned_edits=EDITS)


def session_info():
    """Audit the editable stems and the full-orientation camera movement."""
    mix = OUT/'mix.wav'
    if not mix.is_file() or not (OUT/'walk.csv').exists():
        return
    chart = np.genfromtxt(OUT/'walk.csv', delimiter=',',names=True)
    assert np.array_equal(chart['frame'],np.arange(FRAMES))
    cuts = np.flatnonzero(np.diff(chart['shot']))+1
    assert list(cuts)==list(EDITS)
    def read(source):
        audio = sp.check_output(['ffmpeg','-v','error','-xerror','-i',source,
                                 '-map','0:a','-f','f32le','-'])
        data = np.frombuffer(audio,'<f4')
        assert len(data)==2*48000*60 and np.isfinite(data).all()
        return data.astype('float64')
    files = sorted((OUT/'stems').glob('*.flac'))
    assert len(files)==4
    diff = -read(mix)
    for stem in files:
        diff += read(stem)
    residue = float(20*np.log10(max(1.e-12,np.max(np.abs(diff)))))
    assert residue < -108
    assert max(chart['rotation_deg_s']) < 80 and max(chart['translation_m_s']) < 2.8
    sections = []
    for scene in range(3):
        q = chart[chart['shot']==scene]
        xyz = np.stack([q[name] for name in ('x','y','z')],axis=1)
        length = np.sum(np.linalg.norm(np.diff(xyz,axis=0),axis=1))
        sections.append({'distance_m':float(length),
                         'top_speed_m_s':float(max(q['translation_m_s'])),
                         'top_rotation_deg_s':float(max(q['rotation_deg_s']))})
    summary = {'stems':len(files),'stem_sum_peak_error_dBFS':residue, 'moves':sections}
    (OUT/'session.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2),flush=True)


def audit(path):
    notice(f'Decoding {path.name}')
    meta,digest = tracks(path)
    report = dict(streams=meta,sha256=digest,size=path.stat().st_size,stereo=sound(path),**pixels(path))
    path.with_suffix('.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2),flush=True)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files',nargs='*',type=Path)
    files=parser.parse_args().files
    if not files:
        session_info()
        files=[video]
        if video.stat().st_size>CAP:
            assert web.stat().st_size<=CAP
            files.append(web)
    for path in files:
        audit(path)

