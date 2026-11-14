
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import cv2,numpy as np
from wm import water_cand
def smooth_closed(P,step=3.0,sig=2.5):
    P=np.asarray(P,float); 
    if len(P)<8: return P
    Q=np.vstack([P,P[:1]]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; L=d[-1]
    n=max(int(L/step),12); s=np.linspace(0,L,n,endpoint=False)
    R=np.c_[np.interp(s,d,Q[:,0]),np.interp(s,d,Q[:,1])]
    k=int(sig*3)+1; g=np.exp(-0.5*(np.arange(-k,k+1)/sig)**2); g/=g.sum()
    Rp=np.vstack([R[-k:],R,R[:k]]); out=np.c_[np.convolve(Rp[:,0],g,'valid'),np.convolve(Rp[:,1],g,'valid')]
    return out
class WaterTracker:
    """per-frame water segmentation in source coords, guided by seeds warped with H(frame0->frame i), EMA-stabilised"""
    def __init__(self,seeds,size,ema=0.5,grow=3,min_area=800):
        self.seeds=seeds; self.W,self.H=size; self.ema=ema; self.grow=grow; self.P={}; self.prevH=None; self.min_area=min_area
    def step(self,frame,Hi):
        cand=water_cand(frame); n,lab=cv2.connectedComponents(cand)
        out={}
        for k,sd in self.seeds.items():
            p=cv2.perspectiveTransform(np.float32([[sd]]),Hi)[0,0]; x,y=int(round(p[0])),int(round(p[1]))
            m=np.zeros_like(cand)
            if 0<=x<self.W and 0<=y<self.H:
                l=lab[y,x]
                if l==0:  # search neighbourhood
                    r=25; sub=lab[max(0,y-r):y+r+1,max(0,x-r):x+r+1]; ls=sub[sub>0]
                    l=np.bincount(ls).argmax() if len(ls) else 0
                if l>0: m=(lab==l).astype(np.uint8)*255
            mf=m.astype(np.float32)/255
            if k in self.P and self.prevH is not None:
                rel=Hi@np.linalg.inv(self.prevH); pw=cv2.warpPerspective(self.P[k],rel,(self.W,self.H)); mf=self.ema*mf+(1-self.ema)*pw
            self.P[k]=mf; mb=(mf>0.5).astype(np.uint8)*255
            if self.grow: mb=cv2.dilate(mb,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*self.grow+1,)*2))
            out[k]=mb
        self.prevH=Hi.copy(); return out
def contours_of(mb,border=6,minlen=60,sig=2.5):
    """returns list of closed contour arrays (smoothed) with border runs removed -> list of runs (open polylines)"""
    cs,_=cv2.findContours(mb,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    if not cs: return [],None
    c=max(cs,key=cv2.contourArea); P=c[:,0,:].astype(float)
    S=smooth_closed(P,3.0,sig); return S,c
def runs_without_border(S,W,H,b=5):
    on=(S[:,0]>b)&(S[:,0]<W-1-b)&(S[:,1]>b)&(S[:,1]<H-1-b)
    if on.all(): return [np.vstack([S,S[:1]])]
    if not on.any(): return []
    k=np.argmin(on); S=np.roll(S,-k,axis=0); on=np.roll(on,-k); runs=[];cur=[]
    for p,o in zip(S,on):
        if o: cur.append(p)
        else:
            if len(cur)>3: runs.append(np.array(cur))
            cur=[]
    if len(cur)>3: runs.append(np.array(cur))
    return runs
