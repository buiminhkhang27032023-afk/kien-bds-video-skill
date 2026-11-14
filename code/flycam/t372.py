
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import numpy as np,cv2,sys
from track import *
def mask(h,w):
    m=np.zeros((h,w),np.uint8); m[int(h*0.22):, :]=255; return m
t0=float(sys.argv[1]); dur=float(sys.argv[2])
H,info,G=track('0372',t0,dur,mask)
np.save(f'H_0372_{t0}.npy',H)
print(len(H)); 
print('inliers min/med',min(x[1] for x in info),np.median([x[1] for x in info]),'anchor corr px med/max',np.median([x[3] for x in info]),max(x[3] for x in info),'anchor inl min',min(x[2] for x in info))
