
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import cv2,numpy as np
def lowtex(gray,win=7,T=3.2):
    g=gray.astype(np.float32); mu=cv2.blur(g,(win,win)); sd=np.sqrt(np.maximum(cv2.blur(g*g,(win,win))-mu*mu,0)); return sd
def water_cand(frame,T=3.2,win=7):
    g=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY); g=cv2.GaussianBlur(g,(0,0),1.0)
    sd=lowtex(g,win); m=(sd<T).astype(np.uint8)*255
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))
    return m
if __name__=='__main__':
    im=cv2.imread((str(GM_FR) + '/s2_f0.png')); m=water_cand(im)
    n,lab=cv2.connectedComponents(m)
    print(n)
    rng=np.random.RandomState(3); col=rng.randint(60,255,(n,3)).astype(np.uint8); col[0]=0
    vis=col[lab]; out=cv2.addWeighted(im,0.5,vis,0.5,0)
    cv2.imwrite('cand.jpg',cv2.resize(out,None,fx=0.6,fy=0.6))
