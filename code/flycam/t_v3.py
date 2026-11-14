
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import numpy as np,sys,time
from track2 import *
def m369(h,w): m=np.zeros((h,w),np.uint8); m[int(h*0.28):,:]=255; return m
def m380(h,w): m=np.zeros((h,w),np.uint8); m[int(h*0.3):,:]=255; return m
def m372(h,w): m=np.zeros((h,w),np.uint8); m[int(h*0.22):,:]=255; return m
which=sys.argv[1]; t=time.time()
cfg={'369':('0369',0.3,9.8,m369),'372':('0372',11.5,9.0,m372),'380':('0380',1.0,3.5,m380)}[which]
H,info,G=track_m(*cfg)
np.save(f'{str(GM_WORK)}/H3_{which}.npy',H)
nm=[x[3] for x in info[:-1]]; print(which,len(H),'inl min/med',min(nm),np.median(nm),'zero',sum(1 for x in nm if x==0),'switch',info[-1],'t',round(time.time()-t))
