
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys; sys.argv=['x']
import numpy as np,cv2
from v4 import *
from jitter import hp
H4=np.load(WK+'H4_372.npy'); Hn=np.load(WK+'H6_372n.npy'); Hf=np.load(WK+'H6_372f.npy'); n=270
POND_=POND
def sdist(S,p):
    d=np.linalg.norm(S-p,axis=1); return d.min()
def inside(S,p): return cv2.pointPolygonTest(S.astype(np.float32).reshape(-1,1,2),(float(p[0]),float(p[1])),False)>0
# BEFORE: v3 pipeline
wt=WaterTracker({'W':(375,470),'N':(1200,150),'canal':(900,980)},(1920,1080)); pt=PondTracker(POND,(1920,1080))
B={k:[] for k in ('W','N','canal','pond')}
for i,fr in enumerate(src_frames('0372',11.5,9.0)):
    if i>=n: break
    m=wt.step(fr,H4[i]); m['pond']=pt.step(fr,H4[i])
    for k,mb in m.items(): B[k].append(contours_of(mb,sig=2.5 if k!='pond' else 2.0)[0])
    if i%90==0: print('before',i,flush=True)
# AFTER: v4
wtn=WaterTracker({'W':(375,470),'canal':(900,980)},(1920,1080),ema=1.0); wtf=WaterTracker({'N':(1200,150)},(1920,1080),ema=1.0); pt=PondTracker(POND,(1920,1080),ema=1.0)
M={k:[] for k in B}
for i,fr in enumerate(src_frames('0372',11.5,9.0)):
    if i>=n: break
    a=wtn.step(fr,Hn[i]); b=wtf.step(fr,Hf[i]); p=pt.step(fr,Hn[i])
    for k,mm in (('W',a['W']),('canal',a['canal']),('N',b['N']),('pond',p)): M[k].append(cv2.resize(mm,(960,540),interpolation=cv2.INTER_AREA))
M={k:np.array(v) for k,v in M.items()}
Hs_of={'W':Hn,'canal':Hn,'pond':Hn,'N':Hf}; HB={'W':H4,'canal':H4,'pond':H4,'N':H4}
A={k:[None]*n for k in M}
for k in M:
    for i,mf in tfilter_iter(M[k],Hs_of[k]):
        A[k][i]=contour_half((mf>0.5).astype(np.uint8)*255)[0]
    print('after',k,flush=True)
def anchors(S0,Hs,k):
    # anchors on contour of mid frame, mapped to frame0; keep those staying inside margin all frames
    mid=n//2; out=[]
    Hi=np.linalg.inv(Hs[mid])
    for j in np.linspace(0,len(S0)-1,40).astype(int):
        q0=cv2.perspectiveTransform(S0[j].reshape(1,1,2).astype(np.float32),Hi)[0,0]
        P=cv2.perspectiveTransform(np.float32([[q0]]*1).reshape(-1,1,2),Hs[0])
        tr=np.array([cv2.perspectiveTransform(q0.reshape(1,1,2),Hs[i])[0,0] for i in range(n)])
        if (tr[:,0]>40).all() and (tr[:,0]<1880).all() and (tr[:,1]>40).all() and (tr[:,1]<1040).all(): out.append((q0,tr))
    return out
print('=== lake outline jitter: high-passed normal offset of shore point vs ground (px source, RMS / p95) ===')
for k in ('W','canal','N','pond'):
    for tag,SS,Hs in (('v3',B[k],H4),('v4',A[k],Hs_of[k])):
        ok=[i for i in range(n) if SS[i] is not None]
        vals=[]
        for q0,tr in anchors(SS[n//2],Hs,k):
            d=[]
            for i in range(n):
                S=SS[i]
                if S is None: d.append(np.nan); continue
                dd=sdist(S,tr[i]); d.append(dd if inside(S,tr[i]) else -dd)
            d=np.array(d); 
            if np.isnan(d).any() or abs(d).max()>25: continue
            vals.append(hp(d,9)[4:-4])
        if vals:
            v=np.concatenate(vals); print(f'{k:6s} | {tag} | anchors {len(vals):2d} | rms {np.sqrt((v**2).mean()):.2f} p95 {np.percentile(abs(v),95):.2f}',flush=True)
