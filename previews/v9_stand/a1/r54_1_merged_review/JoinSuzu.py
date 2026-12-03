"""Reassemble a split Blender file byte-for-byte with verification before publication."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import shutil

STEM='Suzu_V9_A1_R54_1_Standing'
SUFFIX='.part'
PART_BYTES=4*1024**2
PUBLISHED_NAME=STEM+'.blend'
EXPECTED_SHA256='3e4a9dc5214c4934d86091c4aacf9c8f30710e7f5595223bd97e0b2632a402f6'
INDEX='SHA256-Manifest.json'


def digest(path:Path)->str:
 with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()


def split(source:Path,parts:Path):
 if digest(source)!=EXPECTED_SHA256:
  raise ValueError('Not the checked R54.1 model')
 if parts.exists():
  raise FileExistsError('Create parts in a new folder')
 parts.mkdir(parents=True)
 entries=[]
 with source.open('rb') as f:
  while blob:=f.read(PART_BYTES):
   name=f'{STEM}{SUFFIX}{len(entries)+1:02}'
   (parts/name).write_bytes(blob)
   entries.append({'name':name,'bytes':len(blob),'sha256':hashlib.sha256(blob).hexdigest()})
 manifest={'native_name':PUBLISHED_NAME,'bytes':source.stat().st_size,'sha256':EXPECTED_SHA256,'parts':entries}
 (parts/INDEX).write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
 shutil.copyfile(__file__,parts/'JoinSuzu.py')
 print(f'{manifest["bytes"]} bytes | {len(entries)} parts | {EXPECTED_SHA256}')


def join(parts:Path,output:Path|None):
 parts=parts.resolve()
 m=json.loads((parts/INDEX).read_text(encoding='utf-8'))
 if m['sha256']!=EXPECTED_SHA256 or m['native_name']!=PUBLISHED_NAME:
  raise ValueError('Unexpected project manifest')
 if not (0<len(m['parts'])<100):
  raise ValueError('Unexpected part count')
 target=output if output else parts/PUBLISHED_NAME
 target=target.resolve()
 if target.exists():
  raise FileExistsError(target)
 total=0
 final_hash=hashlib.sha256()
 with tempfile.NamedTemporaryFile('wb',prefix='.Suzu_',dir=target.parent,delete=False)as f:
  tmp=Path(f.name)
  try:
   for i,row in enumerate(m['parts'],1):
    if row['name']!=f'{STEM}{SUFFIX}{i:02}':
     raise ValueError('Unexpected part order')
    data=(parts/row['name']).read_bytes()
    if len(data)!=row['bytes'] or hashlib.sha256(data).hexdigest()!=row['sha256']:
     raise ValueError('Damaged part '+row['name'])
    f.write(data); final_hash.update(data); total+=len(data)
   if total!=m['bytes'] or final_hash.hexdigest()!=EXPECTED_SHA256:
    raise ValueError('Damaged joined file')
   f.close()
   os.link(tmp,target)
  finally:
   tmp.unlink(missing_ok=True)
 print(f'OK | {total} bytes | {EXPECTED_SHA256}\n{target}')


def main():
 parser=argparse.ArgumentParser(description='恢复 Suzu V9 A-1 R54.1 Blender 原文件')
 parser.add_argument('--parts',type=Path,default=Path(__file__).resolve().parent)
 parser.add_argument('--output',type=Path)
 parser.add_argument('--split',type=Path,help=argparse.SUPPRESS)
 args=parser.parse_args()
 if args.split: split(args.split,args.parts)
 else: join(args.parts,args.output)


if __name__=='__main__':
 main()
