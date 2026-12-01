"""Write the exact reusable static recipes or apply one in the actual Blend."""
from pathlib import Path
import argparse,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from expressions import PRESETS
def write(path):
    data={'space':'native AliceChan Fcl key weights; other Face keys are zero',
      'scope':'Gate1 static inspection, no motion',
      'anatomical_eye_convention':{'screen_right':'L','screen_left':'R','Blender_x':'L negative, R positive'},
      'poses':PRESETS}
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
def main():
    a=argparse.ArgumentParser()
    a.add_argument('--json',type=Path,required=True)
    q=a.parse_args();write(q.json)
if __name__=='__main__':main()
