
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys; sys.argv=['x']
import numpy as np,cv2
from jitter import *
from smoothH import *
import v2,v3,seg1
from track import decode_gray
from track import decode_gray
W=(str(GM_WORK) + '/')
print('=== overlay point jitter (px/frame, source px; RMS / p95), high-passed ===',flush=True)
G=np.load('/tmp/G372.npy')
H4=np.load(W+'H4_372.npy'); Hn=np.load(W+'H6_372n.npy'); Hf=np.load(W+'H6_372f.npy')
pts_far={'VD3 line a':tuple(v3.VD3c[2]),'VD3 line b':tuple(v3.VD3c[5]),'VD3 line c':tuple(v3.VD3c[8]),'A->VD end':(1650,296)}
pts_near={'lot front':(1000,862),'lot back':(1050,503),'pin C':v2.PINS_B['C'],'pin B':v2.PINS_B['B'],'pin A':v2.PINS_B['A']}
def run(tag,Hs,pts):
    r=jitter_points(G,Hs,pts)
    for k,v in r.items(): print(f'0372 | {k:12s} | {tag} | rms {v[0]:.2f} p95 {v[1]:.2f}' if v else f'{k} none',flush=True)
run('v3',H4,pts_far); run('v4',Hf,pts_far); run('v3',H4,pts_near); run('v4',Hn,pts_near)
del G
G9=decode_gray('0369',0.3,9.8,30,1.0)
H49=np.load(W+'H4_369.npy'); H69=np.load(W+'H6_369.npy')
import seg1
pts9={'lot top':(620,205),'lot right':(1075,1090),'lot bot-left':(60,1775),'pin B':v2.PINS_A['B'],'pin A':v2.PINS_A['A'],'pin C':v2.PINS_A['C']}
def run9(tag,Hs):
    r=jitter_points(G9,Hs,pts9,r=120)
    for k,v in r.items(): print(f'0369 | {k:12s} | {tag} | rms {v[0]:.2f} p95 {v[1]:.2f}' if v else f'{k} none',flush=True)
run9('v3',H49); run9('v4',H69)
del G9
G8=decode_gray('0380',1.0,3.5,30,1.0)
H38=np.load(W+'H3_380.npy'); H68=np.load(W+'H6_380.npy')
pts8={'road a':tuple(v2.ROAD[1]),'road b':tuple(v2.ROAD[3]),'road c':tuple(v2.ROAD[5])}
for tag,Hs in (('v3',H38),('v4',H68)):
    r=jitter_points(G8,Hs,pts8,r=120)
    for k,v in r.items(): print(f'0380 | {k:12s} | {tag} | rms {v[0]:.2f} p95 {v[1]:.2f}' if v else f'{k} none',flush=True)
