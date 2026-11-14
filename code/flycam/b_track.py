
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys; w=sys.argv[1]; sys.argv=['x']
import numpy as np,cv2,subprocess,glob,json
from track2 import track_m
from track3 import track_band,band_mask
from smoothH import smooth_H,anchors_of
import v3,v2
BW=(str(GM_B) + '/'); WK=(str(GM_WORK) + '/')
S=(str(SRC_DIR) + '/')
def frame(c,t):
    fn=glob.glob(S+f'DJI_*_{c}_D.MP4')[0]; subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',fn,'-frames:v','1','/tmp/bf_%s.png'%c]); return cv2.imread('/tmp/bf_%s.png'%c)
if w=='A':   # 0377
    T0,D=0.2,5.8
    def mk(h,wd): m=np.zeros((h,wd),np.uint8); m[int(h*0.15):,:]=255; return m
    H,info,G=track_m('0377',T0,D,mk); nm=[x[3] for x in info[:-1]]
    np.save(BW+'HA_raw.npy',H); print('A',len(H),min(nm),np.median(nm),info[-1])
    # camera motion extent
    c=np.array([cv2.perspectiveTransform(np.float32([[[960,540]]]),h)[0,0] for h in H]); print('centre motion px',c.min(0),c.max(0))
if w=='B':   # 0373
    T0,D=1.0,7.0
    VD=np.float32([(480,236),(573,252),(720,268),(800,290),(900,310),(1000,332),(1067,352),(1140,368),(1200,375),(1300,398),(1400,418),(1500,432),(1600,445),(1733,473),(1867,497),(1920,508)])
    NEAR=np.float32([(350,650),(560,610),(800,625),(1080,700),(1190,900),(1000,1050),(520,1050),(300,900)])
    np.save(BW+'B_VD.npy',VD); np.save(BW+'B_NEAR.npy',NEAR)
    Hf,info,G=track_band('0373',T0,D,band_mask(VD,(1920,1080),width=100) ); nm=[x[3] for x in info[:-1]]; print('Bf',len(Hf),min(nm),np.median(nm),info[-1],flush=True)
    np.save(BW+'HB_far_raw.npy',Hf)
    m=np.zeros((540,960),np.uint8); cv2.fillPoly(m,[np.int32(NEAR*0.5)],255)
    Hn,info,G=track_band('0373',T0,D,m,G=G); nm=[x[3] for x in info[:-1]]; print('Bn',len(Hn),min(nm),np.median(nm),info[-1])
    np.save(BW+'HB_near_raw.npy',Hn)
if w=='C':   # 0372 lot
    T0,D=4.8,5.5
    ref=frame('0372',11.5); cur=frame('0372',T0)
    g0=cv2.cvtColor(ref,cv2.COLOR_BGR2GRAY); g1=cv2.cvtColor(cur,cv2.COLOR_BGR2GRAY)
    m=np.zeros_like(g0); cv2.fillPoly(m,[np.int32(v3.LOT372)],255); m=cv2.dilate(m,np.ones((61,61),np.uint8))
    s=cv2.SIFT_create(6000); k0,d0=s.detectAndCompute(g0,m); k1,d1=s.detectAndCompute(g1,None)
    mt=cv2.BFMatcher().knnMatch(d0,d1,k=2); good=[a for a,b in mt if a.distance<0.7*b.distance]
    p0=np.float32([k0[a.queryIdx].pt for a in good]); p1=np.float32([k1[a.trainIdx].pt for a in good])
    Hm,inl=cv2.findHomography(p0,p1,cv2.RANSAC,3.0); print('Hm inliers',int(inl.sum()),len(good))
    LOT=cv2.perspectiveTransform(v3.LOT372.reshape(-1,1,2),Hm).reshape(-1,2); np.save(BW+'C_LOT.npy',LOT)
    PINS={k:cv2.perspectiveTransform(np.float32([[p]]),Hm)[0,0] for k,p in v2.PINS_B.items()}; json.dump({k:v.tolist() for k,v in PINS.items()},open(BW+'C_PINS.json','w'))
    Hn,info,G=track_band('0372',T0,D,band_mask(LOT.astype(np.float32),(1920,1080),width=80)); nm=[x[3] for x in info[:-1]]; print('C',len(Hn),min(nm),np.median(nm),info[-1])
    np.save(BW+'HC_raw.npy',Hn)
