
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys; sys.path.insert(0,str(GM_WORK)); sys.path.insert(0,str(GM_B))
from bl import *
import seg4 as S4
J17=json.load(open(BD+'base17L.json')); J18=json.load(open(BD+'base18L.json'))
_B={}
def base(z):
    if z not in _B:
        im=cv2.imread(BD+f'base{z}L.png'); _B[z]={1.0:im}
        _B[z][0.5]=cv2.resize(im,None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA)
        _B[z][0.25]=cv2.resize(_B[z][0.5],None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA)
    return _B[z]
Z17=17
def wpx17(lat,lon):
    n=256*2**Z17; return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
MPP17=156543.03*math.cos(math.radians(20.96))/2**17
class MCam:
    def __init__(s,c,mpp,rot):
        s.cx,s.cy=wpx17(*c); s.k=MPP17/mpp; s.mpp=mpp; s.r=math.radians(rot); s.R=np.array([[math.cos(s.r),-math.sin(s.r)],[math.sin(s.r),math.cos(s.r)]])
    def p(s,lat,lon):
        x,y=wpx17(lat,lon); v=s.R@np.array([(x-s.cx)*s.k,(y-s.cy)*s.k]); return v+[W/2,H/2]
    def P(s,pts): return np.array([s.p(a,b) for a,b in pts])
