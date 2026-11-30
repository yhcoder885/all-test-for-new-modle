"""Read the actual fixed 250px plain portrait; quantify upper-lash continuity."""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image
from render_gate3_face import fixed_camera, FACE_PX

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def longest(a,target=True):
    best=cur=0
    for x in a:
        cur=cur+1 if bool(x)==target else 0
        best=max(best,cur)
    return best

def run(path,geom):
    d=json.loads((path/'face_render_manifest.json').read_text());g=json.loads(geom.read_text())
    if d['input_blend_sha256']!=g['source_blend_sha256']:raise ValueError('Input capture and geometry must be the same asset.')
    p=path/d['captures']['neutral_front']['filename']
    if sha(p)!=d['captures']['neutral_front']['sha256']:raise ValueError('PNG checksum error')
    im=np.array(Image.open(p)).astype(np.int16)
    assert (im.shape[1],im.shape[0])==FACE_PX and im.shape[2]==4
    c,_,pp=fixed_camera()
    results=[]
    # A consistent rendered color mask for actual dark warm-plum ink, not
    # purple iris fill or an alpha-less upper eyelid mesh.
    r=im[:,:,0];gr=im[:,:,1];bl=im[:,:,2];al=im[:,:,3]
    ink=(al>=240)&(r<=115)&(gr<=86)&(bl<=119)&(bl-r<=27)
    for b in g['neutral']['eye_aperture_bboxes_world_xyz_m']:
        r0=FACE_PX[0]/2-pp*b[0][1];r1=FACE_PX[0]/2-pp*b[0][0]
        width=r1-r0
        top=FACE_PX[1]/2-(b[2][1]-c)*pp
        # Outer 12% have deliberate lash wings and inner endpoints thinner;
        # count the uninterrupted main arch between them.
        x0=math.ceil(r0+width*.12);x1=math.floor(r1-width*.12)+1
        y0=math.ceil(top-6);y1=math.floor(top+10)+1
        crop=ink[y0:y1,x0:x1]
        seq=crop.any(axis=0)
        yy,xx=np.where(crop)
        results.append({'projected_skin_eyelid_aperture_uppermost_y_px':top,
          'measured_render_rect_xyxy': [x0,y0,x1,y1],
          'eyelash_dark_pixel_count':int(crop.sum()),
          'columns_with_warm_dark_lash':int(seq.sum()), 'total_central_arch_columns':len(seq),
          'max_uninterrupted_dark_arch_columns':longest(seq),
          'max_break_central_upper_lash_px':longest(seq,False),
          'actual_render_dark_arc_crest_y_px':int(y0+yy.min()) if len(yy)else None,
          'is_native_color_measurement_not_material_opacity_assumption':True})
    return {'input_blend_sha256':g['source_blend_sha256'],'actual_neutral_front_png_sha256':sha(p),
            'physical_non_warped_camera_sampling_px_per_m':pp,
            'dark_warm_plum_mask_rgba':'A≥240,R≤115,G≤86,B≤119,B−R≤27, central arch only.',
            'definition_y_relative_to_grid':'Head pane-local raw image, crown 95px/chin345px.',
            'by_eye_geometry_order_anatomical_left_then_right':results}

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--renders',type=Path,required=True)
    a.add_argument('--eye-geometry',type=Path,required=True);a.add_argument('--out',type=Path,required=True);x=a.parse_args()
    data=run(x.renders,x.eye_geometry);x.out.write_text(json.dumps(data,indent=2)+'\n')
    print('GATE3_LASH_PIXELS',data['input_blend_sha256'],[q for q in data['by_eye_geometry_order_anatomical_left_then_right']],flush=True)
if __name__=='__main__':main()
