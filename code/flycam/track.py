
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import cv2,numpy as np,subprocess,glob,sys,json
SRC=(str(SRC_DIR) + '/')
def vpath(c): return glob.glob(SRC+f'DJI_*_{c}_D.MP4')[0]
def decode_gray(c,t0,dur,fps=30,scale=0.5,rot=False):
    cmd=['ffmpeg','-v','error','-ss',str(t0),'-t',str(dur),'-i',vpath(c),'-vf',f'fps={fps},scale=iw*{scale}:ih*{scale},format=gray','-f','rawvideo','-']
    # probe size
    W,H=(1080,1920) if c=='0369' else (1920,1080)
    w,h=int(W*scale),int(H*scale)
    p=subprocess.run(cmd,capture_output=True); a=np.frombuffer(p.stdout,np.uint8); n=len(a)//(w*h)
    return a[:n*w*h].reshape(n,h,w)
def step(prev,cur,mask,thr=2.0):
    pts=cv2.goodFeaturesToTrack(prev,900,0.005,7,mask=mask)
    if pts is None or len(pts)<20: return None,0
    nxt,st,_=cv2.calcOpticalFlowPyrLK(prev,cur,pts,None,winSize=(31,31),maxLevel=4)
    bk,st2,_=cv2.calcOpticalFlowPyrLK(cur,prev,nxt,None,winSize=(31,31),maxLevel=4)
    ok=(st.ravel()==1)&(st2.ravel()==1)&(np.linalg.norm(bk-pts,axis=2).ravel()<0.6)
    if ok.sum()<20: return None,0
    H,m=cv2.findHomography(pts[ok],nxt[ok],cv2.RANSAC,thr)
    return H,int(m.sum()) if m is not None else 0
def track(c,t0,dur,mask_s,scale=0.5,kf=45,fps=30,rev=False):
    G=decode_gray(c,t0,dur,fps,scale)
    if rev: G=G[::-1].copy()
    n=len(G); h,w=G.shape[1:]
    mask=mask_s(h,w)
    Hc=[np.eye(3)]; info=[]; kfi=0
    for i in range(1,n):
        Hs,ni=step(G[i-1],G[i],mask)
        if Hs is None: Hs=np.eye(3)
        Hp=Hs@Hc[-1]; corr=0.0; nin=0
        # re-anchor to keyframe
        if i-kfi>=1:
            Hrel=Hp@np.linalg.inv(Hc[kfi])
            Wk=cv2.warpPerspective(G[kfi],Hrel,(w,h)); wm=cv2.warpPerspective(mask,Hrel,(w,h))
            wm=cv2.erode(wm,np.ones((15,15),np.uint8))
            Hr,nin=step(Wk,G[i],wm,thr=1.5)
            if Hr is not None and nin>=40:
                Hn=Hr@Hp
                corr=float(np.linalg.norm((Hn@np.array([w/2,h/2,1.0]))[:2]/ (Hn@np.array([w/2,h/2,1.0]))[2]-(Hp@np.array([w/2,h/2,1.0]))[:2]/(Hp@np.array([w/2,h/2,1.0]))[2]))
                Hp=Hn
        Hc.append(Hp); info.append((i,ni,nin,corr))
        if i-kfi>=kf: kfi=i
    S=np.diag([1/scale,1/scale,1.0]); Si=np.diag([scale,scale,1.0])
    Hfull=[S@H@Si for H in Hc]
    return np.array(Hfull),info,G
def loop_err(c,t0,dur,mask_s,pts,scale=0.5):
    """forward vs backward chain consistency: track reversed gray sequence"""
    H,info,G=track(c,t0,dur,mask_s,scale)
    return H
