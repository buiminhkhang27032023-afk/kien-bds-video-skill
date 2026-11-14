
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys; sys.path.insert(0,str(GM_WORK))
from gl import *
import numpy as np,cv2
T0,D=11.0,6.5
prev=None; rows=[]
for i,fr in enumerate(src_frames('0381',T0,D)):
    hsv=cv2.cvtColor(fr,cv2.COLOR_BGR2HSV); h,s,v=hsv[...,0],hsv[...,1],hsv[...,2]
    m=(((h<9)|(h>170))&(s>70)&(v>80)).astype(np.uint8)*255
    roi=np.zeros_like(m)
    if prev is None: roi[540:700,560:1300]=255
    else:
        cx,cy=prev; roi[int(cy-70):int(cy+70),int(cx-330):int(cx+330)]=255
    m&=roi
    d=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_RECT,(41,11)))
    n,lab,st,_=cv2.connectedComponentsWithStats(d); k=1+np.argmax(st[1:,4])
    ys,xs=np.nonzero((lab==k)&(m>0)); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    prev=((x0+x1)/2,(y0+y1)/2); rows.append([i/30,x0,x1,y0,y1,len(xs)])
rows=np.array(rows); np.save('sign381_raw.npy',rows)
for r in rows[::15]: print(np.round(r,1))
if len(rows)>0: cv2.imwrite('/tmp/cs/last381.png',fr)
