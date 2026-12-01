"""Apply the verified lid scope and make facial accents from actual mocap time cues."""
import hashlib
import numpy as np
from portrait_recipes_r305 import PRESETS
from soles import smooth
PATCH_SHA='e4b22b0e90db13f344e15890e210c75e901cb922366611ae02f24c47ef52e06d'
KEYS=('Fcl_EYE_Close','Fcl_EYE_Close_L','Fcl_EYE_Close_R')

def apply(face,patch):
    h=hashlib.sha256(patch.read_bytes()).hexdigest()
    if h!=PATCH_SHA:raise ValueError(f'Unexpected locked 30.5 face patch {h}')
    keys=face.data.shape_keys.key_blocks
    box=np.load(patch,allow_pickle=False)
    def raw(key):
        v=np.empty(len(key.data)*3,np.float32);key.data.foreach_get('co',v)
        return v.reshape((-1,3))
    if not np.array_equal(box['basisI'],raw(keys['Basis'])):raise ValueError('Gate 2.0 lock')
    for key in KEYS:
        if not np.array_equal(box[key+'__I'],raw(keys[key])):raise ValueError(f'Changed input scope: {key}')
    for key in KEYS:
        keys[key].data.foreach_set('co',np.asarray(box[key],np.float32).reshape(-1))
    face.data.update()
    return h

def weight_window(F,peak,in_f,out_f):
    k=np.arange(F)
    return np.minimum(smooth((k-(peak-in_f))/in_f),smooth(((peak+out_f)-k)/out_f))

def peak_nms(x,n,gap,margin):
    q=x.copy()
    q[:margin]=-np.inf;q[-margin:]=-np.inf;chosen=[]
    for _ in range(n):
        i=int(np.argmax(q))
        if not np.isfinite(q[i]):break
        chosen.append(i);q[max(0,i-gap):i+gap+1]=-np.inf
    return sorted(chosen)

def dynamic(src,F):
    n=src['bone_names'].tolist();p=src['x120'][::4];q=src['r120'][::4]
    hands=np.stack([p[:,n.index(side+'Hand')]for side in ('Left','Right')],axis=1)
    v=np.linalg.norm(np.gradient(hands,axis=0)*30.,axis=2).max(axis=1)
    heels=np.stack([p[:,n.index(side+'ToeBase'),2]for side in ('Left','Right')],axis=1)
    accent=v*.56 + heels.max(axis=1)*3.8
    # No audio is in the BVH. These are actual arm-speed and kick accents,
    # not inferred music beats or a claim of synchronization to a song.
    grin=peak_nms(accent,8,50,13)
    head=q[:,n.index('Head')]
    wscore=np.mean(hands[:,:,2],axis=1)*.9+head[:,1,1]*.7-v*.16
    for i in grin:
        wscore[max(0,i-9):i+10]-=.35
    wink=peak_nms(wscore,3,132,40)
    blink=[]
    for i in (59,169,291,441,557):
        cand=np.arange(max(i-12,7),min(F-7,i+13))
        cand=[j for j in cand if all(abs(j-k)>13 for k in wink)]
        if cand:blink.append(min(cand,key=lambda x:float(accent[x])))
    weights={k:np.zeros(F,dtype=np.float64)for pose in PRESETS.values()for k in pose}
    summary={'pose_bundles':{k:PRESETS[k]for k in ['natural','open','wink','closed']},
       'source_scoring':'wrist position acceleration/speed, arms and knee height, head forwardness',
       'open_hype_accent_frames': [k+1 for k in grin],'one_side_joy_wink_frames':[k+1 for k in wink],
       'natural_blink_frames':[int(k)+1 for k in blink],'native_min_duration_hold_frames':1,'has_music_track_or_was_audio_synced':False}
    acc={name:np.maximum.reduce([weight_window(F,j,l,r)for j in jj])if jj else np.zeros(F)
      for name,jj,l,r in [('open',grin,8,12),('wink',wink,4,7),('closed',blink,2,3)]}
    a=acc['open']*(1-acc['wink'])*(1-acc['closed'])
    b=acc['wink']*(1-acc['closed']);c=acc['closed'];d=np.maximum(0.,1-(a+b+c))
    for name,w in [('natural',d),('open',a),('wink',b),('closed',c)]:
        for k,value in PRESETS[name].items():
            weights[k]+=value*w
    return {k:v for k,v in weights.items()if np.max(np.abs(v))>1e-6},summary
