
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import numpy as np
POLY=np.float32([(422,717),(497,563),(800,520),(1050,503),(1400,560),(1650,619),(1860,760),(1829,1013)])
VD3=np.float32([(112,103),(375,131),(750,178),(975,197),(1200,225),(1406,253),(1632,291),(1857,328)])
C_PT=np.float32([(770,640)]); LAKE_PT=np.float32([(422,491)])
TOWER_BASE={'C':(770,690),'B':(1130,690),'A':(1600,830)}
