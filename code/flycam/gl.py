
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import cv2,numpy as np,math,subprocess,glob,json,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1080,1920,30
SRC=(str(SRC_DIR) + '/')
WK=(str(GM_WORK) + '/')
FD='/usr/share/fonts/truetype/sand-box/google/Be Vietnam Pro/'
_fc={}
def PH(s): 
    k=('ph',s)
    if k not in _fc: _fc[k]=ImageFont.truetype(WK+'PhuduBlack.ttf',int(s))
    return _fc[k]
def BV(w,s):
    k=(w,s)
    if k not in _fc: _fc[k]=ImageFont.truetype(FD+f'BeVietnamPro-{w}.ttf',int(s))
    return _fc[k]
WHITE=(255,255,255); YEL=(255,214,64); NAVY=(14,22,34); GOLD=(222,190,120); IVORY=(236,226,204); COPPER=(206,150,104); CYAN=(104,206,210); LAKE=(126,190,186)
# ---- easing
def cl(x,a=0,b=1): return max(a,min(b,x))
def prog(t,t0,d): return cl((t-t0)/d)
def e_out3(x): return 1-(1-x)**3
def e_in3(x): return x**3
def e_io(x): return x*x*(3-2*x)
def e_io5(x): return x*x*x*(x*(6*x-15)+10)
def e_back(x,s=1.7): x=x-1; return x*x*((s+1)*x+s)+1
def e_elastic(x):
    if x<=0: return 0
    if x>=1: return 1
    return 1-math.exp(-7*x)*math.cos(11*x)*(1-x*0.0)
def lerp(a,b,t): return a+(b-a)*t
# ---- sprites
def text_rgba(txt,font,fill=WHITE,stroke=0,stroke_fill=(8,10,14),shadow=0,pad=None,ext=0,ext_col=(40,28,30),outer=0,outer_col=(255,255,255)):
    """returns RGBA PIL image (tight) ; supports 3D extrusion(ext px down) and outer white outline"""
    pad=pad if pad is not None else int(stroke+outer+ext+shadow+8)
    tmp=ImageDraw.Draw(Image.new('L',(1,1))); bb=tmp.textbbox((0,0),txt,font=font,stroke_width=int(stroke+outer))
    w,h=bb[2]-bb[0]+2*pad,bb[3]-bb[1]+2*pad+ext
    im=Image.new('RGBA',(w,h),(0,0,0,0)); ox,oy=pad-bb[0],pad-bb[1]
    def d(layer,off,fillc,sw,strokec):
        ImageDraw.Draw(layer).text((ox+off[0],oy+off[1]),txt,font=font,fill=fillc,stroke_width=sw,stroke_fill=strokec)
    if shadow:
        sh=Image.new('RGBA',(w,h),(0,0,0,0)); d(sh,(0,shadow+ext),(0,0,0,150),int(stroke+outer),(0,0,0,150)); sh=sh.filter(ImageFilter.GaussianBlur(shadow*0.8)); im=Image.alpha_composite(im,sh)
    if outer:
        for k in range(ext,-1,-1) if ext else [0]:
            L=Image.new('RGBA',(w,h),(0,0,0,0)); d(L,(0,k),outer_col+(255,),int(outer+stroke),outer_col+(255,)); im=Image.alpha_composite(im,L)
    if ext:
        for k in range(ext,0,-1):
            L=Image.new('RGBA',(w,h),(0,0,0,0)); d(L,(0,k),ext_col+(255,),int(stroke),ext_col+(255,)); im=Image.alpha_composite(im,L)
    L=Image.new('RGBA',(w,h),(0,0,0,0)); d(L,(0,0),fill+(255,),int(stroke),stroke_fill+(255,)); im=Image.alpha_composite(im,L)
    return im
