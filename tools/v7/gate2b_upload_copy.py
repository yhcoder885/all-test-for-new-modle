#!/usr/bin/env python3
"""Optional connector-safe encodes from the SAME full-size raw optics, never from MP4."""
import argparse,json,os,re,subprocess as sp,tempfile
from pathlib import Path
from gate2b_movie import COLOR,VIDS,media_probe,sha,write_json,protect
CAP=12_520_000
RATE='4620k'
def transcode(rgb,out):
    protect(not out.exists(),'overwrite forbidden')
    with tempfile.TemporaryDirectory(prefix='suzu-gate2b-two-pass-') as root:
        logfile=Path(root)/'video_budget'
        base=['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-xerror','-y','-filter_threads','2',
          '-framerate','30','-start_number','1','-i',str(rgb),'-frames:v','600','-fps_mode','passthrough','-vf',COLOR,
          '-c:v','libx264','-preset','medium','-threads','4','-b:v',RATE,'-profile:v','high',
          '-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709:fullrange=off',
          '-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
          '-an','-passlogfile',str(logfile)]
        sp.run(base+['-pass','1','-f','null',os.devnull],check=True)
        pending=out.with_suffix('.temp.mp4')
        sp.run(base+['-pass','2','-movflags','+faststart+write_colr','-video_track_timescale','30000',str(pending)],check=True)
        protect(pending.stat().st_size<CAP,'real video exceeded the connector-safe ceiling')
        media_probe(pending)
        pending.replace(out)
def ssim(a,b):
    p=sp.run(['ffmpeg','-hide_banner','-nostdin','-threads','3','-i',str(a),'-threads','3','-i',str(b),
       '-filter_complex_threads','2','-lavfi','ssim','-an','-f','null','-'],
       text=True,stdout=sp.DEVNULL,stderr=sp.PIPE,check=True)
    m=re.search(r'SSIM Y:([\d.]+) \(.*?U:([\d.]+) \(.*?V:([\d.]+) \(.*?All:([\d.]+)',p.stderr)
    protect(m is not None,'camera upload compare found no full-stream SSIM')
    return dict(zip(('Y','U','V','all'),map(float,m.groups())))
def run(a):
    a.capture=a.capture.resolve();a.preferred=a.preferred.resolve();a.output=a.output.resolve()
    a.output.mkdir(parents=True,exist_ok=True)
    capture=a.capture/'capture_manifest.json'
    ref=json.loads(capture.read_text())
    protect(not ref['nonfinal_scout'] and len(ref['frames'])==600 and ref['asset']['sha256']==a.glb_sha,'wrong raw source')
    report={'limit_bytes_exclusive':CAP,'playback_dimensions':[1920,1080],'playback_rate':30,'playback_frames':600,
      'raw_source_capture_sha256':sha(capture),'canonical_GLB_sha256':a.glb_sha,'no_resize_or_reencode_of_an_MP4':True,'streams':{}}
    for role,name in VIDS.items():
        incoming=a.preferred/name; final=a.output/name
        media_probe(incoming)
        if incoming.stat().st_size>=CAP:
            for r in ref['frames']:
                d=r['files'][role];p=a.capture/d['file'];protect(sha(p)==d['sha256'],'optical sources do not match receipt')
            transcode(a.capture/'frames'/f'{role}_f%04d.png',final)
            comparison=ssim(incoming,final)
            protect(comparison['all']>.976,'too much difference vs preferred same-source optical encode')
            classification='same native source direct two-pass bitrate-limited copy'
        else:
            os.link(incoming,final)
            comparison={'Y':1.0,'U':1.0,'V':1.0,'all':1.0}
            classification='exact original preferred MP4; no re-encode'
        report['streams'][role]={'preferred_bytes':incoming.stat().st_size,'preferred_sha256':sha(incoming),
          'direct_selected':classification,'same_source_decoded_pps_ssim_vs_preferred':comparison,
          **media_probe(final)}
    write_json(a.receipt,report)
    print(json.dumps(report,indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--capture',type=Path,required=True);p.add_argument('--preferred',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--receipt',type=Path,required=True)
    p.add_argument('--glb-sha',required=True);run(p.parse_args())
