
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import cv2,numpy as np
from track import decode_gray,step
def refine(Gref,Gi,Hp,mask,w,h,thr=1.5,erode=15,min_in=40):
    Wk=cv2.warpPerspective(Gref,Hp,(w,h)); wm=cv2.warpPerspective(mask,Hp,(w,h)); wm=cv2.erode(wm,np.ones((erode,erode),np.uint8))
    Hr,nin=step(Wk,Gi,wm,thr=thr)
    if Hr is not None and nin>=min_in: return Hr@Hp,nin
    return Hp,0
def track_m(c,t0,dur,mask_s,scale=0.5,kf=30,fps=30,rev=False,G=None,thr_new=220):
    """chain + keyframe + MASTER re-anchoring (master = frame0, re-set when match count drops)"""
    if G is None: G=decode_gray(c,t0,dur,fps,scale)
    if rev: G=G[::-1].copy()
    n=len(G); h,w=G.shape[1:]; mask=mask_s(h,w)
    Hc=[np.eye(3)]; info=[]; kfi=0; mi=0; nswitch=0
    for i in range(1,n):
        Hs,ni=step(G[i-1],G[i],mask)
        if Hs is None: Hs=np.eye(3)
        Hp=Hs@Hc[-1]
        Hp,nk=refine(G[kfi],G[i],Hp@np.linalg.inv(Hc[kfi]),mask,w,h); Hp=Hp@Hc[kfi]
        Hn,nm=refine(G[mi],G[i],Hp@np.linalg.inv(Hc[mi]),mask,w,h,thr=1.5,erode=21,min_in=60)
        if nm==0: Hn,nm=refine(G[mi],G[i],Hp@np.linalg.inv(Hc[mi]),mask,w,h,thr=2.5,erode=21,min_in=40)
        if nm>0: Hp=Hn@Hc[mi]
        Hc.append(Hp); info.append((i,ni,nk,nm))
        if (nm<thr_new) and i-mi>=8: mi=i; nswitch+=1
        if i-kfi>=kf: kfi=i
    S=np.diag([1/scale,1/scale,1.0]); Si=np.diag([scale,scale,1.0])
    info.append(('switches',nswitch))
    return np.array([S@H@Si for H in Hc]),info,G
