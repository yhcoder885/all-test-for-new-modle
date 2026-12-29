"""Open the source package and a completed MP4 directly as a four-track MLT edit."""
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile
import xml.etree.ElementTree as et

here = Path(__file__).resolve().parent
root = here.parent
out = root/'out'
base = 'Lamplight-V6'
fps, width, height, frames = 60, 1920, 804, 2442
sound = root/'session' if (root/'session'/'Air.flac').is_file() else out
video = Path(sys.argv[1]).expanduser().resolve() if len(sys.argv)>1 else out/(base+'.mp4')
reference = sound/'Air.flac'
if not video.is_file() or not reference.is_file():
    raise SystemExit(f'需要成片 {video.name} 和总混 {reference.name}。参见工程说明。')
info = json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0',
    '-show_entries','stream=avg_frame_rate,nb_frames,width,height','-of','json',video]))['streams'][0]
if (info['width'],info['height'],info['avg_frame_rate'],int(info['nb_frames'])) != (width,height,f'{fps}/1',frames):
    raise SystemExit('画幅、帧率或长度与本片不符。')
out.mkdir(exist_ok=True)
dest = Path(tempfile.mkdtemp(prefix='editor-',dir=out))
media = dest/'media'
media.mkdir()
# Render linked gain once, preserving the room returns on their original buses.
import numpy as np
from scipy.io import wavfile
sys.path.insert(0,str(root))
import mix
names = ('bed','weather','steps','water')
tracks = [wavfile.read(sound/(k+'.wav'))[1] for k in names]
unmixed = sum(tracks)
dry = mix.band(unmixed,27,0).astype(float)
wet = mix.bus(unmixed).astype(float)
power = (dry*dry).sum(axis=1)
level = (dry*wet).sum(axis=1)/np.maximum(power,1e-30)
keep = np.flatnonzero(power>=1e-15)
gain = np.interp(np.arange(len(level)),keep,level[keep])[:,None]*10**(1.4/20)
def read(path):
    raw = sp.check_output(['ffmpeg','-nostdin','-v','error','-i',path,'-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,2).astype(float)
target = read(reference)
buses = [mix.band(x,27,0).astype(float)*gain for x in tracks]
error = target-sum(buses)
if np.max(np.abs(error)) > 2e-5:
    raise ValueError('分轨与无损总混版本不匹配')
buses[0] += error
for name,content in zip(names,buses):
    if np.max(abs(content)) >= 1:
        raise ValueError(f'分轨峰值过高 {name}')
    sp.run(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','2','-i','-',
            '-c:a','flac','-sample_fmt','s32','-bits_per_raw_sample','24','-compression_level','6',
            media/(name+'.flac')],input=(content+2**-24).astype('<f4').tobytes(),check=True)
if np.max(abs(target-sum(read(media/(k+'.flac')) for k in names))) > 1e-6:
    raise ValueError('分轨合计误差超出 24 位量化容差')
shutil.copy2(reference,media/'reference.flac')
for item in ['profile','Cues.csv']:
    shutil.copy2(here/item,dest/item)
try:
    movie = Path(os.path.relpath(video,dest)).as_posix()
except ValueError:
    movie = video.as_posix()
for mode in ('Edit','Reference'):
    xml = et.parse(here/(mode+'.mlt.in'))
    for p in xml.findall(".//chain/property[@name='resource']"):
        if p.text == 'media/clip.mp4':
            p.text = movie
        elif not (dest/p.text).is_file():
            raise FileNotFoundError(p.text)
    xml.write(dest/(mode+'.mlt'),encoding='utf-8',xml_declaration=True)
print(dest)
