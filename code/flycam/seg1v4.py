
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys; from gl import *; from track import *
T0,DUR=0.3,4.3
POLY=np.float32([(110,215),(620,205),(830,335),(905,560),(985,900),(1075,1090),(1075,1760),(60,1775),(70,1100),(95,600)])
def get_H():
    fn=WK+'H6_369.npy'
    if os.path.exists(fn): return np.load(fn)[:129]
    H,info,G=track('0369',T0,DUR,lambda h,w:np.full((h,w),255,np.uint8))
    np.save(fn,H); print('seg1 track inl/corr',np.median([x[1] for x in info]),np.median([x[3] for x in info]),max(x[3] for x in info)); return H
def build_title():
    L1=title_line([('GAMUDA',WHITE)],150,ext=14,outer=7,track=6)
    L2=title_line([('CENTRAL ',YEL),('PARK',WHITE)],122,ext=12,outer=6)
    A=title_line([('2.605 ',YEL),('CĂN',WHITE)],150,ext=12,outer=6)
    B=title_line([('3 TOÀ ',WHITE),('× ',YEL),('40 TẦNG',WHITE)],88,ext=10,outer=5)
    return L1,L2,A,B
def main():
    H=get_H(); n=len(H); A,B2,A2,B=build_title(); out=Out('s1v4_hook'); ev=[]
    fs=src_frames('0369',T0,DUR); 
    for i,fr in enumerate(fs):
        if i>=n: break
        t=i/FPS; Hi=H[i]
        tint(fr,0.92,1.02); shade_grad(fr,0,950,0.55,0.0); shade_grad(fr,1500,1920,0.0,0.45)
        # outline
        fp=e_io(prog(t,0.9,1.9)); 
        if fp>0:
            P=cv2.perspectiveTransform(POLY.reshape(-1,1,2),Hi).reshape(-1,2)
            lay=Lay(); lay.poly(P,(255,214,64),alpha=int(22*e_out3(prog(t,0.55,1.5)))) if fp>0.02 else None
            Q=poly_perim_partial(P,fp); lay.line(Q,(255,214,64),7,255)
            lay.glow_comp(fr,blur=16,gain=0.95,shadow=6)
            if fp>=1: lay2=Lay(); lay2.line(np.vstack([P,P[:1]]),(255,236,170),3); lay2.comp(fr,0.9)
        # title
        for k,(im,y0,t0_) in enumerate([(A,215,0.0),(B2,345,0.25),(A2,540,1.25),(B,672,1.5)]):
            x=prog(t,t0_,0.5)
            if x<=0 or t>3.7: continue
            sc=0.4+0.6*e_back(x,2.0); paste(fr,im,W/2,y0,scale=sc,alpha=cl(x*4))
        # stat label tracked at bottom of lot
        if t>2.7:
            x=prog(t,2.7,0.5); P0=cv2.perspectiveTransform(np.float32([[[540,1640]]]),Hi)[0,0]
            lb=text_rgba('LÔ ĐẤT 36.488 m²',PH(50),WHITE,stroke=5,stroke_fill=(10,12,18),shadow=6)
            paste(fr,lb,P0[0],P0[1],scale=0.6+0.4*e_back(x),alpha=cl(x*3))
        out.write(fr)
    out.close(); json.dump(dict(frames=out.n,sfx=[(0.0,'boom'),(0.25,'pop'),(1.25,'pop'),(1.5,'pop'),(2.7,'ding')]),open(WK+'ev_s1v4.json','w'))
if __name__=='__main__': main()
