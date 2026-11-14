
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import numpy as np,sys
from track import *
which=sys.argv[1]
if which=='369':
    def mask(h,w): m=np.zeros((h,w),np.uint8); m[int(h*0.28):,:]=255; return m
    H,info,G=track('0369',0.3,10.6,mask); np.save(WK_:=(str(GM_WORK) + '/H_0369_long.npy'),H)
else:
    def mask(h,w): m=np.zeros((h,w),np.uint8); m[int(h*0.3):,:]=255; return m
    H,info,G=track('0380',1.0,3.7,mask); np.save((str(GM_WORK) + '/H_0380.npy'),H)
print(which,len(H),'inl med',np.median([x[1] for x in info]),'anchor inl min',min(x[2] for x in info),'corr max',max(x[3] for x in info))
