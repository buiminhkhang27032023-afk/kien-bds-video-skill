
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys; sys.argv=['x']
sys.path.insert(0,str(GM_WORK)); sys.path.insert(0,str(GM_B))
import numpy as np,cv2,pickle,json
from jitter import jitter_points,hp
from track import decode_gray
from v4 import contour_half
BD=(str(GM_B) + '/')
print('=== overlay point jitter (px nguon/frame, high-pass; RMS / p95) raw-track vs smoothed ===',flush=True)
def rep(scene,G,Hraw,Hs,pts,r=90):
    a=jitter_points(G,Hraw,pts,r=r); b=jitter_points(G,Hs,pts,r=r)
    for k in pts:
        x,y=a[k],b[k]
        print(f'{scene} | {k:12s} | raw {x[0]:.2f}/{x[1]:.2f} | v-final {y[0]:.2f}/{y[1]:.2f}' if x and y else f'{scene} {k} n/a',flush=True)
G=decode_gray('0377',0.2,5.8,30,1.0)
rep('S1 0377',G,np.load(BD+'HA_raw.npy'),np.load(BD+'HA.npy'),{'road a':(400,653),'road b':(900,655),'road c':(1500,657)}); del G
G=decode_gray('0373',1.0,7.0,30,1.0); VD=np.load(BD+'B_VD.npy')
rep('S2 0373',G,np.load(BD+'HB_far_raw.npy'),np.load(BD+'HB_far.npy'),{'VD3 a':tuple(VD[4]),'VD3 b':tuple(VD[7]),'VD3 c':tuple(VD[10])}); del G
G=decode_gray('0372',4.8,5.5,30,1.0); LOT=np.load(BD+'C_LOT.npy'); PI=json.load(open(BD+'C_PINS.json'))
pts={'lot front':tuple(LOT[len(LOT)//2+3]),'lot back':tuple(LOT[len(LOT)//4]),'pin A':tuple(PI['A']),'pin B':tuple(PI['B']),'pin C':tuple(PI['C'])}
rep('S3 0372',G,np.load(BD+'HC_raw.npy'),np.load(BD+'HC.npy'),pts,r=80)
# lakes: normal offset of shore anchors vs ground
print('=== lake outline jitter (normal offset vs ground, RMS / p95, px nguon) raw-mask contour vs temporally-filtered ===',flush=True)
def sd(S,p):
    d=np.linalg.norm(S-p,axis=1).min(); return d if cv2.pointPolygonTest(S.astype(np.float32).reshape(-1,1,2),(float(p[0]),float(p[1])),False)>0 else -d
for sc,Hs in (('S1',{k:np.load(BD+'HA.npy') for k in 'LMR'}),('S2',{'M':np.load(BD+'HB_near.npy'),'F':np.load(BD+'HB_far.npy'),'P':np.load(BD+'HB_near.npy')})):
    R=pickle.load(open(BD+f'water_{sc}.pkl','rb')); M=np.load(BD+f'maskraw_{sc}.npy',allow_pickle=True).item()
    for k in R:
        n=len(R[k]); raw=[contour_half(M[k][i])[0] for i in range(n)]; fil=[R[k][i][0] for i in range(n)]; H=Hs[k][:n]
        out={}
        for tag,SS in (('raw',raw),('filtered',fil)):
            mid=n//2; Hi=np.linalg.inv(H[mid]); vals=[]
            for j in np.linspace(0,len(fil[mid])-1,40).astype(int):
                q0=cv2.perspectiveTransform(fil[mid][j].reshape(1,1,2).astype(np.float32),Hi)[0,0]
                tr=np.array([cv2.perspectiveTransform(q0.reshape(1,1,2),H[i])[0,0] for i in range(n)])
                if not((tr[:,0]>40).all() and (tr[:,0]<1880).all() and (tr[:,1]>40).all() and (tr[:,1]<1040).all()): continue
                if any(SS[i] is None for i in range(n)): continue
                d=np.array([sd(SS[i],tr[i]) for i in range(n)])
                if abs(d).max()>25: continue
                vals.append(hp(d,9)[4:-4])
            if vals: v=np.concatenate(vals); out[tag]=(np.sqrt((v**2).mean()),np.percentile(abs(v),95),len(vals))
        print(f'{sc} lake {k} | '+' | '.join(f'{t} {o[0]:.2f}/{o[1]:.2f} (n={o[2]})' for t,o in out.items()),flush=True)
