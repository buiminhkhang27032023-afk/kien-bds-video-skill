
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys,subprocess
f,name=sys.argv[1],sys.argv[2]; ts=sys.argv[3:]
fl=[]
for t in ts:
    o=f'{str(GM_FR)}/{name}_{t}.png'; subprocess.run(['ffmpeg','-v','error','-y','-ss',t,'-i',f,'-frames:v','1','-vf','scale=540:-1',o]); fl.append(o)
import cv2,numpy as np
im=np.hstack([cv2.imread(x) for x in fl]); cv2.imwrite(f'{str(GM_FR)}/{name}_sheet.png',im)
