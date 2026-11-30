#!/usr/bin/env python3
"""Board for exact 250px-face portraits with native expression samples."""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
from audit_board import font, sha, single_line
from render_gate3_face import FACE_PX, PORTRAIT_ANCHORS_Y, AXES, CAPTURES, EXPRESSIONS, fixed_camera, MACRO_PX, MACRO_SCALE, fixed_macro

LOCKED_GATE2='6f78602ba1d463be2546ead9571f1172c0fbec68601a1812abc9d6b83e599182'
REF_SHA='83741e8541695d4684872d1d087f208f32f0f547099f1c113490b92090a2cb49'
REF_SIZE=(1376,768)
REF_FRONT_BOX=(0,0,526,468)
REF_CROWN_Y=71
REF_CHIN_Y=367
REF_PHYSICAL_CENTER_X=229.0
REF_EYE_BOX=(996,477,1209,748)
NEUTRAL_PANELS=('ref_front','neutral_front','overlay','neutral_left_3q','neutral_left','iris_comparison')
EXPRESSION_PANELS=('natural_smile','open_smile','joy','surprised','close')
LABEL={'ref_front':'原画 · 正面','neutral_front':'V6 · 正面 0°','overlay':'原画与 V6 · 50% 叠图',
  'neutral_left_3q':'V6 · 左斜 3/4','neutral_left':'V6 · 左侧 90°','iris_comparison':'虹膜细节 · 原画 / 真实单眼',
  'natural_smile':'自然微笑','open_smile':'元气张口笑','joy':'治愈眯眼笑','surprised':'可爱惊讶','close':'完全闭眼','old_front':'Gate 2 · 原始眼脸'}
PANEL_BG='#f7f7fa';CANVAS='#111b2b';PRIMARY='#ebf2ff';SUBTLE='#a8c2d4';ACCENT='#6086a4'

def pane_y():return [PORTRAIT_ANCHORS_Y[0]+k*25 for k in range(11)]

def read_capture(p,need):
    mf=p/'face_render_manifest.json';d=json.loads(mf.read_text())
    if d['camera_lock']['anchors_y']!=list(PORTRAIT_ANCHORS_Y)or d['camera_lock']['pixel_size']!=list(FACE_PX):
        raise ValueError('Unexpected locked world scaling or pixel geometry.')
    c,hs,ppm=fixed_camera()
    if any(abs(v-ppm)>.003 for v in d['camera_lock']['px_per_m_xy']):
        raise ValueError('Camera scale was changed.')
    actual={}
    for n in need:
        v=d['captures'][n];f=p/Path(v['filename']).name
        expected=AXES[CAPTURES[n][1]]
        m=v['camera_to_world_matrix']
        ism=n.startswith('macro_')
        if ism:
            ctr,sp,mp=fixed_macro()
            if v.get('camera_mode')!='independent_native_macro' or any(abs(m[i][3]-(ctr[i]+5*expected[i]))>1.e-5 for i in range(3)) or any(abs(x-mp)>.003 for x in v['px_per_m_xy']):
                raise ValueError('A real separately rendered and unchanged native 512x512 macro is required.')
        elif abs(m[2][3]-c)>.00001:raise ValueError('Face board moved in height.')
        expected_weights=EXPRESSIONS[CAPTURES[n][0]]
        active=v['native_active_morphs']
        if n=='natural_smile' and v.get('requested_native_morph_weights')!=expected_weights:
            raise ValueError('The actual smile must use the exact Round25.8 request.')
        if (v['projection']!='ORTHOGRAPHIC' or len(m)!=4 or any(abs(m[i][2]-expected[i])>.00002 for i in range(3))
            or set(active)!=set(expected_weights) or any(abs(active[k]-w)>1e-7 for k,w in expected_weights.items())):
            raise ValueError('Incorrect physical camera or fixture: '+n)
        if v['sha256']!=sha(f):raise ValueError('SHA mismatch '+str(f))
        raw=Image.open(f);raw.load()
        if raw.mode!='RGBA' or raw.size!=(MACRO_PX if ism else FACE_PX):raise ValueError('Original RGBA resolution was changed.')
        actual[n]=raw
    return actual,d,sha(mf)