def rich_text(parts,font,stroke=4,stroke_fill=(8,10,14),shadow=6,gap=0):
    """parts: [(text,color)] on one line -> RGBA"""
    ims=[text_rgba(t,font,c,stroke,stroke_fill,shadow) for t,c in parts]
    w=sum(i.width for i in ims)+gap*(len(ims)-1); h=max(i.height for i in ims)
    out=Image.new('RGBA',(w,h),(0,0,0,0)); x=0
    for i in ims: out.alpha_composite(i,(x,(h-i.height)//2)); x+=i.width+gap
    return out
def to_np(im): return np.array(im)  # RGBA uint8 (RGB order)
def paste(frame,rgba,cx,cy,scale=1.0,alpha=1.0,rot=0,anchor='c',srgb=True):
    """alpha-composite RGBA(PIL or np, RGB order) onto BGR frame centered at (cx,cy)"""
    if isinstance(rgba,Image.Image): a=np.array(rgba)
    else: a=rgba
    if scale!=1.0 or rot:
        h,w=a.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),rot,scale)
        cs,sn=abs(M[0,0]),abs(M[0,1]); nw,nh=int(h*sn+w*cs),int(h*cs+w*sn); M[0,2]+=nw/2-w/2; M[1,2]+=nh/2-h/2
        a=cv2.warpAffine(a,M,(nw,nh),flags=cv2.INTER_AREA if scale<1 else cv2.INTER_LINEAR,borderValue=(0,0,0,0))
    h,w=a.shape[:2]
    if anchor=='c': x0,y0=int(round(cx-w/2)),int(round(cy-h/2))
    elif anchor=='tl': x0,y0=int(round(cx)),int(round(cy))
    elif anchor=='tr': x0,y0=int(round(cx-w)),int(round(cy))
    elif anchor=='bc': x0,y0=int(round(cx-w/2)),int(round(cy-h))
    elif anchor=='tc': x0,y0=int(round(cx-w/2)),int(round(cy))
    elif anchor=='lc': x0,y0=int(round(cx)),int(round(cy-h/2))
    elif anchor=='rc': x0,y0=int(round(cx-w)),int(round(cy-h/2))
    fh,fw=frame.shape[:2]
    xa,ya,xb,yb=max(x0,0),max(y0,0),min(x0+w,fw),min(y0+h,fh)
    if xa>=xb or ya>=yb: return (x0,y0,x0+w,y0+h)
    s=a[ya-y0:yb-y0,xa-x0:xb-x0]; al=(s[...,3:4].astype(np.float32)/255.0)*alpha
    roi=frame[ya:yb,xa:xb].astype(np.float32); col=s[...,2::-1].astype(np.float32)
    frame[ya:yb,xa:xb]=(roi*(1-al)+col*al).astype(np.uint8)
    return (x0,y0,x0+w,y0+h)
class Lay:
    """vector overlay: BGR color + alpha, composited once"""
    def __init__(s,h=H,w=W): s.c=np.zeros((h,w,3),np.uint8); s.a=np.zeros((h,w),np.uint8); s.h,s.w=h,w
    def line(s,pts,col,th,alpha=255,closed=False):
        p=np.round(np.array(pts)*16).astype(np.int32).reshape(-1,1,2)
        cv2.polylines(s.c,[p],closed,col[::-1],int(th),cv2.LINE_AA,4); cv2.polylines(s.a,[p],closed,int(alpha),int(th),cv2.LINE_AA,4)
    def poly(s,pts,col,alpha=255):
        p=np.round(np.array(pts)*16).astype(np.int32).reshape(-1,1,2)
        cv2.fillPoly(s.c,[p],col[::-1],cv2.LINE_AA,4); cv2.fillPoly(s.a,[p],int(alpha),cv2.LINE_AA,4)
    def circle(s,c,r,col,th=-1,alpha=255):
        cv2.circle(s.c,(int(c[0]*16),int(c[1]*16)),int(r*16),col[::-1],th if th<0 else int(th),cv2.LINE_AA,4)
        cv2.circle(s.a,(int(c[0]*16),int(c[1]*16)),int(r*16),int(alpha),th if th<0 else int(th),cv2.LINE_AA,4)
    def glow_comp(s,frame,blur=14,gain=0.9,shadow=0):
        """composite: optional drop shadow, soft glow, then crisp"""
        if shadow:
            sh=cv2.GaussianBlur(s.a,(0,0),shadow); fa=(sh.astype(np.float32)/255*0.55)[...,None]
            frame[:]=(frame.astype(np.float32)*(1-fa)).astype(np.uint8)
        if blur:
            ga=cv2.GaussianBlur(s.a,(0,0),blur).astype(np.float32)/255*gain; gc=cv2.GaussianBlur(s.c,(0,0),blur).astype(np.float32)
            gc=gc/np.maximum(ga[...,None]/gain,1e-3)*1.0
            fa=np.clip(ga,0,1)[...,None]; frame[:]=(frame.astype(np.float32)*(1-fa)+np.clip(gc,0,255)*fa).astype(np.uint8)
        s.comp(frame)
    def comp(s,frame,alpha=1.0):
        al=(s.a.astype(np.float32)/255*alpha)[...,None]
        frame[:]=(frame.astype(np.float32)*(1-al)+s.c.astype(np.float32)*al).astype(np.uint8)
def dashed(pts,on,off,upto=1.0,offset=0):
    """yield dash segments along polyline up to fraction"""
    P=np.array(pts,float); seg=np.hypot(*(P[1:]-P[:-1]).T); L=seg.sum(); lim=L*upto; out=[]; d=-offset; cum=0
    for i in range(len(P)-1):
        a,b=P[i],P[i+1]; sl=seg[i]
        while d<cum+sl:
            s0=max(d,cum); s1=min(d+on,cum+sl,lim)
            if s0>=lim: return out
            if s1>s0: out.append((a+(b-a)*(s0-cum)/sl,a+(b-a)*(s1-cum)/sl))
            d+=on+off
        cum+=sl
    return out
