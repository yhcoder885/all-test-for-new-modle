"""可选。仅在可信局域网内由作品持有人手动运行，向同一网络下的手机发送选定的单个 HTML。"""
import sys,socket,http.server,secrets,ipaddress,shutil
from pathlib import Path

def address():
 for r in socket.getaddrinfo(socket.gethostname(),None,socket.AF_INET):
  a=ipaddress.ip_address(r[4][0])
  if a.is_private and not a.is_loopback:return str(a)
 raise SystemExit('无法识别本机局域网地址，请把电脑的 Wi-Fi IPv4 地址作为第二个参数。')

if __name__=='__main__':
 file=Path(sys.argv[1] if len(sys.argv)>1 else '雪夜来信.html').resolve(strict=True)
 if file.suffix.lower()!='.html' or not file.is_file():raise SystemExit('请选择游戏 HTML 文件')
 ip=ipaddress.IPv4Address(sys.argv[2] if len(sys.argv)>2 else address())
 if not ip.is_private or ip.is_unspecified:raise SystemExit('请选择自己的局域网 IPv4 地址')
 route='/'+secrets.token_urlsafe(9)+'/'
 class Page(http.server.BaseHTTPRequestHandler):
  def do_GET(self):
   if self.path!=route:
    self.send_error(404)
    return
   self.send_response(200)
   self.send_header('Content-Type','text/html; charset=utf-8')
   self.send_header('Cache-Control','no-store')
   self.send_header('Referrer-Policy','no-referrer')
   self.send_header('Content-Length',str(file.stat().st_size))
   self.end_headers()
   with file.open('rb') as f:shutil.copyfileobj(f,self.wfile)
  def log_message(self,*args):pass
 with http.server.ThreadingHTTPServer((str(ip),0),Page) as srv:
  print(f'同一可信网络的手机可访问 http://{ip}:{srv.server_port}{route}   按 Ctrl+C 停止',flush=True)
  try:srv.serve_forever()
  except KeyboardInterrupt:pass
