
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys; sys.path.insert(0,str(GM_WORK))
from gl import *
import scipy.ndimage as ndi
BD=(str(GM_B) + '/'); BS=BD+'seg/'
FG='/usr/share/fonts/truetype/sand-box/google/'
_f={}
def FRZ(size,w=350,opsz=96,italic=False,soft=0):
    k=('fr',size,w,opsz,italic)
    if k not in _f:
        f=ImageFont.truetype(FG+('Fraunces/Fraunces-Italic-VariableFont_SOFT,WONK,opsz,wght.ttf' if italic else 'Fraunces/Fraunces-VariableFont_SOFT,WONK,opsz,wght.ttf'),int(size))
        f.set_variation_by_axes([opsz,w,soft,0]); _f[k]=f
    return _f[k]
def ITT(size,w=500):
    k=('it',size,w)
    if k not in _f:
        f=ImageFont.truetype(FG+'Inter Tight/InterTight-VariableFont_wght.ttf',int(size)); f.set_variation_by_axes([w]); _f[k]=f
    return _f[k]
# palette (RGB)
CORAL=(238,84,66); AMBER=(244,160,28); MAGENTA=(204,52,128); COBALT=(36,108,228); NAVYL=(32,52,112)
TEAL=(0,148,146); TEALF=(30,190,184); LEAF=(48,160,84); INDIGO=(92,72,214)
INK=(24,40,62); INK2=(84,98,116); CREAM=(253,250,244); WHT=(255,255,255)
# ---------- light grade
_lut=None
def grade_light(fr,warm=1.0,sat=1.10):
    global _lut
    if _lut is None:
        x=np.arange(256)/255.0
        y=1-(1-x)**1.38             # lift mids/shadows, keep whites
        y=y*0.985+0.015*x
        _lut=np.clip(y*255,0,255).astype(np.uint8)
    o=cv2.LUT(fr,_lut).astype(np.float32)
    o[...,0]*=0.975*(2-warm); o[...,2]*=1.0+0.02*warm   # warm: less blue, tiny more red
    o=np.clip(o,0,255).astype(np.uint8)
    hsv=cv2.cvtColor(o,cv2.COLOR_BGR2HSV).astype(np.float32); hsv[...,1]=np.clip(hsv[...,1]*sat,0,255); o=cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2BGR)
    bl=cv2.GaussianBlur(o,(0,0),3); o=cv2.addWeighted(o,1.28,bl,-0.28,0)   # clarity
    return o
def veil(fr,y0,y1,a0,a1,col=(255,255,255)):
    y0=int(max(0,y0)); y1=int(min(fr.shape[0],y1))
    if y1<=y0: return
    al=np.linspace(a0,a1,y1-y0,dtype=np.float32)[:,None,None]
    fr[y0:y1]=(fr[y0:y1].astype(np.float32)*(1-al)+np.array(col[::-1],np.float32)*al).astype(np.uint8)
def white_mix(fr,a,col=(255,255,255)):
    if a>0.004: fr[:]=(fr.astype(np.float32)*(1-a)+np.array(col[::-1],np.float32)*a).astype(np.uint8)
def crop_win(src,cx,wid=608):
    x0=int(round(cl(cx-wid/2,0,1920-wid))); return cv2.resize(src[:,x0:x0+wid],(W,H),interpolation=cv2.INTER_CUBIC),x0
class CropA:
    """screen = (src - (x0,0))*s ; s=1080/608 ; x0 float"""
    def __init__(s,cx,wid=608):
        s.s=1080.0/wid; s.x0=float(cl(cx-wid/2,0,1920-wid))
        s.A=np.float32([[s.s,0,-s.x0*s.s],[0,s.s,0]])
    def img(s,src): return cv2.warpAffine(src,s.A,(W,H),flags=cv2.INTER_CUBIC)
    def pts(s,P): P=np.asarray(P,float).reshape(-1,2); return np.c_[(P[:,0]-s.x0)*s.s,P[:,1]*s.s]
# ---------- text sprites
def tsp(txt,font,fill=INK,track=0,pad=4,alpha=255):
    """RGBA sprite of text with letter tracking"""
    if track==0:
        tmp=ImageDraw.Draw(Image.new('L',(1,1))); bb=tmp.textbbox((0,0),txt,font=font)
        im=Image.new('RGBA',(bb[2]-bb[0]+2*pad,bb[3]-bb[1]+2*pad),(0,0,0,0)); ImageDraw.Draw(im).text((pad-bb[0],pad-bb[1]),txt,font=font,fill=fill+(alpha,)); return im
    adv=[font.getlength(c) for c in txt]; asc,desc=font.getmetrics(); w=int(sum(adv)+track*(len(txt)-1))+2*pad; h=asc+desc+2*pad
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); x=pad
    for c,a in zip(txt,adv): d.text((x,pad),c,font=font,fill=fill+(alpha,)); x+=a+track
    return im
