
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys; from gl import *; from track import *; import tower3d; from tower3d import *
T0,DUR=11.5,9.3
SC=1080/1565.0; X0=355; WY0=560; WH=int(round(1080*SC))
tower3d.TS.update(s=SC,x0=X0,y0=WY0)
POLY=np.float32([(422,717),(497,563),(800,520),(1050,503),(1400,560),(1650,619),(1860,760),(1829,1013)])
VD3=np.float32([(112,107),(375,131),(619,165),(844,191),(1050,210),(1313,228),(1500,253),(1688,281),(1857,309)])
C_PT=np.float32([(770,640)]); LAKE_PT=np.float32([(422,491)])
BASE={'C':(765,690),'B':(1150,690),'A':(1610,860)}
LAND={'C':3.9,'B':4.5,'A':5.1}; FALL=0.8
SLABS=[(-17,0,34,19,150,(104,132,160)),(17,3,34,19,140,(112,140,168))]
def get_H(): return np.load(WK+'H_0372_11.5.npy')[:int(DUR*FPS)+1]
def setup():
    H0=make_H0w(1.0); inv=np.linalg.inv(H0)
    def back(p,inv): q=inv@np.array([p[0],p[1],1.0]); return q[:2]/q[2]
    d1=np.linalg.norm(back(BASE['B'],inv)-back(BASE['C'],inv)); Hc=108.0/d1; H0=make_H0w(Hc); inv=np.linalg.inv(H0)
    w={k:back(v,inv) for k,v in BASE.items()}
    ax=back((1829,1013),inv)-back((422,717),inv); u=ax/np.linalg.norm(ax); v=np.array([-u[1],u[0]])
    if v[1]<0: v=-v
    return H0,Hc,w,u,v
def bg_fill(src):
    sm=cv2.resize(src,(192,108),interpolation=cv2.INTER_AREA); sm=cv2.GaussianBlur(sm,(0,0),1.5)[:,66:126]
    b=cv2.resize(sm,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32); g=b.mean(2,keepdims=True)
    return np.clip((b*0.55+g*0.2)*0.8,0,255).astype(np.uint8)
def label_pill(txt,fg=WHITE,bg=(14,22,34),edge=(255,214,64),pad=(20,10),r=18,size=34):
    f=BV('ExtraBold',size); tmp=ImageDraw.Draw(Image.new('L',(1,1))); bb=tmp.textbbox((0,0),txt,font=f)
    w,h=bb[2]-bb[0]+2*pad[0],bb[3]-bb[1]+2*pad[1]; im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],radius=r,fill=bg+(235,),outline=edge+(255,),width=3); d.text((pad[0]-bb[0],pad[1]-bb[1]),txt,font=f,fill=fg+(255,)); return im
