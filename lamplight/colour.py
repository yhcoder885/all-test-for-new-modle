"""Copy the compressed streams and explicitly signal legal-range BT.709.

Both MP4 colour information and the H.264 sequence headers need all four
fields. Some versions of FFmpeg pass just the matrix through a scale filter.
"""
from pathlib import Path
import json
import os
import subprocess as sp
import sys
import tempfile


def describe(path):
    fields = ('codec_name', 'width', 'height', 'nb_frames', 'time_base',
              'duration', 'start_time', 'channels', 'sample_rate')
    tags = ('color_range', 'color_space', 'color_primaries', 'color_transfer')
    data = json.loads(sp.check_output([
        'ffprobe', '-v', 'error', '-show_entries', 'stream='+','.join(fields+tags),
        '-of', 'json', path]))
    video, audio = data['streams']
    return [[s.get(k) for k in fields] for s in (video, audio)], tuple(video.get(k) for k in tags)


def signal(source, target):
    source, target = Path(source), Path(target)
    before, _ = describe(source)
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        new = Path(folder)/'film.mp4'
        sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-i',source,
                '-map','0','-c','copy',
                '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
                '-color_primaries','1','-color_trc','1','-colorspace','1',
                '-movflags','+faststart+write_colr','-video_track_timescale','15360',new],check=True)
        after, tags = describe(new)
        if before != after or tags != ('tv','bt709','bt709','bt709'):
            raise ValueError(f'Unexpected stream layout or display metadata for {source}: {after}, {tags}')
        os.replace(new,target)
    print('BT.709',target,flush=True)


if __name__ == '__main__':
    for filename in sys.argv[1:]:
        signal(filename,filename)