def shadow_of(im,blur=10,off=(0,6),op=0.22,col=(20,40,70)):
    pad=blur*3; w,h=im.width+2*pad,im.height+2*pad
    a=Image.new('L',(w,h),0); a.paste(im.split()[3],(pad,pad)); a=a.filter(ImageFilter.GaussianBlur(blur)); a=a.point(lambda v:int(v*op))
    sh=Image.new('RGBA',(w,h),col+(0,)); sh.putalpha(a); out=Image.new('RGBA',(w,h),(0,0,0,0)); out.alpha_composite(sh,(off[0],off[1])); out.alpha_composite(im,(pad,pad)); return out
def pill(title,sub=None,dot=CORAL,tsize=30,ssize=22,fill=(255,254,251),solid=None,txtcol=INK,SS=2,pad_x=26,minw=0):
    """light pill label: dot + title (+ sub)"""
    ft=ITT(tsize*SS,640); fs=ITT(ssize*SS,480); tmp=ImageDraw.Draw(Image.new('L',(1,1)))
    tb=tmp.textbbox((0,0),title,font=ft); tw,th=tb[2]-tb[0],tb[3]-tb[1]; sw=sh=0
    if sub: sb=tmp.textbbox((0,0),sub,font=fs); sw,sh=sb[2]-sb[0],sb[3]-sb[1]
    dotw=0 if (dot is None or solid) else 22*SS
    px=pad_x*SS; py=(15 if not sub else 14)*SS
    w=max(px*2+dotw+max(tw,sw),minw*SS); h=py*2+th+(sh+7*SS if sub else 0)
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); rad=h//2 if not sub else 26*SS
    d.rounded_rectangle([0,0,w-1,h-1],radius=rad,fill=(solid if solid else fill)+(236 if not solid else 255,),outline=(255,255,255,255),width=2*SS)
    x=px
    if dotw: d.ellipse([x,h//2-7*SS,x+14*SS,h//2+7*SS],fill=dot+(255,)); x+=dotw
    tc=(255,255,255) if solid else txtcol
    d.text((x-tb[0],py-tb[1]),title,font=ft,fill=tc+(255,))
    if sub: d.text((x-sb[0],py+th+7*SS-sb[1]),sub,font=fs,fill=((255,255,255) if solid else INK2)+(255,))
    im=im.resize((w//SS,h//SS),Image.LANCZOS); return shadow_of(im,8,(0,5),0.20)
def pin_nv(letter,r=20,color=INDIGO):
    SS=4; R=r*SS; w=int(R*2.6); h=int(R*3.6); im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); cx=w/2; cy=R*1.2
    d.polygon([(cx,h-4),(cx-R*0.78,cy+R*0.62),(cx+R*0.78,cy+R*0.62)],fill=color+(255,)); d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=color+(255,),outline=(255,255,255,255),width=int(2.4*SS))
    f=ITT(int(R*1.15),700); bb=d.textbbox((0,0),letter,font=f); d.text((cx-(bb[2]+bb[0])/2,cy-(bb[3]+bb[1])/2),letter,font=f,fill=(255,255,255,255))
    im=im.resize((w//SS,h//SS),Image.LANCZOS); return im
def blur_panel(fr,x0,y0,x1,y1,r=30,rad=34,alpha=0.62,col=(255,255,255),blur=16,shadow=True):
    """frosted-glass panel drawn directly onto frame (backdrop blur + white tint)"""
    x0,y0,x1,y1=int(max(0,x0)),int(max(0,y0)),int(min(W,x1)),int(min(H,y1))
    if x1<=x0 or y1<=y0: return
    pad=44; ax0,ay0,ax1,ay1=max(0,x0-pad),max(0,y0-pad),min(W,x1+pad),min(H,y1+pad)
    reg=fr[ay0:ay1,ax0:ax1].astype(np.float32)
    m=np.zeros(reg.shape[:2],np.float32); cv2.roundRect if False else None
    mm=np.zeros(reg.shape[:2],np.uint8); cv2.rectangle(mm,(x0-ax0+rad,y0-ay0),(x1-ax0-rad,y1-ay0),255,-1); cv2.rectangle(mm,(x0-ax0,y0-ay0+rad),(x1-ax0,y1-ay0-rad),255,-1)
    for cx_,cy_ in [(x0+rad,y0+rad),(x1-rad,y0+rad),(x0+rad,y1-rad),(x1-rad,y1-rad)]: cv2.circle(mm,(cx_-ax0,cy_-ay0),rad,255,-1,cv2.LINE_AA)
    m=cv2.GaussianBlur(mm,(0,0),1.0).astype(np.float32)/255
    if shadow:
        sh=cv2.GaussianBlur(mm,(0,0),16).astype(np.float32)/255*0.18; sh=np.roll(sh,10,axis=0)
        reg=reg*(1-sh[...,None]*np.array([0.9,0.8,0.7],np.float32)[None,None,:]*1.0)
    bl=cv2.GaussianBlur(reg,(0,0),blur)
    glass=bl*(1-alpha)+np.array(col[::-1],np.float32)*alpha
    reg=reg*(1-m[...,None])+glass*m[...,None]
    edge=cv2.GaussianBlur(mm,(0,0),1.2).astype(np.float32)/255-cv2.GaussianBlur(cv2.erode(mm,np.ones((5,5),np.uint8)),(0,0),1.2).astype(np.float32)/255
    reg=reg*(1-np.clip(edge,0,1)[...,None]*0.8)+255*np.clip(edge,0,1)[...,None]*0.8
    fr[ay0:ay1,ax0:ax1]=np.clip(reg,0,255).astype(np.uint8)
# ---------- boxes for overlap QA
BOXES=[]
def put(fr,sp,cx,cy,a=1.0,scale=1.0,name='',anchor='c'):
    r=paste(fr,sp,cx,cy,scale=scale,alpha=a,anchor=anchor)
    if name and a>0.5: BOXES.append((name,r,a))
    return r
def overlaps(pad=-6):
    bad=[]; B=[b for b in BOXES if b[2]>0.5]
    for i in range(len(B)):
        for j in range(i+1,len(B)):
            a,b=B[i][1],B[j][1]
            if a[0]<b[2]+pad and b[0]<a[2]+pad and a[1]<b[3]+pad and b[1]<a[3]+pad: bad.append((B[i][0],B[j][0]))
    for n,bx,a in B:
        if a>0.5 and (bx[0]<10 or bx[1]<10 or bx[2]>W-10 or bx[3]>H-10): bad.append(('OOB',n,tuple(int(v) for v in bx)))
    return bad
def casing_line(lay_c,lay_f,pts,col,th,case=4,alpha=255,closed=False,case_col=(255,255,255)):
    """white casing under coloured line: draw into two layers"""
    lay_c.line(pts,case_col,th+case*2,alpha=alpha,closed=closed); lay_f.line(pts,col,th,alpha=alpha,closed=closed)
def draw_line_sheen(fr,pts,col,th,f,t_run=None,case=4,alpha=1.0,sheen=True,headlen=170):
    """progressively revealed line with white casing, soft shadow, and bright 'comet' head. pts in screen px"""
    P=np.asarray(pts,float)
    if f<=0 or len(P)<2: return
    Q=partial(P,min(f,1.0))
    c=Lay(); c.line(Q,(255,255,255),th+case*2); c.glow_comp(fr,blur=0,gain=0,shadow=6) if False else None
    sh=cv2.GaussianBlur(c.a,(0,0),7).astype(np.float32)/255*0.22*alpha; fr[:]=(fr.astype(np.float32)*(1-sh[...,None]*np.array([1,0.9,0.8],np.float32))).astype(np.uint8)
    c.comp(fr,0.92*alpha)
    l=Lay(); l.line(Q,col,th); 
    # glow
    g=cv2.GaussianBlur(l.a,(0,0),9).astype(np.float32)/255*0.5*alpha; gc=np.array(col[::-1],np.float32)
    fr[:]=(fr.astype(np.float32)*(1-g[...,None])+gc*g[...,None]).astype(np.uint8); l.comp(fr,alpha)
    if sheen and f<1.0:
        seg=np.hypot(*(Q[1:]-Q[:-1]).T); L=seg.sum()
        if L>10:
            a0=max(0,L-headlen); sub=[]; acc=0
            for i in range(len(seg)):
                if acc+seg[i]>=a0: sub.append((i,acc))
                acc+=seg[i]
            n=len(sub)
            for k,(i,acc0) in enumerate(sub):
                w_=(k+1)/n; ll=Lay(); ll.line(Q[i:i+2],(255,255,255),max(2,th-3)); ll.comp(fr,0.85*w_*w_*alpha)
            hh=Lay(); hh.circle(Q[-1],th*0.9,(255,255,255)); hh.glow_comp(fr,blur=8,gain=0.8)
