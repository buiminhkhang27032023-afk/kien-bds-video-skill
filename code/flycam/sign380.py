
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys; sys.path.insert(0,str(GM_WORK))
from gl import *
import numpy as np,cv2
T0,D=13.2,6.0
prev=(707,798); rows=[]
for i,fr in enumerate(src_frames('0380',T0,D)):
    g=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY); hsv=cv2.cvtColor(fr,cv2.COLOR_BGR2HSV)
    m=((g>195)&(hsv[...,1]<70)).astype(np.uint8)*255
    roi=np.zeros_like(m); cx,cy=prev; roi[int(cy-45):int(cy+45),int(cx-75):int(cx+75)]=255
    m&=roi
    d=cv2.dilate(m,np.ones((9,9),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(d)
    if n<2: rows.append([i/30]+[np.nan]*5); continue
    k=1+np.argmax(st[1:,4]); ys,xs=np.nonzero((lab==k)&(m>0))
    x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max(); prev=((x0+x1)/2,(y0+y1)/2)
    rows.append([i/30,x0,x1,y0,y1,len(xs)])
rows=np.array(rows); np.save('sign380_raw.npy',rows)
for r in rows[::15]: print(np.round(r,1))
print('nan',np.isnan(rows[:,1]).sum())
