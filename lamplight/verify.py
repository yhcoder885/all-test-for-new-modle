"""Decode the deliverable and audit shot boundaries, frame cadence and stereo peaks."""
import json
from pathlib import Path
import subprocess as sp
import sys
from PIL import Image
import numpy as np
from timeline import mapping, LENGTH, SHOTS

source = Path(sys.argv[1])
report = source.with_suffix('.json')
contact = source.with_suffix('.jpg')
for name, _, length in SHOTS:
    selected = [p[name][0] for p in map(mapping, range(LENGTH)) if name in p]
    assert selected == list(range(length))
assert sum(len(mapping(f)) == 2 for f in range(LENGTH)) == 96
assert all(sum(x[1] for x in mapping(f).values()) == 256 for f in range(LENGTH))

meta = json.loads(sp.check_output(['ffprobe','-v','error','-show_entries',
    'stream=codec_name,avg_frame_rate,duration,nb_frames,width,height,sample_rate,channels,time_base,'
    'color_range,color_space,color_primaries,color_transfer',
    '-of','json',str(source)]))['streams']
v, a = meta
assert (v.get('color_range'),v.get('color_space'),v.get('color_primaries'),v.get('color_transfer')) == ('tv','bt709','bt709','bt709')
assert v['avg_frame_rate'] == '60/1'
assert (int(v['nb_frames']),v['width'],v['height']) == (2442,1920,804)
assert a['sample_rate'] == '48000' and a['channels'] == 2
assert max(abs(float(s['duration']) - LENGTH/60) for s in meta) < .001
pts = np.fromstring(sp.check_output(['ffprobe','-v','error','-select_streams','v:0',
    '-show_entries','packet=pts_time','-of','csv=p=0',str(source)]).decode(),sep='\n')
assert pts.size == LENGTH and max(abs(np.sort(pts) - np.arange(LENGTH)/60)) < 1e-6
thumbs = [23,95,198,352,465,549,597,677,752,812,903,944,964,989,1022,
          1083,1144,1167,1213,1265,1340,1355,1356,1421,1483,1541,1607,
          1674,1726,1755,1797,1849,1901,1974,2032,2076,2114,2163,2221,
          2266,2308,2349,2386,2418,2441]
sheet = Image.new('RGB',(5*326,9*137))
reader = sp.Popen(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(source),
        '-filter_threads','1','-vf','scale=384:160:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],
        stdout=sp.PIPE)
changes, local, y = [], [], []
for i in range(LENGTH):
    data = reader.stdout.read(384*160*3)
    rgb = np.frombuffer(data, 'uint8').reshape(160,384,3)
    if i in thumbs:
        n = thumbs.index(i)
        sheet.paste(Image.fromarray(rgb).resize((326,137)),(326*(n%5),137*(n//5)))
    current = rgb.astype('float32')
    y.append(float(current.mean()))
    if i:
        diff = np.abs(current-prev)
        changes.append(float(diff.mean()))
        local.append(float(diff.reshape(10,16,24,16,3).mean((1,3,4)).max()))
    prev = current
assert not reader.stdout.read() and reader.wait() == 0
sheet.save(contact, quality=94)
assert min(y) > 8
audio = sp.run(['ffmpeg','-hide_banner','-nostats','-xerror','-i',str(source),
        '-map','0:a','-af','ebur128=peak=true','-f','null','-'],stderr=sp.PIPE,check=True)
loudness = audio.stderr.decode().split('Summary:')[-1].split('[out#')[0].strip()
stats = {'streams':meta, 'repeated':np.where(np.array(changes)==0)[0].tolist(),
         'peak_delta_index':int(np.argmax(changes)+1),'max_delta':round(max(changes),3),
         'largest_local_changes':(np.argsort(local)[-8:]+1).tolist(),
         'max_brightness_step':round(float(max(abs(np.diff(y)))),2),
         'seams':{i:round(changes[i-1],3) for i in (942,966,990,1356,1734,1758,1782)},
         'audio':loudness}
print(json.dumps(stats,indent=2))
report.write_text(json.dumps(stats,indent=2))
assert not stats['repeated']
