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
base = 'The-Sea-Upstairs'
fps, width, height, frames = 30, 2160, 1080, 1800
sound = root/'session' if (root/'session'/'The-Sea-Upstairs.flac').is_file() else out
video = Path(sys.argv[1]).expanduser().resolve() if len(sys.argv)>1 else out/(base+'.mp4')
reference = sound/'The-Sea-Upstairs.flac'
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
for src in (sound/'stems').glob('*.flac'):
    shutil.copy2(src,media/src.name)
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
