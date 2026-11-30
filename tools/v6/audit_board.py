#!/usr/bin/env python3
"""Suzu Gate 1, decoded PNG projection audit: never resize or warp any horizontal 3D frame."""
from __future__ import annotations
import argparse,hashlib,json,math,os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps

PANEL_ORDER=(('ref_side','left','right','ref_back','back'),('ref_front','front','left_3q','right_3q','top'))
HORIZONTAL=('front','left','right','back','left_3q','right_3q')
VEC={'front':(0.,1.,0.),'left':(-1.,0.,0.),'right':(1.,0.,0.),'back':(0.,-1.,0.),
     'left_3q':(-2**-.5,2**-.5,0.),'right_3q':(2**-.5,2**-.5,0.),'top':(0.,0.,1.)}
FRONT_REF=(0,344,178.)
SIDE_REF=(688,1032,843.)
BACK_REF=(1032,1376,1192.)
REF={'ref_front':FRONT_REF,'ref_side':SIDE_REF,'ref_back':BACK_REF}
REF_BOUNDS=(29,746)
LABEL={'ref_front':'原画正面','ref_side':'原画侧面 90°','ref_back':'原画背面','front':'正面 0°','left':'左侧 90°',
       'right':'右侧 90°','back':'纯背面 180°','left_3q':'左斜 3/4','right_3q':'右斜 3/4','top':'俯视发顶 90°'}
MUTED='#92aac1'; CHALK='#eef5ff'; BLACK='#121c2c'; EDGE='#435c71'; REF_BG=(239,239,244); BG=(238,240,246)

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb')as f:
        for q in iter(lambda:f.read(1<<20),b''):h.update(q)
    return h.hexdigest()

def bbox(im):
    if im.mode!='RGBA':raise ValueError('A 3D source is not the original RGBA PNG')
    a=im.getchannel('A');b=a.point(lambda n:255 if n>=108 else 0).getbbox()
    if b is None or b[0]==0 or b[1]==0 or b[2]==im.width or b[3]==im.height:raise ValueError(f'Missing/clipped geometry in a horizontal source: alpha bbox={b} size={im.size}')
    return b

def same_height_anchors(images):
    b=[bbox(im)for im in images]; top=[r[1]for r in b];feet=[r[3]for r in b]
    if not b or max(top)-min(top)>2 or max(feet)-min(feet)>2:
        raise ValueError(f'Horizontal views do not agree in top/bottom anchors at the fixed world scale: {b}. No image will be rescaled.')
    return min(top),max(feet)

def ref_isotropy(raw_y, screen_y):
    start,end=map(float,raw_y);a,b=map(float,screen_y)
    if not (end>start and b>a):raise ValueError((raw_y,screen_y))
    s=(b-a)/(end-start); return s,s,a-s*start

def grid_rows(a,b):
    if not b>a:raise ValueError((a,b))
    return [round(a+(b-a)*n/10)for n in range(11)]

def face_orig(im,bounds,size,scale,ty):
    x0,x1,x_center=bounds; im=im.crop((x0,0,x1,im.height)).convert('RGB')
    w,h=size; tx=w/2-scale*(x_center-x0)
    return im.transform(size,Image.Transform.AFFINE,(1/scale,0.,-tx/scale,0.,1/scale,-ty/scale),resample=Image.Resampling.BICUBIC,fillcolor=REF_BG),float(tx)