def render_base(cam):
    # choose z
    if cam.mpp<1.05: z=18; J=J18; zf=2.0
    else: z=17; J=J17; zf=1.0
    kk=cam.k/zf    # screen px per base px
    lvl=1.0 if kk>=0.7 else (0.5 if kk>=0.36 else 0.25)
    img=base(z)[lvl]; sc=lvl
    # base px (level) -> world17 : (bx/lvl + ox)/zf
    # screen = R*(k*(w - c)) + C ; w17 = (bx/sc+ox)/zf
    a=cam.k/zf/sc   # screen px per level px
    # linear part M=R*a ; offset t = C + R*k*((ox/zf) - c) 
    M=cam.R*a; off=np.array([W/2,H/2])+cam.R@(cam.k*(np.array([J['ox']/zf-cam.cx,J['oy']/zf-cam.cy])))
    A=np.hstack([M,off.reshape(2,1)]).astype(np.float32)
    return cv2.warpAffine(img,A,(W,H),flags=cv2.INTER_LINEAR if a<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
# --- geometry
PARK=json.load(open(BD+'park_ways.json')); PARKA=PARK['702651470']; PARKB=PARK['770299553']
LK_W=S4.d['702672001']['pts']; LK_N=S4.d['177322598']['pts']; LK_W2=S4.d['702672000']['pts']
LAKES_B=[LK_W,LK_W2,LK_N]
HH2=S4.HH2; T=S4.T; NN=S4.NN; PV=S4.PV; QLP=S4.QLP; TAMP=S4.TAMP
ROUTE=S4.route
CEN=S4.CEN
def cen_of(pts): a=np.array(pts); return (a[:,0].mean(),a[:,1].mean())
# camera keyframes (t,(lat,lon),mpp,rot)
CAMK=[(0.0,(20.9594,105.8601),0.60,-5),(1.7,(20.9598,105.8603),0.74,-3),(3.6,(20.9622,105.8598),1.50,0),(5.2,(20.9632,105.8650),2.05,3),(7.6,(20.9634,105.8470),2.30,2),(99,(20.9634,105.8470),2.30,2)]
def cam_at(t):
    for (ta,ca,ma,ra),(tb,cb,mb,rb) in zip(CAMK,CAMK[1:]):
        if ta<=t<tb:
            x=e_io5(prog(t,ta,tb-ta)); return (lerp(ca[0],cb[0],x),lerp(ca[1],cb[1],x)),math.exp(lerp(math.log(ma),math.log(mb),x)),lerp(ra,rb,x)
    c,m,r=CAMK[-1][1:]; return c,m,r
SPR={}
def S(k,fn):
    if k not in SPR: SPR[k]=fn()
    return SPR[k]
def poly_fill(fr,P,col,alpha,case=None,th=4,f=1.0,dash=False):
    l=Lay(); l.poly(P,col,alpha=int(alpha*255)); l.comp(fr,1.0)
    if f>0:
        Q=poly_perim_partial(np.asarray(P),f) if f<1 else np.vstack([P,P[:1]])
        if dash:
            c=Lay(); d=Lay()
            for a_,b_ in dashed(Q,16,9): c.line([a_,b_],(255,255,255),th+6); d.line([a_,b_],col,th)
            c.comp(fr,0.9); d.comp(fr,1.0)
        else:
            c=Lay(); c.line(Q,(255,255,255),th+6); c.comp(fr,0.92); d=Lay(); d.line(Q,col,th); d.comp(fr,1.0)
def chip_at(fr,sp,pt,dx,dy,a,name,leader=True,anchor_dot=None,pop=1.0,lcol=INK):
    if a<=0.01: return
    bw,bh=sp.size; cx,cy=pt[0]+dx,pt[1]+dy; cx=min(max(cx,bw/2+28),W-bw/2-28)
    if leader:
        ex=min(max(pt[0],cx-bw/2+30),cx+bw/2-30)
        l=Lay(); l.line([pt,(ex,cy+(bh/2-10 if dy<0 else -(bh/2-10)))],lcol,2.5); l.comp(fr,0.8*a)
        l=Lay(); l.circle(pt,7,(255,255,255)); l.circle(pt,4.5,lcol); l.comp(fr,a)
    put(fr,sp,cx,cy,a,scale=0.78+0.22*e_back(pop),name=name)
def map_frame(tm,final=False):
    """tm seconds from map start. returns BGR frame (no iris)."""
    BOXES.clear()
    c,mpp,rot=cam_at(tm); cam=MCam(c,mpp,rot); fr=render_base(cam)
    P=lambda lines:[cam.P(x) for x in lines]
    # parks
    fa=e_out3(prog(tm,2.2,1.0))
    if fa>0:
        for pk in (PARKA,PARKB):
            poly_fill(fr,cam.P(pk),LEAF,0.30*fa,th=3,f=1.0 if fa>0.99 else fa,dash=True) if True else None
    # lakes
    fa=e_out3(prog(tm,2.6,1.0))
    if fa>0:
        for lk in LAKES_B: poly_fill(fr,cam.P(lk),TEALF,0.27*fa,th=4,f=fa)
    # lot
    f=e_io(prog(tm,0.15,1.0))
    if f>0:
        Pl=cam.P(HH2); poly_fill(fr,Pl,INDIGO,0.30*f,th=5,f=f)
    # roads (sheen reveal)
    def road(lines,start,t0,dur,maxd,col,th,dash=None):
        f=e_io(prog(tm,t0,dur))
        if f<=0: return
        for q in P(S4.clip_lines(lines,start,f,maxd)):
            if dash: 
                Q=np.asarray(q)
                c=Lay(); d=Lay()
                for a_,b_ in dashed(Q,26,14): c.line([a_,b_],(255,255,255),th+7); d.line([a_,b_],col,th)
                c.comp(fr,0.92); d.comp(fr,1.0)
            else: draw_line_sheen(fr,q,col,th,1.0 if f>=1 else 0.999,sheen=False)
        # sheen head: draw bright comet at current head of the longest piece
        if f<1:
            segs=P(S4.clip_lines(lines,start,f,maxd))
            if segs:
                q=max(segs,key=lambda s:np.sum(np.hypot(*np.diff(s,axis=0).T))); Q=np.asarray(q); L=np.hypot(*np.diff(Q,axis=0).T).sum()
                tail=partial(Q[::-1],min(1,150/max(L,1)))
                n=len(tail)
                for i in range(n-1):
                    w_=1-i/max(n-1,1); ll=Lay(); ll.line(tail[i:i+2],(255,255,255),max(2,th-2)); ll.comp(fr,0.9*w_)
                hh=Lay(); hh.circle(Q[-1],th*0.8,(255,255,255)); hh.glow_comp(fr,blur=9,gain=0.9)
    road(S4.VD3_L,(20.9640,105.8615),3.1,1.5,4200,CORAL,11)
    road(S4.TAM_L,(20.9638,105.8688),4.8,1.2,2100,AMBER,10)
    road(S4.QL_L,QLP,7.8,1.2,4200,COBALT,10)
    road(S4.PV_L,PV,7.0,1.2,4200,MAGENTA,10)
    f=e_io(prog(tm,8.8,1.3))
    if f>0:
        Q=partial(cam.P(ROUTE),f); c=Lay(); d=Lay()
        for a_,b_ in dashed(Q,24,13): c.line([a_,b_],(255,255,255),12); d.line([a_,b_],NAVYL,6)
        c.comp(fr,0.92); d.comp(fr,1.0)
    # header veil
    veil(fr,0,360,0.80,0.0)
    # chips
    pl=cam.P(HH2); top=pl[np.argmin(pl[:,1])]; cl_=pl.mean(0)
    sp=S('hh2',lambda:pill('HH2 · GAMUDA CENTRAL PARK','36.488 m² · 3 toà × 40 tầng',solid=INDIGO,tsize=27,ssize=21))
    a=cl(prog(tm,0.7,0.4)*3)*(1-prog(tm,3.7,0.4))
    chip_at(fr,sp,cl_,0,-pl[:,1].ptp()*0.5-10 if False else -200,a,'hh2',leader=True,pop=prog(tm,0.7,0.4),lcol=INDIGO) if tm<99 else None
    def lk_chip(key,txt,col,lk,t0,dx,dy,tout=None):
        a=cl(prog(tm,t0,0.4)*3)*(1-prog(tm,tout,0.5) if tout else 1)
        if a>0: chip_at(fr,S(key,lambda:pill(txt,None,solid=col,tsize=26)),cam.p(*cen_of(lk)),dx,dy,a,key,leader=True,pop=prog(tm,t0,0.4),lcol=col)
    lk_chip('cLakeW','HỒ YÊN SỞ',TEAL,LK_W,3.0,0,0,tout=4.3)
    lk_chip('cPark','CÔNG VIÊN YÊN SỞ',LEAF,PARKA,3.1,0,150,tout=4.3)
    fo=1-e_io(prog(tm,11.0,0.8))
    def rd_chip(key,title,sub,col,pt,dx,dy,t0,tout=None):
        a=cl(prog(tm,t0,0.4)*3)*fo*(1-prog(tm,tout,0.4) if tout else 1)
        if a>0: chip_at(fr,S(key,lambda:pill(title,sub,solid=col,tsize=25,ssize=20)),cam.p(*pt),dx,dy,a,key,leader=True,pop=prog(tm,t0,0.4),lcol=col)
    rd_chip('cVD','VÀNH ĐAI 3 · ĐƯỜNG ĐỖ MƯỜI','Toà A cách khoảng 514 m',CORAL,(20.96425,105.8590),0,-120,4.4,tout=5.6)
    rd_chip('cTam','ĐƯỜNG TAM TRINH','khoảng 1,4 km · 3 phút',AMBER,(20.9655,105.8688),-190,-100,5.7,tout=6.6)
    rd_chip('cPV','NÚT PHÁP VÂN · CAO TỐC PV–CG','khoảng 3,9 km · 6 phút',MAGENTA,PV,200,130,8.0)
    rd_chip('cQL','QUỐC LỘ 1A','khoảng 4,4 km · 6 phút',COBALT,QLP,330,-215,8.8)
    rd_chip('cNN','BẾN XE NƯỚC NGẦM','khoảng 4,5 km · 6 phút',NAVYL,NN,330,-90,9.9)
    return fr,cam
if __name__=='__main__':
    for tm in [float(x) for x in sys.argv[1:]]:
        fr,cam=map_frame(tm); cv2.imwrite(BD+f'mp_{tm}.jpg',cv2.resize(fr,None,fx=0.5,fy=0.5)); print(tm,overlaps())
