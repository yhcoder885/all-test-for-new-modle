"""Render intervals of The Sea Upstairs as independently replaceable H.264 clips.

Run ./build once first. All boundaries are integer frames in a 30 Hz clock.
The runner supports resuming after interruption. Each clip owns the preceding
shutter history, so a restarted job does not hold a frame or reset the camera.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'out'
CLIPS = OUT / 'picture'
CUTS = (0, 60, 180, 300, 420, 540, 660, 738, 837, 951, 1053, 1164,
        1266, 1350, 1464, 1578, 1668, 1740, 1800)


def describe(clip):
    spec = sp.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-of', 'json',
                            '-show_entries', 'stream=width,height,nb_frames,r_frame_rate,pix_fmt',
                            clip])
    return json.loads(spec)['streams'][0]


def clip_name(lo):
    return f'p{lo:04d}'


def check(piece):
    lo, hi = piece
    file = CLIPS / (clip_name(lo) + '.mp4')
    if not file.is_file():
        return False
    try:
        x = describe(file)
    except (sp.CalledProcessError, IndexError, KeyError):
        return False
    return ((x['width'], x['height'], x['r_frame_rate'], x['pix_fmt']) ==
            (2160, 1080, '30/1', 'yuv420p') and x['nb_frames'] == str(hi-lo))


def notice(s):
    now = datetime.now(timezone.utc).isoformat(timespec='seconds')
    print(now, s, flush=True)


def expose(piece, force=False):
    if not force and check(piece):
        notice(f'Already present {piece}')
        return
    lo, hi = piece
    notice(f'Exposing [{lo}, {hi})')
    stem = clip_name(lo)
    env = dict(os.environ, WIDTH='2160', FPS='30')
    env.pop('DRAFT', None)
    with (CLIPS / (stem + '.log')).open('w') as log:
        sp.run(['./take', str(lo), str(hi), 'picture/' + stem], cwd=ROOT, env=env,
               stdout=log, stderr=sp.STDOUT, check=True)
    if not check(piece):
        raise RuntimeError(f'{stem}: incorrect clip length or format')
    notice(f'Completed {stem}')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--jobs', type=int, default=1)
    p.add_argument('--start', type=int, default=0, choices=CUTS[:-1])
    p.add_argument('--stop', type=int, default=1800, choices=CUTS[1:])
    p.add_argument('--force', action='store_true')
    p.add_argument('--check', action='store_true')
    a = p.parse_args()
    CLIPS.mkdir(parents=True, exist_ok=True)
    if a.stop <= a.start or a.jobs < 1:
        raise ValueError('invalid production range')
    pieces = [(u, v) for u, v in zip(CUTS, CUTS[1:]) if a.start <= u < a.stop]
    if a.check:
        missing = [g for g in pieces if not check(g)]
        if missing:
            raise SystemExit(f'Incomplete intervals {missing}')
        notice(f'{len(pieces)} verified clips')
        return
    # First clip of each stage generates shared caches in a clean worktree.
    # Write the tables before opening concurrent camera processes.
    if a.jobs > 1:
        for exterior, cache in ((False, 'light5.cache'), (True, 'dawn1.cache')):
            if (OUT/cache).exists():
                continue
            for piece in pieces.copy():
                if (piece[0] >= 1350) == exterior and (a.force or not check(piece)):
                    expose(piece, a.force)
                    pieces.remove(piece)
                    break
    with ThreadPoolExecutor(a.jobs) as pool:
        for _ in pool.map(lambda g: expose(g, a.force), pieces):
            pass


if __name__ == '__main__':
    main()

