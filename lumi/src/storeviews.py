from PIL import Image
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]/'cache'/'views'
root.mkdir(exist_ok=True)
size,n=map(int,sys.argv[1:])
for i in range(n):
 b=sys.stdin.buffer.read(size*size*3)
 assert len(b)==size*size*3
 Image.frombytes('RGB',(size,size),b).save(root/('%03d.webp'%i),quality=89,method=4)
