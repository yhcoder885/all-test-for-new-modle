"""SNOW_LOOP=1 python3 touchlife.py 入口.html 目录。360×800 触摸手势、真实切页及冻结复查。"""
from controls import controls
from lifecycle import quiet_browser
from shoot import page,sync_playwright,sys,Path
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p,quiet_browser(p) as (ctx,pg):
    page(None,sys.argv[1],360,800,pg=pg)
    ok=controls(pg,out,r16_only=True,independent=True)
raise SystemExit(0 if ok else 1)
