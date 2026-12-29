"""Collect all authored inputs, reference motion, a 24-bit mix and re-editable stems.
The resulting ZIP is sufficient to render locally on a machine with the dependencies.
"""
from pathlib import Path
import hashlib
import os
import stat
from zipfile import ZIP_DEFLATED, ZipFile
from master import BASE, track
from shoot import OUT, ROOT, clip_name, CUTS

os.chdir(ROOT)
prefix = 'The-Sea-Upstairs/'
scripts = ['.gitignore','SOUND.md','USER_BRIEF.md','build','headers','look','take',
           'make-film','master.py','shoot.py','soundmix.py','verify.py','package.py']
entries = {'README.md':Path('PRODUCTION.md')}
for name in scripts:
    entries[name] = Path(name)
for pattern in ('src/*.cpp','src/*.h','sound/*.flac','editor/*.py','editor/*.in','editor/*.csv','editor/profile'):
    for path in sorted(Path('.').glob(pattern)):
        entries[str(path)] = path
for source in [track, OUT/'walk.csv']:
    entries['session/'+source.name] = source
stems = sorted((OUT/'stems').glob('*.flac'))
assert len(stems)==4
for source in stems:
    entries['session/stems/'+source.name] = source

breaks = 'camera_roll,start_frame,end_frame_exclusive,start_seconds,duration_seconds\n'
for lo,hi in zip(CUTS,CUTS[1:]):
    breaks += f'{clip_name(lo)},{lo},{hi},{lo/30:.3f},{(hi-lo)/30:.3f}\n'
(OUT/'takes.csv').write_text(breaks)
entries['session/takes.csv'] = OUT/'takes.csv'
manifest = {}
for name, path in entries.items():
    assert path.is_file() and path.stat().st_size>0, name
    with path.open('rb') as f:
        manifest[name] = hashlib.file_digest(f, 'sha256').hexdigest()
outfile = OUT/(BASE+'-Project.zip')
tmp = outfile.with_suffix('.part.zip')
with ZipFile(tmp, 'w',compression=ZIP_DEFLATED,compresslevel=4) as z:
    for name,path in entries.items():
        z.write(path,prefix+name)
    z.writestr(prefix+'SHA256SUMS',''.join(f'{digest}  {name}\n' for name,digest in manifest.items()))
with ZipFile(tmp) as z:
    assert len(z.namelist()) == len(manifest)+1
    for name,digest in manifest.items():
        with z.open(prefix+name) as f:
            assert hashlib.file_digest(f, 'sha256').hexdigest()==digest
    for name in ('make-film','build','look','take','headers'):
        assert (z.getinfo(prefix+name).external_attr >> 16) & stat.S_IXUSR
os.replace(tmp,outfile)
print(f'{outfile.name}   {len(manifest)} verified source and session files   {outfile.stat().st_size} bytes')

