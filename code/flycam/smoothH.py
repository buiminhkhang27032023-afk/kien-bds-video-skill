
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import numpy as np,cv2
from scipy.signal import savgol_filter
def smooth_H(Hs,anchors,win=21,order=3):
    """Hs: [n,3,3] frame0->i. anchors: Nx2 frame0 points spanning region. Smooth trajectories (zero-phase SG), rebuild H by DLT."""
    n=len(Hs); A=np.float32(anchors).reshape(-1,1,2)
    T=np.array([cv2.perspectiveTransform(A,H).reshape(-1,2) for H in Hs])   # n,N,2
    w=min(win|1,(n//2)*2-1); S=savgol_filter(T,w,order,axis=0,mode='interp')
    out=[]
    for i in range(n):
        H,_=cv2.findHomography(A.reshape(-1,2),S[i].astype(np.float32),0); out.append(H)
    return np.array(out)
def anchors_of(poly,pad=0):
    p=np.float32(poly); x0,y0=p.min(0)-pad; x1,y1=p.max(0)+pad
    return np.float32([(x0,y0),(x1,y0),(x1,y1),(x0,y1),((x0+x1)/2,(y0+y1)/2),((x0+x1)/2,y0),((x0+x1)/2,y1),(x0,(y0+y1)/2),(x1,(y0+y1)/2)])