def partial(pts,frac):
    P=np.array(pts,float)
    if frac>=1: return P
    seg=np.hypot(*(P[1:]-P[:-1]).T); L=seg.sum()*frac; out=[P[0]]; c=0
    for i in range(len(seg)):
        if c+seg[i]<=L: out.append(P[i+1]); c+=seg[i]
        else: out.append(P[i]+(P[i+1]-P[i])*(L-c)/seg[i]); break
    return np.array(out)
def poly_perim_partial(P,frac):
    P=np.vstack([P,P[:1]]); return partial(P,frac)
# ---- video IO
def src_frames(c,t0,dur,vf=None,w=None,h=None):
    W0,H0=(1080,1920) if c=='0369' else (1920,1080)
    fn=glob.glob(SRC+f'DJI_*_{c}_D.MP4')[0]
    vfs=f'fps={FPS}'+(','+vf if vf else '')
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(t0),'-t',str(dur),'-i',fn,'-vf',vfs,'-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE,bufsize=10**8)
    w=w or W0; h=h or H0
    while True:
        b=p.stdout.read(w*h*3)
        if len(b)<w*h*3: break
        yield np.frombuffer(b,np.uint8).reshape(h,w,3).copy()
    p.kill()
class Out:
    def __init__(s,name,crf=15):
        s.name=name; s.p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf',str(crf),'-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',f'{str(GM_SEG)}/{name}.mp4'],stdin=subprocess.PIPE); s.n=0
    def write(s,fr):
        assert fr.shape==(H,W,3); s.p.stdin.write(fr.tobytes()); s.n+=1
    def close(s): s.p.stdin.close(); s.p.wait()
def vignette(frame,k=0.45):
    h,w=frame.shape[:2]
    if not hasattr(vignette,'m') or vignette.m.shape[:2]!=(h,w):
        y,x=np.mgrid[0:h,0:w].astype(np.float32); r=np.sqrt(((x-w/2)/(w/2))**2+((y-h/2)/(h/2))**2)/1.414; vignette.m=(1-k*np.clip(r,0,1)**2.2)[...,None]
    frame[:]=(frame*vignette.m).astype(np.uint8)
def shade_grad(frame,y0,y1,a0,a1):
    """vertical dark gradient overlay between y0..y1 from alpha a0 to a1"""
    y0=int(max(0,y0)); y1=int(min(frame.shape[0],y1))
    if y1<=y0: return
    al=np.linspace(a0,a1,y1-y0,dtype=np.float32)[:,None,None]
    frame[y0:y1]=(frame[y0:y1].astype(np.float32)*(1-al)+np.array([14,10,8],np.float32)*al).astype(np.uint8)
def tint(frame,sat=0.9,bright=1.0,warm=0):
    hsv=cv2.cvtColor(frame,cv2.COLOR_BGR2HSV).astype(np.float32); hsv[...,1]*=sat; hsv[...,2]=np.clip(hsv[...,2]*bright,0,255)
    frame[:]=cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2BGR)
def blurbg(src,dark=0.45):
    sm=cv2.resize(src,(96,54) if src.shape[1]>src.shape[0] else (54,96),interpolation=cv2.INTER_AREA); sm=cv2.GaussianBlur(sm,(0,0),2)
    return sm
def title_line(parts,size,ext=12,outer=6,stroke=3,face_edge=(10,12,18),ext_col=(36,44,66),outer_col=(250,246,238),track=0):
    f=PH(size); pad=outer+stroke+4
    adv=[f.getlength(t) for t,_ in parts]; tw=int(sum(adv))+track*(len(parts)-1)
    asc,desc=f.getmetrics(); w=tw+2*pad; h=asc+desc+2*pad+ext
    def layer(off,fillf,sw,sc):
        L=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(L); x=pad
        for (t,c),a in zip(parts,adv):
            d.text((x,pad+off),t,font=f,fill=fillf(c)+(255,),stroke_width=sw,stroke_fill=sc+(255,)); x+=a+track
        return L
    im=Image.new('RGBA',(w,h),(0,0,0,0))
    for k in range(ext,-1,-1): im.alpha_composite(layer(k,lambda c:outer_col,outer+stroke,outer_col))
    for k in range(ext,0,-1): im.alpha_composite(layer(k,lambda c:ext_col,stroke,ext_col))
    im.alpha_composite(layer(0,lambda c:c,stroke,face_edge))
    return im
