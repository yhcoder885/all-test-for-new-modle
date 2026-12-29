from PIL import Image
from pathlib import Path
import numpy as np,json
base=Path(__file__).resolve().parents[1]
f=np.asarray(Image.open(base/'refs/A.png').convert('RGB'),int)
def bands(row,m=0):
 ind=np.where(row)[0]+m
 return [(int(a[0]),int(a[-1])) for a in np.split(ind,np.where(np.diff(ind)>1)[0]+1) if len(a)]
def read():
 for x in [184,190,193,196,199,203,206,210,214,216,219,222,228,233,238,241,247,252,254,257,261,263,266,269,272,274,284,295,313,320,324,327,330,334,340,345,351,357,362,370,375,380,386,390,392,395,399,402]:
  c=f[303:377,x]
  print(x,bands(c[:,1]<150,303),bands(c[:,1]<213,303))
 print('jaw')
 for x in range(205,391,5):print(x,380+f[380:410,x,1].argmin(),end=' ')
 print('\nprofile')
 for y in range(325,403,3):print(y,bands(f[y,675:787,1]<130,675),end=' ')
if __name__=='__main__':read()
