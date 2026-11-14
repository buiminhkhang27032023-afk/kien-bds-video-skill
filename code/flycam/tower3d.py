
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import numpy as np,cv2,math
from gl import *
K=np.array([[1280,0,960],[0,1280,540],[0,0,1]],float); Ki=np.linalg.inv(K)
PITCH=math.radians(27)
def R_of(p):
    r=np.array([1,0,0.]); d=np.array([0,-math.sin(p),-math.cos(p)]); f=np.array([0,math.cos(p),-math.sin(p)]); return np.stack([r,d,f])
def make_H0w(Hc):
    R=R_of(PITCH); C=np.array([0,0,Hc]); t=-R@C
    return K@np.stack([R[:,0],R[:,1],t],1)
def decomp(Mw):
    """Mw: world-plane(X,Y)->image homography; return R(3x3),t such that cam=R@[X,Y,Z]+t (Z up)"""
    M=Ki@Mw; l=1/np.linalg.norm(M[:,0]); M=M*l
    if M[2,2]<0: M=-M
    r1,r2,t=M[:,0],M[:,1],M[:,2]; r3=np.cross(r1,r2)
    U,S,Vt=np.linalg.svd(np.stack([r1,r2,r3],1)); R=U@Vt
    return R,t
TS=dict(s=1.0,x0=0.0,y0=0.0)
def proj(R,t,P):
    P=np.atleast_2d(P); c=(R@P.T).T+t; uv=(K@c.T).T; uv=uv[:,:2]/uv[:,2:3]
    uv=np.stack([(uv[:,0]-TS['x0'])*TS['s'],uv[:,1]*TS['s']+TS['y0']],1); return uv,c[:,2]
def prism_corners(cx,cy,u,v,L,Wd):
    # footprint corners CCW-ish in world (X,Y)
    return np.array([[cx,cy]+(-L/2)*u+(-Wd/2)*v,[cx,cy]+(L/2)*u+(-Wd/2)*v,[cx,cy]+(L/2)*u+(Wd/2)*v,[cx,cy]+(-L/2)*u+(Wd/2)*v])
GLASS=[(150,120,92),(158,128,98)]   # BGR muted blue-grey
def draw_prism(lay,R,t,fp,z0,z1,floors,base_col,line_col,cam_c,light=(0.4,0.2),shadeface=True,crown=False,win=True):
    """fp: 4x2 footprint; draw visible walls + roof into Lay (BGR + alpha). returns top-center uv"""
    n=len(fp); faces=[]
    for i in range(n):
        a,b=fp[i],fp[(i+1)%n]; mid=(a+b)/2; edge=b-a; nrm=np.array([edge[1],-edge[0]]); nrm/=np.linalg.norm(nrm)
        # orient outward: away from centroid
        cen=fp.mean(0)
        if np.dot(nrm,mid-cen)<0: nrm=-nrm
        vis=np.dot(nrm,cam_c[:2]-mid)*1.0 + 0*(0)  # horizontal test
        if vis>0:
            lit=0.5+0.5*np.dot(nrm,light/np.linalg.norm(light))
            faces.append((np.linalg.norm(mid-cam_c[:2]),a,b,lit))
    faces.sort(key=lambda f:-f[0])
    for _,a,b,lit in faces:
        col=np.array(base_col,float)*(0.62+0.5*lit); col=np.clip(col,0,255)
        zs=np.linspace(z0,z1,floors+1)
        pts=np.array([[*a,z0],[*b,z0],[*b,z1],[*a,z1]]); uv,_=proj(R,t,pts); lay.poly(uv,tuple(int(c) for c in col))
        if win:
            # floor bands (alternate slightly)
            for k in range(floors):
                if k%2==0:
                    q=np.array([[*a,zs[k]],[*b,zs[k]],[*b,zs[k+1]],[*a,zs[k+1]]]); u2,_=proj(R,t,q)
                    c2=np.clip(col*1.10+6,0,255); lay.poly(u2,tuple(int(c) for c in c2))
            # window columns
            L=np.linalg.norm(b-a); nc=max(2,int(L/3.2))
            for j in range(1,nc):
                f=j/nc; p=a+(b-a)*f; q=np.array([[*p,z0],[*p,z1]]); u2,_=proj(R,t,q); lay.line(u2,tuple(int(c) for c in (col*0.78)),1)
            for k in range(0,floors+1,1):
                q=np.array([[*a,zs[k]],[*b,zs[k]]]); u2,_=proj(R,t,q); lay.line(u2,tuple(int(c) for c in (col*0.72)),1)
    # roof
    rp=np.array([[*p,z1] for p in fp]); uv,_=proj(R,t,rp)
    roofcol=tuple(int(c) for c in (np.array(base_col,float)*1.12+14).clip(0,255))
    if (R@np.array([0,0,1.]))[1]<0:   # roof visible from above
        lay.poly(uv,roofcol)
        lay.line(uv,tuple(int(c) for c in (np.array(base_col,float)*0.7)),1,closed=True)
    top=proj(R,t,np.array([[*fp.mean(0),z1]]))[0][0]
    return top
