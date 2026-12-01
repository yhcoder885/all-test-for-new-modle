import numpy as np
def normalize(x):
    y=np.asarray(x,dtype=np.float64);return y/np.maximum(np.linalg.norm(y,axis=-1,keepdims=True),1e-20)
def smooth(t):
    x=np.clip(t,0.,1.);return x*x*(3.-2.*x)
def psd_weight(x):
    return smooth((np.asarray(x)-25.)/65.)
def axis_angle(base,actual,axis):
    a=normalize(axis); b=np.asarray(base,dtype=np.float64); s=np.asarray(actual,dtype=np.float64)
    b=normalize(b-(b*a).sum(axis=-1,keepdims=True)*a)
    s=normalize(s-(s*a).sum(axis=-1,keepdims=True)*a)
    z=(np.cross(b,s)*a).sum(axis=-1)
    h=np.clip((b*s).sum(axis=-1),-1.,1.)
    return np.abs(np.degrees(np.arctan2(z,h)))
def fit_correction(M,y,w,ridge=.004):
    # Inverse animated linear blend at several signed poses. Coefficients live
    # in the original rest mesh so the correction is identical in GLB LBS.
    D=M*np.asarray(w)[:,None,None,None]
    H=np.einsum('fnij,fnik->njk',D,D)+ridge*np.eye(3)[None]
    R=np.einsum('fnij,fni->nj',D,y)
    return np.linalg.solve(H,R[...,None])[...,0]
def cap_norm(q,v):
    n=np.linalg.norm(q,axis=-1);return q*np.minimum(1.,v/np.maximum(n,1e-20))[:,None]
