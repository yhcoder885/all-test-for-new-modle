#!/usr/bin/env python3
"""Suzu Gate 2 final or early exact-camera same-height contact sheet with unwarped details."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

from audit_board import (REF, REF_BOUNDS, bbox, canvas_plate, face_orig, font, grid_rows,
                         load_views, ref_isotropy, same_height_anchors, sha, single_line)

MAIN_ORDER=('ref_side','left','right','ref_front','front','ref_back','back')
WIP_ORDER=('ref_side','base_left','left')
FULL_CROP=(94,0,514,1040)
LOCKED_SHAPE=(608,1040)
DETAIL_ZOOM=2
DETAILS={
 'torso_skirt':('侧躯干／高腰／裙摆',(186,204,422,600)),
 'ankle_shoes':('脚踝／玛丽珍鞋',(186,821,422,1020)),
}
BASE_SHA='2187c1f32fadea9655a6faeebbac3d0a52d97560b727c4f5ef0f2a7c936f456d'
REF_SHA='9f8b782b728b797a7e1fc87ce7fe5e0dd1d0f2f0aec59f55427a65716114583e'
LABEL={
 'ref_side':'原画侧面 90°','left':'V6 左侧 90°','right':'V6 右侧 90°','ref_front':'原画正面',
 'front':'V6 正面 0°','ref_back':'原画背面','back':'V6 纯背面 180°','base_left':'Gate 1 锁定体型 · 左侧 90°'}
BACK='#131d2d';FONT='#ecf2ff';MUTED='#a8bad1';RULE='#67849d';BORDER='#4c647f'
def exact_crop(im, coords, full_body=False):
    x0,y0,x1,y1=coords
    if not (0<=x0<x1<=im.width and 0<=y0<y1<=im.height):
        raise ValueError('Crop exceeds actual source shape: '+str(coords))
    if full_body and im.mode=='RGBA':
        x,y,r,b=bbox(im)
        if not (x0 < x < r < x1 and y0 < y < b < y1):
            raise ValueError(f'Horizontal crop would touch/cut posed body: {coords} vs {x,y,r,b}')
    return im.crop(coords)

def write_atomic_png(canvas,p):
    q=p.with_suffix('.pending.png');canvas.save(q,optimize=True);q.replace(p)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--renders',type=Path,required=True)
    p.add_argument('--reference',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--baseline',type=Path)
    p.add_argument('--wip',action='store_true')
    p.add_argument('--allow-locked-gate1-baseline-smoke-test',action='store_true')
    a=p.parse_args()
    order=WIP_ORDER if a.wip else MAIN_ORDER
    for_load=['left'] if a.wip else ['left','right','front','back']
    actual,manifest,bboxes,mats,hm=load_views(a.renders,for_load)
    cand=manifest['input_blend_sha256']
    if cand==BASE_SHA and not a.allow_locked_gate1_baseline_smoke_test:
        raise ValueError('The approved Gate 1 source is not a Gate 2 candidate.')
    if any(im.size!=LOCKED_SHAPE for im in actual.values()):
        raise ValueError('This comparison uses exact 608×1040 camera PNGs, not screenshots or resizes.')
    if a.wip:
        if not a.baseline:raise ValueError('The WIP contains the approved Gate 1 left frame; pass --baseline.')
        base,baseline,*_=load_views(a.baseline,['left'])
        if baseline['input_blend_sha256']!=BASE_SHA:
            raise ValueError('Unapproved Gate1 visual baseline.')
        ca,ba=manifest['camera_contract'],baseline['camera_contract']
        if ca!=ba or base['left'].size!=LOCKED_SHAPE or manifest['studio']!=baseline['studio'] or manifest['engine']!=baseline['engine'] or manifest['samples_requested']!=baseline['samples_requested']:
            raise ValueError('The compared side images do not share the same camera and lighting preset.')
        actual['base_left']=base['left']
    lim=same_height_anchors(list(actual.values()))
    xx=ref_isotropy(REF_BOUNDS,lim)
    href=sha(a.reference)
    if href!=REF_SHA:raise ValueError('Reference must be the approved original four-view sheet.')
    ref=ImageOps.exif_transpose(Image.open(a.reference));ref.load()
    if ref.size!=(1376,768):raise ValueError('Reference plate dimensions do not match fixed anchors.')
    trans={}
    for k in order:
        if k in REF:
            actual[k],xoff=face_orig(ref,REF[k],LOCKED_SHAPE,xx[0],xx[2])
            trans[k]={'scale_x_y':xx[:2],'shift_x_y':[xoff,xx[2]],'shown_original_column':REF[k][:2]}
    m, gap, hd, title=22,18,111,42
    w=FULL_CROP[2]-FULL_CROP[0];h=LOCKED_SHAPE[1]
    width=2*m+len(order)*w+(len(order)-1)*gap
    top_end=hd+title+h
    dviews=('ref_side','base_left','left') if a.wip else ('ref_side','left','right')
    tile_w=2*(DETAILS['torso_skirt'][1][2]-DETAILS['torso_skirt'][1][0])
    group_w=len(dviews)*tile_w+(len(dviews)-1)*12
    if a.wip:
        scale=1
        tile_w=DETAILS['torso_skirt'][1][2]-DETAILS['torso_skirt'][1][0]
        group_w=len(dviews)*tile_w+(len(dviews)-1)*12
        x_center=(width-group_w)//2
        groups={'torso_skirt':(x_center,top_end+48), 'ankle_shoes':(x_center,top_end+48+66+396+32)}
    else:
        scale=DETAIL_ZOOM
        groups={'torso_skirt':(m,top_end+48),'ankle_shoes':(width-m-group_w,top_end+48)}
    height=max(groups[k][1]+66+(DETAILS[k][1][3]-DETAILS[k][1][1])*scale for k in groups)+58
    canvas=Image.new('RGB',(width,height),BACK);draw=ImageDraw.Draw(canvas)
    head='Gate 1 锁定体型 · 比例工具预验' if cand==BASE_SHA else ('V6 Gate 2 · 左侧先审' if a.wip else 'V6 Gate 2 · 身形 360° 同高实渲')
    draw.text((m,13),'星野铃   /   '+head,font=font(32),fill=FONT)
    single_line(draw,(m,66),'同一姿态 / 水平正交实渲 / 0–100% 为发顶至鞋底 / 原画统一等比对齐',width-2*m,17,MUTED)
    draw.line((m,95,width-m,95),fill=RULE,width=2)
    for i,k in enumerate(order):
        x=m+i*(w+gap)
        draw.text((x+6,hd+5),LABEL[k],font=font(23),fill=FONT)
        plate=canvas_plate(actual[k],grid_rows(*lim))
        if actual[k].mode=='RGBA':exact_crop(actual[k],FULL_CROP,full_body=True)
        # Main crops trim only lateral blank padding. Move the gutter number labels
        # inside the crop; here the source artifacts and body pixels are still 1:1.
        plate=exact_crop(plate,FULL_CROP)
        gg=grid_rows(*lim);g=ImageDraw.Draw(plate)
        for i,y in enumerate(gg):
            g.rounded_rectangle((4,y-10,50,y+10),radius=3,fill=(233,238,246))
            g.text((8,y),str(i*10)+'%',font=font(14),anchor='lm',fill='#405971')
        canvas.paste(plate,(x,hd+title))
        draw.rectangle((x-1,hd+title-1,x+w,top_end),outline=BORDER)
    for k,(x,py) in groups.items():
        label,detail=DETAILS[k]
        draw.text((x,py),f'{label}：同倍率 {scale}× 局部',font=font(23),fill=FONT)
        for i,v in enumerate(dviews):
            dx=x+i*(tile_w+12);shot=exact_crop(canvas_plate(actual[v]),detail)
            if scale>1:
                shot=shot.resize((shot.width*scale,shot.height*scale),Image.Resampling.NEAREST)
            draw.text((dx+2,py+42),LABEL[v],font=font(16),fill=MUTED)
            canvas.paste(shot,(dx,py+66))
            draw.rectangle((dx-1,py+65,dx+shot.width,py+66+shot.height),outline=BORDER)
    single_line(draw,(m,height-41),'全身 1:1 原渲像素；局部统一矩形裁切与整倍像素放大。比例与真实姿态始终不随版面变化。',width-2*m,17,MUTED)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    write_atomic_png(canvas,a.output)
    report={'candidate_asset_sha256':cand,'capture_manifest_sha256':hm,'art_reference_jpg_sha256':href,
      'gate1_approved_asset_sha256':BASE_SHA,'diagnostic_baseline_only':cand==BASE_SHA,'is_early_side_wip':a.wip,
      'main_order':order,'main_panel_original_pixel_crop_xyxy':FULL_CROP,'main_render_scale_xy':[1,1],
      'capture_opaque_bounds_xyxy':bboxes,'verified_camera_axis':mats,'common_3d_grid_on_reference_height':lim,
      'original_reference_isotropy':trans,'zoom_details_original_xyxy':{k:v[1]for k,v in DETAILS.items()},
      'zoom_views':dviews,'detail_integer_scale_xy':[scale,scale],'output_wh':canvas.size,'png_sha256':sha(a.output)}
    q=a.output.with_suffix('.pending.json');q.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    q.replace(a.output.with_suffix('.json'))
    print('GATE2_BODY_BOARD',a.output,report['png_sha256'],'height grid',lim,'locked candidate',cand,flush=True)

if __name__=='__main__':main()
