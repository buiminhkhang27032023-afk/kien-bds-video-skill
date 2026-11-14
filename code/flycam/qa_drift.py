
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import numpy as np,cv2
from track import *
import seg2,seg1
for name,c,t0,dur,poly,mk in [('0372 (S2)','0372',11.5,9.3,seg2.POLY,lambda h,w:np.pad(np.full((h-int(h*0.22),w),255,np.uint8),((int(h*0.22),0),(0,0)))),('0369 (S1)','0369',0.3,4.3,seg1.POLY,lambda h,w:np.full((h,w),255,np.uint8))]:
    Hf,_,_=track(c,t0,dur,mk); Hb,_,_=track(c,t0,dur,mk,rev=True)
    n=min(len(Hf),len(Hb)); P=poly.reshape(-1,1,2)
    # forward: frame0->frame n-1 ; backward chain: frame n-1 -> frame 0 (reverse order index n-1 = original frame0)
    fw=cv2.perspectiveTransform(P,Hf[n-1]); back=cv2.perspectiveTransform(fw,Hb[n-1])
    err=np.linalg.norm(back-P,axis=2).ravel(); print(name,'round-trip px mean/max',err.mean().round(2),err.max().round(2),'frames',n)
    # mid-point consistency: fwd H[n//2] vs inverse of bwd mapping
    m=n//2; a=cv2.perspectiveTransform(P,Hf[m]); b=cv2.perspectiveTransform(P,np.linalg.inv(Hb[n-1-m]))
    # Hb[k]: reversed frame0 (=orig n-1)-> reversed frame k (=orig n-1-k): maps orig frame n-1 -> orig n-1-k. need orig0->orig m: Hb[n-1] inverse then Hb[n-1-m]
    Hmid=Hb[n-1-m]@np.linalg.inv(Hb[n-1]); b=cv2.perspectiveTransform(P,Hmid)
    e2=np.linalg.norm(a-b,axis=2).ravel(); print(name,'mid fwd-vs-bwd px mean/max',e2.mean().round(2),e2.max().round(2))
