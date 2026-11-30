"""Read unchanged audit PNGs; measure back-crown color and fine-scale residual."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

BOXES = {
    'back_crown': ('back_180.png', (275, 99, 338, 138)),
    'upper_back': ('back_180.png', (260, 147, 356, 192)),
    'back_mid': ('back_180.png', (257, 201, 366, 258)),
    'back_wave': ('back_180.png', (270, 268, 358, 313)),
    'front_crown': ('front_0.png', (277, 85, 329, 112)),
}

def file_sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def rgb_hex(x):
    return '#%02X%02X%02X' % tuple(np.rint(x).astype(int))

def stats(folder):
    m = json.loads((folder / 'render_manifest.json').read_text())
    entries = {}
    for name, (f, box) in BOXES.items():
        p = folder / f
        sh = file_sha(p)
        info = next(v for v in m['views'].values() if v['file'] == f)
        if info['sha256'] != sh:
            raise ValueError(f'Capture bytes do not match manifest: {f}')
        im = np.array(Image.open(p))
        if im.shape != (1040, 608, 4):
            raise ValueError(f'Fixed crop requires the published 608×1040 RGBA: {f}')
        x0, y0, x1, y1 = box
        original = im[y0:y1, x0:x1]
        alpha = original[:, :, 3] >= 250
        pix = original[alpha, :3]
        y = original[:, :, :3] @ [.2126, .7152, .0722]
        high = np.abs(y - np.median(np.lib.stride_tricks.sliding_window_view(
            np.pad(y, 1, 'edge'), (3, 3)), axis=(-1, -2)))
        entries[name] = {
            'source': f, 'sha256': sh, 'box_xyxy_exclusive': box,
            'alpha_ge_250_pixels': len(pix),
            'channelwise_srgb_p10_p50_p90': [rgb_hex(v) for v in np.percentile(pix, [10, 50, 90], axis=0)],
            'rgb_all_channels_ge_250_pixels': int(np.all(pix >= 250, axis=1).sum()),
            'luma_abs_3x3_median_residue_p50_p90_p99': np.percentile(high[alpha], [50, 90, 99]).round(3).tolist(),
        }
    return {
        'blend_sha256': m['input_blend_sha256'], 'engine': m['engine'],
        'samples': m['samples_requested'], 'tested_input_only_no_filter_write': True,
        'render_preset': '608x1040, locked fixed neutral studio; original alpha>=250',
        'interpretation': 'Luma finite pixel residual includes true feature boundaries; clustered interior grain is evaluated separately through actual PNGs.',
        'regions': entries,
    }

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('renders',type=Path)
    p.add_argument('--out',type=Path,required=True)
    q = p.parse_args()
    g = stats(q.renders)
    q.out.write_text(json.dumps(g, indent=2, ensure_ascii=False) + '\n')

if __name__ == '__main__':
    main()