def badge(letter,r=30):
    S=4; im=Image.new('RGBA',(2*r*S+8*S,2*r*S+8*S),(0,0,0,0)); d=ImageDraw.Draw(im); c=r*S+4*S
    d.ellipse([c-r*S,c-r*S,c+r*S,c+r*S],fill=(14,22,34,245),outline=(255,214,64,255),width=5*S//2)
    f=PH(r*S*1.15); bb=d.textbbox((0,0),letter,font=f); d.text((c-(bb[0]+bb[2])/2,c-(bb[1]+bb[3])/2),letter,font=f,fill=(255,214,64,255))
    return im.resize((im.width//S,im.height//S),Image.LANCZOS)
def win_mask():
    m=np.zeros((H,W),np.float32); edge=70; col=np.ones(WH,np.float32); col[:edge]=np.linspace(0,1,edge); col[-edge:]=np.linspace(1,0,edge); m[WY0:WY0+WH]=col[:,None]; return m
WM=win_mask()
def comp_lay(fr,lay,alpha=1.0,clip=True):
    if clip: lay.a=(lay.a.astype(np.float32)*WM).astype(np.uint8)
    lay.comp(fr,alpha)
def tower_lay(R,tv,Cc,c,u,v,dz):
    lk=Lay(); t_=tv+R@np.array([0,0,dz])
    pod=prism_corners(c[0],c[1],u,v,76,32); draw_prism(lk,R,t_,pod,0,20,5,(208,190,158),None,Cc)
    for sx,sy,L_,W_,hh,col in SLABS:
        cc=c+sx*u+sy*v; fp=prism_corners(cc[0],cc[1],u,v,L_,W_)
        draw_prism(lk,R,t_,fp,20,hh,35,col,None,Cc,light=np.array([-0.6,-0.3]))
    return lk
def shake_off(t):
    o=np.zeros(2)
    for tl in LAND.values():
        dt=t-tl
        if 0<=dt<0.42: o+=np.array([0.5*math.sin(dt*55),1.0*math.sin(dt*47+1)])*4.0*math.exp(-dt*8)
    return o
def main(test=None):
    HS=get_H(); n=len(HS); H0,Hc,wpos,u,v=setup(); out=Out('s2_towers') if test is None else None
    Tm=np.array([[SC,0,-X0*SC],[0,SC,WY0],[0,0,1.0]])
    BD={k:badge(k) for k in 'ABC'}
    PILL_V=label_pill('VÀNH ĐAI 3',edge=(222,190,120),size=32); PILL_L=label_pill('khoảng 150 m ra hồ',edge=(126,214,214),size=30); PILL_LOT=label_pill('LÔ HH2',size=32)
    HDR1=title_line([('SÁT ',WHITE),('HỒ YÊN SỞ',YEL)],92,ext=10,outer=5); HDR2=title_line([('KỀ ',WHITE),('VÀNH ĐAI 3',YEL)],92,ext=10,outer=5)
    CAP1=title_line([('3 TOÀ ',WHITE),('A · B · C',YEL)],92,ext=10,outer=5); CAP2=title_line([('MỖI TOÀ ',WHITE),('40 TẦNG',YEL)],92,ext=10,outer=5)
    NOTE=text_rgba('Hình 3D minh hoạ theo phối cảnh chủ đầu tư · vị trí ước lượng ±30 m',BV('Medium',27),(235,230,220),stroke=2,stroke_fill=(10,12,16))
    rng=np.random.RandomState(4); puffs=[(rng.uniform(0,2*math.pi),rng.uniform(0.6,1.0),rng.uniform(0.7,1.3)) for _ in range(14)]
    fs=src_frames('0372',T0,DUR)
    for i,src in enumerate(fs):
        if i>=n: break
        if test is not None and i not in test: continue
        t=i/FPS; Hi=HS[i]; M=Tm@Hi
        fr=bg_fill(src); win=cv2.resize(src[:,X0:X0+1565],(W,WH),interpolation=cv2.INTER_AREA); tint(win,0.92,1.0)
        al=(WM[WY0:WY0+WH,:1]*e_out3(prog(t,0,0.35)))[...,None]
        fr[WY0:WY0+WH]=(fr[WY0:WY0+WH]*(1-al)+win*al).astype(np.uint8)
        tr=lambda p: cv2.perspectiveTransform(np.float32(p).reshape(-1,1,2),M).reshape(-1,2)
        # lines
        lay=Lay(); pf=e_io(prog(t,0.5,1.7))
        if pf>0:
            P=tr(POLY); lay.poly(P,(255,214,64),alpha=int(26*e_out3(prog(t,0.5,1.4)))); lay.line(poly_perim_partial(P,pf),(255,214,64),6)
        vf=e_io(prog(t,2.2,1.3))
        if vf>0: lay.line(partial(tr(VD3),vf),(232,196,120),8)
        cf=e_io(prog(t,3.0,0.7))
        if cf>0:
            a_,b_=tr(C_PT)[0],tr(LAKE_PT)[0]
            for a,b in dashed([a_,b_],18,12,upto=cf): lay.line([a,b],(150,236,236),5)
        lay.a=(lay.a.astype(np.float32)*WM).astype(np.uint8); lay.glow_comp(fr,blur=12,gain=0.9,shadow=5)
        if pf>=1: l2=Lay(); l2.line(np.vstack([tr(POLY),tr(POLY)[:1]]),(255,236,170),2.5); l2.a=(l2.a.astype(np.float32)*WM).astype(np.uint8); l2.comp(fr,0.85)
        # towers
        Mw=Hi@H0; R,tv=decomp(Mw); Cc=-R.T@tv
        order=sorted('ABC',key=lambda k:-np.linalg.norm(wpos[k]-Cc[:2]))
        for k in order:
            tL=LAND[k]; x=prog(t,tL-FALL,FALL)
            if t<tL-FALL: continue
            if t<tL: dz=640*(1-x**2.1)
            else:
                dt=t-tL; dz=5*math.sin(min(dt,0.3)/0.3*math.pi)*math.exp(-dt*6) if dt<0.35 else 0
            a_=cl((t-(tL-FALL))/0.2); c=wpos[k]
            # shadow
            sh=x**2; lv=np.array([-0.55,-0.25])
            if sh>0.02:
                sl=Lay()
                for sx,sy,L_,W_,hh,col in SLABS:
                    cc=c+sx*u+sy*v; fp=prism_corners(cc[0],cc[1],u,v,L_,W_); hull=cv2.convexHull(np.float32(np.vstack([fp,fp+lv*hh*0.45]))).reshape(-1,2)
                    uvh,_=proj(R,tv,np.c_[hull,np.zeros(len(hull))]); sl.poly(uvh,(0,0,0),255)
                sl.a=cv2.GaussianBlur(sl.a,(0,0),3+9*(1-sh)); sl.a=(sl.a.astype(np.float32)*0.5*sh*a_*WM).astype(np.uint8); sl.comp(fr)
            if t<tL and dz>8:
                for g,off in [(2,1),(1,0.5)]:
                    lg=tower_lay(R,tv,Cc,c,u,v,dz+off*(60+dz*0.06)); comp_lay(fr,lg,0.16*a_)
            lk=tower_lay(R,tv,Cc,c,u,v,dz); comp_lay(fr,lk,a_)
            # dust
            dt=t-tL
            if 0<=dt<0.8:
                dl=Lay(); rr=lerp(26,100,e_out3(dt/0.8)); th=np.linspace(0,2*math.pi,60)
                ring=np.c_[c[0]+rr*np.cos(th),c[1]+rr*0.8*np.sin(th)]; uvr,_=proj(R,tv,np.c_[ring,np.zeros(60)])
                dl.line(np.vstack([uvr,uvr[:1]]),(196,178,150),int(10*(1-dt/0.8))+2,alpha=255)
                for ang,rs,sz in puffs:
                    pp=np.array([c[0]+rr*rs*math.cos(ang),c[1]+rr*0.8*rs*math.sin(ang),dt*14]); uvp,_=proj(R,tv,pp[None]); dl.circle(uvp[0],(8+30*dt)*sz,(200,184,158),-1,255)
                dl.a=cv2.GaussianBlur(dl.a,(0,0),5); dl.a=(dl.a.astype(np.float32)*WM*0.8*(1-dt/0.8)).astype(np.uint8); dl.c=cv2.GaussianBlur(dl.c,(0,0),3); dl.comp(fr)
        # badges
        for k in 'CBA':
            x=prog(t,LAND[k]+0.15,0.4)
            if x>0:
                top,_=proj(R,tv,np.array([[*wpos[k],162]])); paste(fr,BD[k],top[0][0],top[0][1]-34,scale=0.5+0.5*e_back(x,2.3),alpha=cl(x*3))
        # pills (lot / VĐ3 / lake)
        x=prog(t,1.6,0.4)
        if x>0: p=tr([(1180,850)])[0]; paste(fr,PILL_LOT,p[0],p[1],scale=0.7+0.3*e_back(x),alpha=cl(x*3))
        x=prog(t,3.2,0.4)
        if x>0: p=tr([(330,128)])[0]; paste(fr,PILL_V,p[0],p[1],scale=0.7+0.3*e_back(x),alpha=cl(x*3))
        x=prog(t,3.5,0.4)
        if x>0: p=tr([(430,545)])[0]; paste(fr,PILL_L,p[0],p[1],scale=0.7+0.3*e_back(x),alpha=cl(x*3))
        # header swap
        for im,y,t0_,t1_ in [(HDR1,300,0.35,3.7),(HDR2,430,0.6,3.7),(CAP1,300,3.95,99),(CAP2,430,4.2,99)]:
            x=prog(t,t0_,0.45)
            if x<=0 or t>t1_: continue
            paste(fr,im,W/2,y,scale=(0.4+0.6*e_back(x,2.0)),alpha=cl(x*4))
        x=prog(t,4.6,0.5)
        if x>0: paste(fr,NOTE,W/2,WY0+WH+55,alpha=cl(x))
        sk=shake_off(t)
        if abs(sk).max()>0.01: fr=cv2.warpAffine(fr,np.float32([[1,0,sk[0]],[0,1,sk[1]]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
        out.write(fr) if out else cv2.imwrite(f'{str(GM_FR)}/s2_test_{i}.png',fr)
    if out: out.close(); json.dump(dict(frames=out.n,sfx=[(0.0,'whoosh'),(0.45,'tick'),(2.3,'ting'),(LAND['C'],'thud'),(LAND['B'],'thud'),(LAND['A'],'thud'),(5.5,'ting')]),open(WK+'ev_s2.json','w'))
if __name__=='__main__':
    main([int(x) for x in sys.argv[1:]] if len(sys.argv)>1 else None)
