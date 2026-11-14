
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import numpy as np,cv2
from track import *
import seg1,v2
def mk369(h,w): m=np.zeros((h,w),np.uint8); m[int(h*0.28):,:]=255; return m
def mk380(h,w): m=np.zeros((h,w),np.uint8); m[int(h*0.3):,:]=255; return m
for name,c,t0,dur,poly,mk in [('0369 hook+FC-A','0369',0.3,9.8,seg1.POLY,mk369),('0380 FC-C','0380',1.0,3.5,v2.ROAD,mk380)]:
    Hf,_,_=track(c,t0,dur,mk); Hb,_,_=track(c,t0,dur,mk,rev=True)
    n=min(len(Hf),len(Hb)); P=poly.reshape(-1,1,2)
    fw=cv2.perspectiveTransform(P,Hf[n-1]); back=cv2.perspectiveTransform(fw,Hb[n-1])
    err=np.linalg.norm(back-P,axis=2).ravel(); print(name,'round-trip px mean/max',err.mean().round(2),err.max().round(2),'frames',n)
    m=n//2; a=cv2.perspectiveTransform(P,Hf[m]); Hmid=Hb[n-1-m]@np.linalg.inv(Hb[n-1]); b=cv2.perspectiveTransform(P,Hmid)
    e2=np.linalg.norm(a-b,axis=2).ravel(); print(name,'mid fwd-vs-bwd px mean/max',e2.mean().round(2),e2.max().round(2))
