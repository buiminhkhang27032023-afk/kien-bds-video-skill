
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import numpy as np,cv2
from track import decode_gray
from scipy.ndimage import uniform_filter1d
def local_flow(g0,g1,p,r=90,max_pts=120):
    h,w=g0.shape; m=np.zeros_like(g0); cv2.circle(m,(int(p[0]),int(p[1])),r,255,-1)
    pts=cv2.goodFeaturesToTrack(g0,max_pts,0.003,5,mask=m)
    if pts is None or len(pts)<8: return None
    nx,st,_=cv2.calcOpticalFlowPyrLK(g0,g1,pts,None,winSize=(21,21),maxLevel=3)
    bk,st2,_=cv2.calcOpticalFlowPyrLK(g1,g0,nx,None,winSize=(21,21),maxLevel=3)
    ok=(st.ravel()==1)&(st2.ravel()==1)&(np.linalg.norm(bk-pts,axis=2).ravel()<0.3)
    if ok.sum()<8: return None
    A,inl=cv2.estimateAffine2D(pts[ok],nx[ok],ransacReprojThreshold=0.8)
    if A is None or inl.sum()<6: return None
    return A@np.array([p[0],p[1],1.0])-np.array(p)
def hp(x,k=9):
    x=np.asarray(x,float); return x-uniform_filter1d(x,k,axis=0,mode='nearest')
def jitter_points(G,Hs,pts,r=90,step=1):
    """G: gray frames (full res source) ; Hs: frame0->i homographies; pts: list of frame0 points (name->pt). returns name->(rms,p95) of high-passed (overlay disp - flow disp) px/frame"""
    n=min(len(G),len(Hs)); res={}
    for name,p0 in pts.items():
        P=cv2.perspectiveTransform(np.float32([[p0]]*n)[:,:,:] if False else np.float32(np.array([[p0]])).reshape(1,1,2),Hs[0])[0]  # dummy
        traj=np.array([cv2.perspectiveTransform(np.float32([[p0]]),Hs[i])[0,0] for i in range(n)])
        e=[]
        for i in range(0,n-1):
            p=traj[i]
            if not(r<p[0]<G[0].shape[1]-r and r<p[1]<G[0].shape[0]-r): e.append([np.nan,np.nan]); continue
            f=local_flow(G[i],G[i+1],p,r)
            if f is None: e.append([np.nan,np.nan]); continue
            e.append((traj[i+1]-traj[i])-f)
        e=np.array(e); ok=~np.isnan(e[:,0])
        if ok.sum()<20: res[name]=None; continue
        ee=np.where(ok[:,None],e,0)
        # fill nan by interpolation
        for c in range(2): ee[~ok,c]=np.interp(np.where(~ok)[0],np.where(ok)[0],e[ok,c])
        h=hp(ee,9); mag=np.hypot(h[ok,0],h[ok,1]); res[name]=(float(np.sqrt((mag**2).mean())),float(np.percentile(mag,95)),int(ok.sum()))
    return res