def load_views(folder,need):
    p=folder/'render_manifest.json';manifest=json.loads(p.read_text()); seen=manifest['views']; a=manifest['camera_contract']
    if not a['fit_is_fixed_not_recalculated_from_silhouette'] or not a['whole_pose_held_across_views']:raise ValueError('Renderer did not lock fit/pose.')
    got={}; metrics=[]; mats={}
    for key in need:
        z=seen[key];q=folder/Path(z['file']).name
        if Path(z['file']).name!=z['file'] or sha(q)!=z['sha256'] or z['projection']!='ORTHOGRAPHIC':raise ValueError(f'bad original PNG or camera storage: {q}')
        if z['axis_from_subject']!=list(VEC[key]):raise ValueError(f'view axis mismatch: {key}')
        mat=z['camera_to_world_matrix_row_major']; mats[key]=[mat[j][2]for j in range(3)]
        if any(abs(x-y)>.00002 for x,y in zip(mats[key],VEC[key])):raise ValueError(f'camera actually points in the wrong direction: {key}, {mats[key]}')
        im=Image.open(q);im.load()
        if im.size!=(z['width_px'],z['height_px'])or im.mode!='RGBA':raise ValueError(im.size)
        if key!='top':
            if not(z['elevation_deg']==0 and z['body_comparison_scale'] and list(im.size)==a['horizontal_size_px']):raise ValueError('Per-view crop or elevation change: '+key)
            expected=a['horizontal_size_px'][1]/a['horizontal_vertical_span_m'];
            if any(abs(g-expected)>.002 for g in z['pixels_per_metre_xy']):raise ValueError(f'Render has different body magnification: {key}')
            if abs(mat[2][3]-a['horizontal_frame_center_xyz_m'][2])>1e-5:raise ValueError(f'Adjusted camera height on {key}')
            metrics.append((key,bbox(im)))
        got[key]=im
    return got,manifest,dict(metrics),mats,sha(p)

def font(n):
    paths=(os.environ.get('SUZU_AUDIT_FONT'),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
           'C:/Windows/Fonts/msyh.ttc','/System/Library/Fonts/PingFang.ttc')
    for p in paths:
        if p and Path(p).is_file():return ImageFont.truetype(p,n)
    raise RuntimeError('Install Noto Sans CJK or set SUZU_AUDIT_FONT to the path of a CJK font.')

def single_line(draw, point, message, limit, size=19, color=MUTED):
    while size > 12 and draw.textlength(message,font=font(size)) > limit:
        size-=1
    draw.text(point,message,font=font(size),fill=color)

def canvas_plate(im,grid=None):
    if im.mode=='RGBA':
        back=Image.new('RGBA',im.size,(*BG,255));back.alpha_composite(im)
    else:back=im.convert('RGBA')
    if grid is None:return back.convert('RGB')
    lines=Image.new('RGBA',im.size);d=ImageDraw.Draw(lines)
    for i,y in enumerate(grid):
        emph=i in (0,10); color=(71,121,151,128 if emph else 70)
        d.line((0,y,im.width,y),fill=color,width=2 if emph else 1)
        caption=f'{i*10}%';g=font(15); tx=int(d.textlength(caption,font=g))
        d.rounded_rectangle((6,y-11,13+tx,y+12),radius=3,fill=(238,243,251,220));d.text((9,y),caption,fill=(36,66,87,240),font=g,anchor='lm')
    return Image.alpha_composite(back,lines).convert('RGB')

