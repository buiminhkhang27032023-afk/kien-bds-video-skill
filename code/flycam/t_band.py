
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import numpy as np,sys,cv2
from track3 import *
import seg1,v3
which=sys.argv[1]
if which=='369': cfg=('0369',0.3,9.8,seg1.POLY,(1080,1920))
else: cfg=('0372',11.5,9.0,v3.LOT372,(1920,1080))
c,t0,d,poly,size=cfg
mask0=band_mask(poly,size,width=80)
H,info,G=track_band(c,t0,d,mask0)
np.save(f'{str(GM_WORK)}/H4_{which}.npy',H); nm=[x[3] for x in info[:-1]]; print(which,len(H),'min/med',min(nm),np.median(nm),info[-1])
