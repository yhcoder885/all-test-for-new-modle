"""仅在开发实测时把单份 HTML 经回环地址发给本地浏览器，随后断网并停止服务。
这样 Chromium 启动计时无需把整份文件经过 Python、Node、CDP 多次转成字符串。
最终复核还会用完全离线的路由拦截与 set_content() 两条路径验证。
"""
from http.server import HTTPServer,BaseHTTPRequestHandler
from threading import Thread
from pathlib import Path
from secrets import token_hex
def load(pg,content):
    if isinstance(content,Path):content=content.read_bytes()
    if isinstance(content,str):content=content.encode()
    path='/'+token_hex(16)+'.html'
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path!=path or self.client_address[0]!='127.0.0.1':
                self.send_error(404);return
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(content)))
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            self.wfile.write(content)
        def log_message(self,*args):pass
    with HTTPServer(('127.0.0.1',0),Handler) as server:
        target='http://127.0.0.1:%d%s'%(server.server_port,path)
        t=Thread(target=server.serve_forever,kwargs={'poll_interval':.05},daemon=True);t.start()
        def guard(route):
            if route.request.url==target:return route.continue_()
            return route.abort()
        pg.route('**/*',guard)
        pg.context.set_offline(False)
        try:pg.goto(target,timeout=300000,wait_until='domcontentloaded')
        finally:
            pg.context.set_offline(True)
            server.shutdown()
            t.join()
