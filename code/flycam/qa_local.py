
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import numpy as np,cv2,sys
from gl import src_frames
def frames(c,t0,dur,idx):
    out={}
    for i,fr in enumerate(src_frames(c,t0,dur)):
        if i in idx: out[i]=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY)
        if i>=max(idx): break
    return out
def local_err(g0,gi,Hi,roi,npts=80,ps=25,sr=22):
    h,w=g0.shape; mask=np.zeros_like(g0); x0,y0,x1,y1=roi; mask[y0:y1,x0:x1]=255
    pts=cv2.goodFeaturesToTrack(g0,npts,0.01,25,mask=mask)
    if pts is None: return None
    wi=cv2.warpPerspective(gi,np.linalg.inv(Hi),(w,h),flags=cv2.INTER_CUBIC)  # frame i in frame0 coords
    errs=[]
    for p in pts[:,0,:]:
        x,y=int(p[0]),int(p[1])
        if x-ps-sr<0 or y-ps-sr<0 or x+ps+sr>=w or y+ps+sr>=h: continue
        T=g0[y-ps:y+ps+1,x-ps:x+ps+1]; S=wi[y-ps-sr:y+ps+sr+1,x-ps-sr:x+ps+sr+1]
        if T.std()<8: continue
        r=cv2.matchTemplate(S,T,cv2.TM_CCOEFF_NORMED); _,mx,_,loc=cv2.minMaxLoc(r)
        if mx<0.75: continue
        errs.append(np.hypot(loc[0]-sr,loc[1]-sr))
    return np.array(errs)
if __name__=='__main__':
    cfgs={'0372':('0372',11.5,9.0,(380,520,1900,1060),['H_0372_11.5.npy','H3_372.npy'],[90,180,268]),
          '0369':('0369',0.3,9.8,(40,250,1040,1850),['H_0369_long.npy','H3_369.npy'],[100,200,290]),
          '0380':('0380',1.0,3.5,(150,500,1900,1060),['H_0380.npy','H3_380.npy'],[35,70,104])}
    for k,(c,t0,d,roi,files,idx) in cfgs.items():
        fr=frames(c,t0,d,[0]+idx); g0=fr[0]
        for f in files:
            Hs=np.load((str(GM_WORK) + '/')+f); res=[]
            for i in idx:
                e=local_err(g0,fr[i],Hs[i],roi); res.append((i,len(e),round(float(np.median(e)),1),round(float(np.percentile(e,90)),1)) if e is not None and len(e) else (i,0))
            print(k,f,'(frame,n,median,p90 px):',res)