def ui(out,imgs,order,top,bottom,tag,ref=None,trans=None,wip=False):
    w,h=next(iter(imgs.values())).size; gap=20;m=22;hd=120;title=46; row_gap=24; ft=55; sx=w+gap
    if any(k=='top' for rr in order for k in rr) and imgs['top'].width!=w:raise ValueError('unexpected top map size')
    if wip:
        yo=max(0,top-32);ye=min(h,top+round((bottom-top)*.53)); cardh=ye-yo
    else:
        yo=0;ye=h;cardh=h
    cols=max(map(len,order)); sz=(m*2+w*cols+gap*(cols-1),hd+len(order)*(title+cardh+row_gap)+ft);
    outboard=Image.new('RGB',sz,BLACK);d=ImageDraw.Draw(outboard)
    d.text((m,13),f'星野铃   /   {tag}   立体发束 · {"侧背检查点" if wip else "360° 同高实渲"}',font=font(34),fill=CHALK)
    single_line(d,(m,64),'同一静态姿势  |  +Y 正面 · −X 左侧 · +X 右侧 · −Y 背面  |  10% 标尺：发顶至鞋底',sz[0]-2*m)
    d.line((m,98,sz[0]-m,98),fill='#5d809c',width=2)
    records={};gg=grid_rows(top,bottom)
    for y,row in enumerate(order):
        for i,key in enumerate(row):
            x=m+i*sx; yy=hd+y*(title+cardh+row_gap); p=(x,yy+title);v=imgs.get(key); caption=LABEL[key] if key.startswith('ref_')else f'{tag} · {LABEL[key]}'
            d.text((x+9,yy+6),caption,font=font(24),fill=CHALK)
            if key.startswith('ref_'):
                v,t=face_orig(ref,REF[key],(w,h),trans[0],trans[2]); records[key]={'original_xrange':list(REF[key][:2]),'original_align_center_x':REF[key][2],'uniform_scale_xy':list(trans[:2]),'screen_dx_from_column_local':t,'screen_dy':trans[2],'annotation_does_not_rotate_or_deform_source':True}
            if key=='top':
                blank=Image.new('RGB',(w,h),BG);sy=(h-v.height)//2
                blank.paste(canvas_plate(v),(0,sy));b=ImageDraw.Draw(blank);b.text((w//2,sy-50),'从 +Z 俯看   /   正面朝上',font=font(26),anchor='mt',fill='#263d54')
                b.text((w//2,sy+v.height+24),'独立发顶镜头，不参与身高对齐',font=font(20),anchor='mt',fill='#263d54')
                view=blank
            else:view=canvas_plate(v,gg)
            view=view.crop((0,yo,w,ye));outboard.paste(view,p)
            d.rectangle((p[0]-1,p[1]-1,p[0]+w,p[1]+cardh),outline=EDGE,width=1)
    single_line(d,(m,sz[1]-ft+3),'3D 水平镜头不缩放、不扭曲；原画共用同一个等比变换。独立俯视不参加全身网格。线与字仅用于审查板。' if not wip else '两格为真实的水平正交原帧，同区段裁取；镜头高度、人物及纵横比例不变。',sz[0]-2*m,18)
    out.parent.mkdir(parents=True,exist_ok=True);t=out.with_suffix('.pending.png');outboard.save(t,optimize=True);t.replace(out)
    return records,gg,sz

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--renders',type=Path,required=True);a.add_argument('--output',type=Path,required=True);a.add_argument('--reference',type=Path)
    a.add_argument('--wip',action='store_true');a.add_argument('--allow-baseline',action='store_true');x=a.parse_args()
    keys=('left','back')if x.wip else (*HORIZONTAL,'top');saved,manifest,bboxes,mats,manifest_sha=load_views(x.renders,keys)
    tag=manifest['asset_tag'];
    if tag!='V6' and not x.allow_baseline:raise ValueError(f'Non-V6 proof cannot use the V6 delivery sink ({tag})')
    lim=same_height_anchors([saved[k]for k in keys if k!='top']);source=None;xfm=None;ref=None
    if not x.wip:
        if not x.reference:raise ValueError('Provide locked original turnaround JPG, not a review screenshot.')
        source=sha(x.reference);ref=ImageOps.exif_transpose(Image.open(x.reference));ref.load()
        if ref.size!=(1376,768):raise ValueError(f'Anchors for the locked original 1376x768 reference do not match: {ref.size}')
        xfm=ref_isotropy(REF_BOUNDS,lim)
    plan=(('left','back'),) if x.wip else PANEL_ORDER
    plots,g,sz=ui(x.output,saved,plan,*lim,tag,ref,xfm,x.wip)
    report={'candidate_input_blend_sha256':manifest['input_blend_sha256'],'asset_tag':tag,'public_board_image_sha256':sha(x.output),
        'frozen_capture_manifest_sha256':manifest_sha,'reference_jpg_sha256':source,'two_row_panels_in_read_order':plan,
        'actual_horizontal_source_opaque_bounds_xyxy_exclusive_per_view':bboxes,'camera_actual_back_axis_by_render':mats,
        'model_pixel_scale_xy_locked':manifest['views']['left']['pixels_per_metre_xy'],'model_body_pixel_anchors_top_bottom_exclusive':lim,
        'reference_y_top_bottom_anchor':REF_BOUNDS if not x.wip else None,'grid_y_in_uncropped_render_source':g,
        'reference_one_isotropic_scale_and_translation_per_panel':plots,'actual_3D_body_source_filters':'none: 1:1 raster pixels with common background/grid only',
        'top_is_orthographic_separate_magnification_no_height_measurement':not x.wip,'output_wh':sz}
    x.output.with_suffix('.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print('AUDIT_BOARD',tag,x.output,report['public_board_image_sha256'],'body y',lim,'reference fixed XY',None if xfm is None else xfm[:2],flush=True)
if __name__=='__main__':main()
