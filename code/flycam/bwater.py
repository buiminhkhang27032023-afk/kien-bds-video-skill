
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys; w=sys.argv[1]; sys.argv=['x']
sys.path.insert(0,str(GM_WORK)); sys.path.insert(0,str(GM_B))
import numpy as np,cv2,pickle
from gl import src_frames
from water import WaterTracker,smooth_closed,runs_without_border
from v3 import PondTracker
import v4
from v4 import tfilter_iter,contour_half
BD=(str(GM_B) + '/')
NEARP=np.float32([(517,683),(650,653),(772,642),(905,633),(995,622),(1072,650),(1155,706),(1205,733),(1228,789),(1217,855),(1195,922),(1128,972),(1039,1000),(972,1030),(905,1079),(700,1079),(430,1079),(300,1070),(428,1030),(539,989),(617,955),(672,922),(689,878),(694,822),(672,806),(594,806),(533,767),(517,705)])
if w=='S1':  # 0377
    H=np.load(BD+'HA.npy'); n=len(H); T0=0.2
    wt=WaterTracker({'L':(422,445),'M':(1172,347),'R':(1594,445)},(1920,1080),ema=1.0)
    M={k:[] for k in 'LMR'}
    for i,fr in enumerate(src_frames('0377',T0,n/30+0.1)):
        if i>=n: break
        a=wt.step(fr,H[i])
        for k in 'LMR': M[k].append(cv2.resize(a[k],(960,540),interpolation=cv2.INTER_AREA))
    Hs={k:H for k in 'LMR'}
if w=='S2':  # 0373
    Hn=np.load(BD+'HB_near.npy'); Hf=np.load(BD+'HB_far.npy'); n=min(len(Hn),len(Hf)); T0=1.0
    wtn=WaterTracker({'M':(470,540)},(1920,1080),ema=1.0); wtf=WaterTracker({'F':(1520,330)},(1920,1080),ema=1.0); pt=PondTracker(NEARP,(1920,1080),ema=1.0)
    M={k:[] for k in 'MFP'}
    for i,fr in enumerate(src_frames('0373',T0,n/30+0.1)):
        if i>=n: break
        a=wtn.step(fr,Hn[i]); b=wtf.step(fr,Hf[i]); p=pt.step(fr,Hn[i])
        for k,mm in (('M',a['M']),('F',b['F']),('P',p)): M[k].append(cv2.resize(mm,(960,540),interpolation=cv2.INTER_AREA))
    Hs={'M':Hn[:n],'F':Hf[:n],'P':Hn[:n]}
M={k:np.array(v) for k,v in M.items()}; print('masks',{k:v.shape for k,v in M.items()},flush=True)
R={k:[None]*len(M[k]) for k in M}
for k in M:
    for i,mf in tfilter_iter(M[k],Hs[k]):
        S,runs=contour_half((mf>0.5).astype(np.uint8)*255); R[k][i]=(S,runs)
    print('filtered',k,flush=True)
pickle.dump(R,open(BD+f'water_{w}.pkl','wb')); np.save(BD+f'maskraw_{w}.npy',{k:v for k,v in M.items()},allow_pickle=True)
