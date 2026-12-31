"""Create ordered split ZIP streams deliverable with 100 MiB object limits."""
from pathlib import Path
import hashlib, json, shutil, zipfile, tempfile, argparse
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'edit'))
from shoot import OUT

MiB=1<<20
PART=96*MiB

def sha(path):
    with path.open('rb') as src: return hashlib.file_digest(src,'sha256').hexdigest()

def pack_edit(base,target):
    """Recreate the portable project ZIP, including only verified session media."""
    listing=base/'checksums.sha256'
    files={listing.name:sha(listing)}
    for row in listing.read_text().splitlines():
        digest,name=row.split('  ',1)
        if name in files or not (base/name).resolve().is_relative_to(base.resolve()):
            raise ValueError('Invalid project entry: '+name)
        files[name]=digest
    for name in ('Edit.mlt','Reference.mlt','media/reference.flac','Cuts.csv'):
        if name not in files: raise ValueError('Missing media: '+name)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        temp=Path(tmp)/target.name
        with zipfile.ZipFile(temp,'x',zipfile.ZIP_STORED) as z:
            for name in sorted(files):
                path=base/name
                if sha(path)!=files[name]:
                    raise ValueError('Update the editable package with ./film edit first: '+name)
                z.write(path,(Path(base.name)/name).as_posix())
        with zipfile.ZipFile(temp) as z:
            if z.testzip() is not None: raise ValueError('Project ZIP is invalid')
        temp.replace(target)

def write(src,folder):
    name=src.name
    dest=OUT/'volumes'/folder
    dest.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        temp=Path(tmp)
        packet=src
        if src.suffix!='.zip':
            packet=temp/(name+'.zip')
            with zipfile.ZipFile(packet,'w',zipfile.ZIP_STORED) as z:
                z.write(src,src.name)
        joined=temp/'join-test.zip'
        parts=[]
        with packet.open('rb') as stream,joined.open('xb') as test:
            while chunk:=stream.read(PART):
                n=len(parts)+1
                part=dest/f'{packet.name}.{n:03d}'
                part.write_bytes(chunk)
                with part.open('rb') as r:
                    shutil.copyfileobj(r,test,MiB)
                parts.append(dict(name=part.name,bytes=len(chunk),sha256=sha(part)))
        if sha(joined)!=sha(packet): raise ValueError('Part mismatch: '+name)
        with zipfile.ZipFile(joined) as z:
            if z.testzip() is not None: raise ValueError('Split ZIP error: '+name)
            if packet!=src:
                with z.open(name) as f:
                    if hashlib.file_digest(f,'sha256').hexdigest()!=sha(src):
                        raise ValueError('Reassembled file mismatch: '+name)
        result=dict(name=src.name,archive=packet.name,archive_sha256=sha(packet),
                    bytes=src.stat().st_size,sha256=sha(src),parts=parts)
        # If a revised file is smaller, retain old extra pieces outside the active set.
        for stale in dest.glob(packet.name+'.[0-9][0-9][0-9]'):
            if int(stale.suffix[1:])>len(parts):
                stale.replace(stale.with_name(stale.name+'.old'))
        (dest/'list.json').write_text(json.dumps(result,indent=2)+'\n')
        print(name,len(parts),result['bytes'],result['sha256'],flush=True)

PACKAGES={'view':'Hollow-Weather.mp4','master':'Hollow-Weather-444.mkv','edit':'Hollow-Weather-Edit.zip'}

def guide(folder,labels):
    edit=labels==['edit']
    h=['天低处  /  HOLLOW WEATHER     01′18″     1920 × 816     30 fps','']
    if edit:
        h+=['03   剪辑工程与五轨声音','',
            '下载 Hollow-Weather-Edit.zip 的全部分卷。解压后保留 media 子目录。',
            '用 Shotcut 打开 Edit.mlt 可重排 19 个镜头，调整 5 条声音轨。',
            '打开 Reference.mlt 可听原始立体声母带。只想观看请回上层打开 01 正片。']
    else:
        h+=['02   高码率正片与归档','',
            '选一套下载即可。只想直接观看，请回上层打开 01 正片。',
            '推荐下载 MP4 这一套看雨丝与白沫。H.264，8 位 4:2:0，AAC 立体声。',
            'MKV 保留后期的 10 位 4:4:4 画面和无损 FLAC 声音。视频为有损 H.264。',
            '若设备无法硬解 MKV，请用电脑端 mpv 或 VLC 软件解码。']
    h+=['','如何解压','',
        '把同一套所有分卷存到同一个文件夹，保留原名和三位数字后缀。',
        '如云盘额外打包了一层 ZIP，请先解开外层。用 7-Zip 选中 .001 解压一次。',
        '下列每套中的命令可供 macOS 或 Linux 用户在分卷所在目录直接合并。',
        '校验为可选操作。第二列为字节数，最后一列为 SHA-256。']
    for key in labels:
        data=json.loads((OUT/'volumes'/key/'list.json').read_text())
        parts=data['parts']
        name=data['archive']
        h+=['','─'*31,'',data['name'] + '   /   共 ' + str(len(parts)) + ' 卷',
            '从 '+parts[0]['name']+' 到 '+parts[-1]['name'],'',
            'cat '+' '.join(v['name'] for v in parts)+' > '+name+' && unzip -n '+name,'',
            data['name']+'   '+str(data['bytes'])+'   '+data['sha256'],'']
        h+=[v['name']+'   '+str(v['bytes'])+'   '+v['sha256'] for v in parts]
    (OUT/(folder+'-help.txt')).write_text('\n'.join(h)+'\n',encoding='utf-8-sig')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--guides',action='store_true',help='Refresh only the instructions from existing lists')
    if not ap.parse_args().guides:
        pack_edit(OUT/'Hollow-Weather-Edit',OUT/PACKAGES['edit'])
        for label,what in PACKAGES.items():
            write(OUT/what,label)
    guide('hi',['view','master'])
    guide('cut',['edit'])