def ref_front(tile):
    s=250.0/(REF_CHIN_Y-REF_CROWN_Y);tx=FACE_PX[0]/2-s*REF_PHYSICAL_CENTER_X
    ty=PORTRAIT_ANCHORS_Y[0]-REF_CROWN_Y*s
    return tile.crop(REF_FRONT_BOX).convert('RGB').transform(FACE_PX,Image.Transform.AFFINE,
       (1/s,0.,-tx/s,0.,1/s,-ty/s),resample=Image.Resampling.BICUBIC,fillcolor='#ffffff'),{
       'uniform_scale_xy':[s,s], 'translation_xy':[tx,ty],
       'cap_chin_y_original':[REF_CROWN_Y,REF_CHIN_Y],
       'prelocked_reference_symmetry_axis_x_not_eye_based':REF_PHYSICAL_CENTER_X}

def as_rgb(raw,color=PANEL_BG):
    if raw.mode=='RGB':return raw.copy()
    base=Image.new('RGBA',raw.size,color)
    base.alpha_composite(raw)
    return base.convert('RGB')

def grid(raw):
    a=as_rgb(raw).convert('RGBA')
    fg=Image.new('RGBA',a.size);d=ImageDraw.Draw(fg)
    for i,y in enumerate(pane_y()):
        color=(74,117,147,152) if i in (0,10)else (90,136,160,72)
        d.line((0,y,a.width,y),fill=color,width=2 if i in (0,10)else 1)
        d.rounded_rectangle((6,y-7,50,y+8),radius=3,fill=(235,241,247,220))
        d.text((9,y),f'{y} px',font=font(11),anchor='lm',fill=(25,60,83,240))
    return Image.alpha_composite(a,fg).convert('RGB')

