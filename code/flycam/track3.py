
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import cv2,numpy as np
from track import decode_gray,step
from track2 import refine
def band_mask(poly,size,scale=0.5,width=70,full=False):
    h,w=int(size[1]*scale),int(size[0]*scale); m=np.zeros((h,w),np.uint8)
    cv2.polylines(m,[np.int32(poly*scale).reshape(-1,1,2)],True,255,int(2*width*scale)); return m
def track_band(c,t0,dur,mask0,scale=0.5,kf=30,fps=30,rev=False,G=None,thr_new=150,min_m=40):
    if G is None: G=decode_gray(c,t0,dur,fps,scale)
    if rev: G=G[::-1].copy()
    n=len(G); h,w=G.shape[1:]
    Hc=[np.eye(3)]; info=[]; kfi=0; mi=0; ns=0
    def mk(Hmat): return cv2.warpPerspective(mask0,Hmat,(w,h))
    for i in range(1,n):
        m_prev=mk(Hc[-1])
        Hs,ni=step(G[i-1],G[i],m_prev)
        if Hs is None: Hs=np.eye(3)
        Hp=Hs@Hc[-1]
        # keyframe refine uses mask warped by Hp inside refine (mask given in frame-of-ref coordinates): pass mask0 relative to kf
        Hrel=Hp@np.linalg.inv(Hc[kfi]); mref=cv2.warpPerspective(mask0,np.linalg.inv(Hc[kfi]) @ np.eye(3),(w,h)) if False else cv2.warpPerspective(mask0,Hc[kfi],(w,h))
        Hr,nk=refine(G[kfi],G[i],Hrel,mref,w,h,thr=1.5,erode=9,min_in=30); Hp=Hr@Hc[kfi]
        mref=cv2.warpPerspective(mask0,Hc[mi],(w,h))
        Hn,nm=refine(G[mi],G[i],Hp@np.linalg.inv(Hc[mi]),mref,w,h,thr=1.5,erode=9,min_in=min_m)
        if nm==0: Hn,nm=refine(G[mi],G[i],Hp@np.linalg.inv(Hc[mi]),mref,w,h,thr=2.5,erode=9,min_in=25)
        if nm>0: Hp=Hn@Hc[mi]
        Hc.append(Hp); info.append((i,ni,nk,nm))
        if nm<thr_new and i-mi>=8: mi=i; ns+=1
        if i-kfi>=kf: kfi=i
    S=np.diag([1/scale,1/scale,1.0]); Si=np.diag([scale,scale,1.0])
    info.append(('sw',ns)); return np.array([S@H@Si for H in Hc]),info,G
