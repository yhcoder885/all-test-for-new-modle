"""python encode.py 逐帧目录 输出.mp4 FPS [重演音轨.m4a]。顺序编码，不插帧。"""
import sys,subprocess
from pathlib import Path
d,out,fps=sys.argv[1:4]
frames=sorted(Path(d).glob('[0-9][0-9][0-9][0-9].jpg'))
assert all(f.stem==f'{i:04d}' for i,f in enumerate(frames)) and len(frames)>1
a=['ffmpeg','-y','-loglevel','error','-framerate',fps,'-i',d+'/%04d.jpg']
if len(sys.argv)>4:a+=['-i',sys.argv[4],'-map','0:v:0','-map','1:a:0','-c:a','copy']
a+=['-vcodec','libx264','-pix_fmt','yuv420p','-preset','fast','-crf','16','-threads','2','-movflags','+faststart',out]
subprocess.run(a,check=True)
subprocess.run(['ffprobe','-loglevel','error','-show_entries','stream=codec_name,width,height,duration,nb_frames,r_frame_rate',out],check=True)