def macro_pair(canvas,x,y,w,h,orig,raw):
    d=ImageDraw.Draw(canvas);paint=Image.new('RGB',(w,h),PANEL_BG)
    d2=ImageDraw.Draw(paint)
    a=orig.crop(REF_EYE_BOX);b=as_rgb(raw)
    if b.size!=MACRO_PX:raise ValueError('No portrait crop may stand in for native macro.')
    ax=18;bx=260;by=48;ay=by+(b.height-a.height)//2
    paint.paste(a,(ax,ay))
    paint.paste(b,(bx,by))
    d2.line((242,36,242,h-19),fill='#c1cad6',width=1)
    d2.text((ax+a.width//2,ay-33),'原画眼部特写',font=font(17),anchor='mt',fill=CANVAS)
    d2.text((bx+b.width//2,15),'V6 独立正交 512 × 512，4× 光学尺度',font=font(17),anchor='mt',fill=CANVAS)
    d2.text((ax+a.width//2,ay+a.height+10),'原图裁切',font=font(14),anchor='mt',fill='#4b6276')
    d2.text((bx+b.width//2,by+b.height+8),'真实独立渲染，未放大整脸像素',font=font(14),anchor='mt',fill='#4b6276')
    canvas.paste(paint,(x,y))
    d.rectangle((x-1,y-1,x+w,y+h),outline='#4a647e')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--renders',type=Path,required=True);p.add_argument('--reference',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--baseline',type=Path)
    p.add_argument('--wip',action='store_true');p.add_argument('--allow-locked-gate2-baseline-smoke-test',action='store_true')
    a=p.parse_args()
    keys=['neutral_front','macro_eye'] if a.wip else list(dict.fromkeys(['neutral_front','macro_eye','neutral_left_3q','neutral_left',*EXPRESSION_PANELS]))
    actual,m,mhash=read_capture(a.renders,keys)
    if m['input_blend_sha256']==LOCKED_GATE2 and not a.allow_locked_gate2_baseline_smoke_test:
        raise ValueError('Gate 2 baseline is not a finished Gate 3 face.')
    assert sha(a.reference)==REF_SHA
    rr=ImageOps.exif_transpose(Image.open(a.reference)).convert('RGB')
    if rr.size!=REF_SIZE:raise ValueError(rr.size)
    front,tf=ref_front(rr);actual['ref_front']=front
    actual['overlay']=Image.blend(front,as_rgb(actual['neutral_front'],(255,255,255)),.5)
    if a.wip:
        panels=['ref_front','neutral_front','iris_comparison']
        if a.baseline:
            x,b,*_=read_capture(a.baseline,['neutral_front'])
            if b['input_blend_sha256']!=LOCKED_GATE2 or b['camera_lock']!=m['camera_lock']:
                raise ValueError('The Gate2 baseline raw does not share the correct camera and asset lock.')
            actual['old_front']=x['neutral_front'];panels.insert(1,'old_front')
    else:panels=list(NEUTRAL_PANELS)
    w,h=FACE_PX;g=18;edge=22;head=113;title_h=36;slot=790;upper_h=588
    width=2*edge+sum(slot if x=='iris_comparison'else w for x in panels)+(len(panels)-1)*g
    height=head+title_h+upper_h+67 if a.wip else head+title_h+upper_h+66+title_h+h+65
    slate=Image.new('RGB',(width,height),CANVAS);draw=ImageDraw.Draw(slate)
    ttl='锁定 Gate 2 · 工具基准' if m['input_blend_sha256']==LOCKED_GATE2 else ('V6 Gate 3 · 早鸟脸眼' if a.wip else 'V6 Gate 3 · 脸与星眸')
    draw.text((edge,13),'星野铃   /   '+ttl,fill=PRIMARY,font=font(33))
    single_line(draw,(edge,63),'冠顶95 px、颏点345 px；每格25 px。呆毛在冠线之上，非缩放锚；原图与实渲以物理中心线定位。',width-2*edge,17,SUBTLE)
    draw.line((edge,97,width-edge,97),fill=ACCENT,width=2)
    x=edge
    for key in panels:
        y=head+title_h
        draw.text((x+4,head+2),LABEL[key],font=font(21),fill=PRIMARY)
        if key=='iris_comparison':
            macro_pair(slate,x,y,slot,upper_h,rr,actual['macro_eye']);x+=slot+g;continue
        slate.paste(grid(actual[key]),(x,y))
        draw.rectangle((x-1,y-1,x+w,y+h),outline='#4a647e');x+=w+g
    if not a.wip:
        y=head+title_h+upper_h+64
        draw.text((edge,y-37),'原生表情压力验证（关闭／眯眼：不叠加隐藏虹膜键）',fill=SUBTLE,font=font(19))
        for i,key in enumerate(EXPRESSION_PANELS):
            x=edge+i*(w+g)
            draw.text((x+4,y+2),LABEL[key],font=font(20),fill=PRIMARY)
            slate.paste(as_rgb(actual[key]),(x,y+title_h))
            draw.rectangle((x-1,y+title_h-1,x+w,y+title_h+h),outline='#4a647e')
        x=edge+5*(w+g)
        draw.text((x,y+74),'固定眼部缩放协议',fill=PRIMARY,font=font(21))
        for j,t in enumerate(['原始 3D 图在整板保持 1:1 像素。','叠图使用 RGB 50:50，仅冠颏对齐。','近照为同一资产独立正交实渲。','闭眼检查施加对应单原生键 1.0。']):
            draw.text((x,y+120+j*35),t,font=font(17),fill=SUBTLE)
    single_line(draw,(edge,height-37),'3D 图不拉伸、不按眼距对齐。网格与叠图仅用于比对；无网格 RGBA 及角度哈希另附。',width-2*edge,16,SUBTLE)
    a.output.parent.mkdir(parents=True,exist_ok=True);tmp=a.output.with_suffix('.pending.png')
    slate.save(tmp,optimize=True);tmp.replace(a.output)
    out={'candidate_blend_sha256':m['input_blend_sha256'],'raw_manifest_sha256':mhash,
       'original_reference_sha256':REF_SHA,'reference_isotropic_2d_transform':tf,'layout_neutral':panels,
       'layout_expressions':[] if a.wip else EXPRESSION_PANELS,'exact_panel_grid_y':pane_y(),
       'comparison_head_size_px':250,'actual_render_size_px':FACE_PX,'render_display_xy_scale':[1,1],
       'ref_macro_fixed_box':REF_EYE_BOX,'candidate_native_macro_pixel_size_no_resampling':MACRO_PX,'macro_fixed_scale':[MACRO_SCALE,MACRO_SCALE],
       'overlay_blend_weights':[.5,.5],'png_sha256':sha(a.output),'output_px':slate.size,
       'wip':a.wip,'diagnostic_gate2_baseline':m['input_blend_sha256']==LOCKED_GATE2}
    js=a.output.with_suffix('.pending.json');js.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
    js.replace(a.output.with_suffix('.json'))
    print('GATE3_FACE_BOARD',a.output,out['png_sha256'],flush=True)

if __name__=='__main__':main()
