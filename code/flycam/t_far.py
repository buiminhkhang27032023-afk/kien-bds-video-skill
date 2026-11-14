
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import numpy as np,sys,cv2
from track3 import *
import v3
# far band along VD3 (open polyline), plus far lake shores: band polygon around VD3c, width 70
h,w=540,960
m=np.zeros((h,w),np.uint8); cv2.polylines(m,[np.int32(v3.VD3c*0.5).reshape(-1,1,2)],False,255,90)
H,info,G=track_band('0372',11.5,9.0,m)
np.save((str(GM_WORK) + '/H5_372far.npy'),H); nm=[x[3] for x in info[:-1]]; print('far',len(H),'min/med',min(nm),np.median(nm),info[-1])
