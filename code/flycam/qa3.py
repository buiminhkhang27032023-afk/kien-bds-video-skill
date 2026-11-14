
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import numpy as np,cv2
from track2 import *
import seg1,seg2,v3,v2
WK=(str(GM_WORK) + '/')
def m369(h,w): m=np.zeros((h,w),np.uint8); m[int(h*0.28):,:]=255; return m
def m380(h,w): m=np.zeros((h,w),np.uint8); m[int(h*0.3):,:]=255; return m
def m372(h,w): m=np.zeros((h,w),np.uint8); m[int(h*0.22):,:]=255; return m
for name,c,t0,dur,poly,mk,f in [('0369','0369',0.3,9.8,seg1.POLY,m369,'H3_369.npy'),('0372','0372',11.5,9.0,v3.LOT372,m372,'H3_372.npy'),('0380','0380',1.0,3.5,v2.ROAD,m380,'H3_380.npy')]:
    Hf=np.load(WK+f); Hb,_,_=track_m(c,t0,dur,mk,rev=True); n=min(len(Hf),len(Hb)); P=poly.reshape(-1,1,2)
    out=[]
    for i in (n//4,n//2,3*n//4,n-1):
        a=cv2.perspectiveTransform(P,Hf[i]); Hm=Hb[n-1-i]@np.linalg.inv(Hb[n-1]); b=cv2.perspectiveTransform(P,Hm)
        e=np.linalg.norm(a-b,axis=2).ravel(); out.append((i,round(e.mean(),1),round(e.max(),1)))
    print(name,'fwd-vs-bwd (frame,mean,max) px:',out)
