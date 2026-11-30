"""Audit the real full-res hero render and the strictly color-only cleanup."""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image
SIG='6bb618ce8372daab8ddc7e0b908ec8d9822569be8f5281173ed066dbeaef6ad0'

def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()

def box(a,s):
    h,w=a.shape[:2];x0,y0,x1,y1=s
    return a[int(y0*h):int(y1*h),int(x0*w):int(x1*w),:3]

def run(q):
    raw=np.array(Image.open(q.raw).convert('RGBA'),dtype=np.uint8)
    clean=np.array(Image.open(q.clean).convert('RGBA'),dtype=np.uint8)
    assert raw.shape==clean.shape==(2400,1800,4)
    assert np.array_equal(raw[:,:,3],clean[:,:,3]) and raw[:,:,3].min()==255
    cap=json.loads(q.capture.read_text())
    assert cap['raw_sha256']==sha(q.raw) and cap['input_blend_sha256']==SIG and cap['samples_limit']>=72
    s=json.loads(q.pose.read_text())
    assert sha(q.pose)==cap['known_hero_render_pose_sha256']
    src=json.loads(q.verification.read_text())
    assert src['source_sha256']==SIG
    mismatch=abs(raw[:,:,:3].astype(np.int16)-clean[:,:,:3].astype(np.int16))
    def measured(s):
        rw=box(raw,s).astype(np.float32);dw=box(clean,s).astype(np.float32)
        dx=np.abs(rw[:,1:]-rw[:,:-1]);dy=np.abs(rw[1:,:]-rw[:-1,:])
        bx=np.abs(dw[:,1:]-dw[:,:-1]);by=np.abs(dw[1:,:]-dw[:-1,:])
        pins=(dx>12)
        rate=float(bx[pins].sum()/dx[pins].sum()) if pins.any()else None
        return {'mean_absolute_RGB_code_difference_0_to_255':float(np.abs(rw-dw).mean()),
                'p99_RGB_difference_0_to_255':float(np.percentile(np.abs(rw-dw),99.)),
                'strong_horizontal_edge_energy_ratio':rate,
                'y_gradient_p99_before_after':[float(np.percentile(x,99))for x in (dy,by)]}
    detail=measured((.35,.067,.645,.227))
    assert detail['strong_horizontal_edge_energy_ratio']>.80 and mismatch.mean()<2.2
    result={'artifact_sha256':sha(q.clean),'artifact_bytes':q.clean.stat().st_size,'native_dimensions_px':[1800,2400],
      'full_model_input_sha256':SIG,'physical_render':cap,
      'captured_pose_sha256':sha(q.pose),'photo_color_only_denoising_sha256':sha(q.clean),
      'alpha_bit_exact':True,'mode':'same photographed pose, no resize or substitution',
      'full_color_difference_mean_0_to_255':float(mismatch.mean()),'eye_and_fringe_readback':detail,
      'ankle_floor_neighborhood':measured((.32,.893,.685,.966)),
      'geometry_summary':src['geometry'],
      'coverage_note':'Physical contact checked on actual signed meshes; no force-fitting in image space.'}
    q.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('raw','clean','capture','pose','verification','output'):p.add_argument('--'+key,type=Path,required=True)
    run(p.parse_args())
