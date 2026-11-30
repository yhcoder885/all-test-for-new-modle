"""Render actual native 1080p frame height, letterboxed sideways to 1920×1080."""
import os,sys,base64,subprocess,threading,http.server,functools
from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path.cwd();root=D/'release';out=root/'previews/final';out.mkdir(exist_ok=True,parents=True)
media=root/'media-shot';media.mkdir(exist_ok=True)
(media/'index.html').write_bytes(Path(__file__).with_suffix('.html').read_bytes())
serv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=serv.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('SUZU_CHROMIUM',str(D/'runtime/chrome-headless-shell-linux64/chrome-headless-shell')),
 args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
 page=b.new_page(viewport={'width':980,'height':1080});err=[];page.on('pageerror',lambda e:err.append(str(e)))
 page.goto(f'http://127.0.0.1:{serv.server_port}/media-shot/')
 page.wait_for_selector('body[data-ready]',timeout=90000)
 z=page.evaluate('window.report()');print(z,flush=True);assert z['bones']==186 and 11.29<z['seconds']<11.42
 mode=sys.argv[-1]
 if mode=='probe':
  for i in (0,110,153,192,241,285,341):
   (D/f'probe-{i:03}.jpg').write_bytes(base64.b64decode(page.evaluate('(i)=>window.draw(i,"motion")',i)))
 else:
  n=228 if mode=='turn' else 342
  nm='turntable_final_1080p.mp4' if mode=='turn' else 'motion_final_1080p.mp4'
  f=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','-','-vf','pad=1920:1080:470:0:color=0x303643','-frames:v',str(n),'-c:v','libx264','-preset','veryfast','-crf','17','-threads','3','-pix_fmt','yuv420p','-movflags','+faststart',str(out/nm)],stdin=subprocess.PIPE)
  for i in range(n):
   a=page.evaluate('([i,m])=>window.draw(i,m)',[i,mode]);assert len(a)>5000
   f.stdin.write(base64.b64decode(a))
   if i%30==0:print(mode,i,flush=True)
  f.stdin.close();assert f.wait()==0
 assert not err,err
 b.close()
