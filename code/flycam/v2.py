
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys; from gl import *
import seg2,seg1
from seg2 import setup as setup372, label_pill
from seg4 import card_sprite,pin_sprite,road_label,dot_sprite
def S2(k,fn,c={}):
    if k not in c: c[k]=fn()
    return c[k]
BOXES=[]
def box_of(name,cx,cy,sp,a=1.0): BOXES.append((name,(cx-sp.width/2,cy-sp.height/2,cx+sp.width/2,cy+sp.height/2),a))
def overlaps():
    B=[b for b in BOXES if b[2]>0.5]; bad=[]
    for i in range(len(B)):
        for j in range(i+1,len(B)):
            a,b=B[i][1],B[j][1]
            if a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]: bad.append((B[i][0],B[j][0]))
    for n,bx,a in B:
        if bx[0]<0 or bx[1]<0 or bx[2]>W or bx[3]>H: bad.append(('OOB',n))
    return bad
def clip_ray(p0,d,m=14):
    d=np.array(d,float); d/=np.linalg.norm(d); best=1e9
    for ax,lo,hi in [(0,m,W-m),(1,m,H-m)]:
        if abs(d[ax])>1e-9:
            for lim in (lo,hi):
                s=(lim-p0[ax])/d[ax]
                if s>0: best=min(best,s)
    return p0+d*best
def arrow(lay,p0,p1,col,frac,th=9,dash=(30,16)):
    if frac<=0: return
    seg=partial([p0,p1],frac)
    ds=dashed(seg,dash[0],dash[1])
    for a,b in ds: lay.line([a,b],(10,14,20),th+6)
    for a,b in ds: lay.line([a,b],col,th)
    if frac>=1:
        d=(p1-p0)/np.linalg.norm(p1-p0); n=np.array([-d[1],d[0]]); tip=p1; base=tip-d*34
        lay.poly([tip+d*5,base+n*22,base-n*22],(10,14,20)); lay.poly([tip,base+n*16,base-n*16],col)
def pin_draw(fr,sp,pt,t0,t,drop=140,a_=1.0):
    x=prog(t,t0,0.6)
    if x<=0: return
    dr=(1-e_out3(min(1,x*1.4)))*-drop; bounce=abs(math.sin(x*math.pi*2.2))*(1-x)*16 if x>0.7 else 0
    paste(fr,sp,pt[0],pt[1]+dr-bounce,alpha=cl(x*4)*a_,anchor='bc')
def tag(fr,sp,pt,dx,dy,t0,t,name):
    x=prog(t,t0,0.4)
    if x<=0: return
    bw,bh=sp.size; bx=pt[0]+dx-(0 if dx>0 else bw); by=pt[1]+dy-bh/2; sl=(1-e_out3(x))*20*(1 if dx>0 else -1)
    paste(fr,sp,bx+bw/2+sl,by+bh/2,alpha=cl(x*3)); BOXES.append((name,(bx,by,bx+bw,by+bh),cl(x*3)))
def compass_draw(fr,c,dirv,t0,t,r=50):
    x=prog(t,t0,0.4)
    if x<=0: return
    SS=3; R=r*SS; im=Image.new('RGBA',(R*2+20*SS,R*2+36*SS),(0,0,0,0)); d=ImageDraw.Draw(im); cx,cy=R+10*SS,R+10*SS
    d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=(14,20,28,225),outline=(226,214,186,210),width=2*SS)
    ang=math.atan2(dirv[1],dirv[0]); ux,uy=math.cos(ang),math.sin(ang); nx,ny=-uy,ux
    tip=(cx+ux*R*0.78,cy+uy*R*0.78); b1=(cx-ux*R*0.2+nx*R*0.28,cy-uy*R*0.2+ny*R*0.28); b2=(cx-ux*R*0.2-nx*R*0.28,cy-uy*R*0.2-ny*R*0.28)
    d.polygon([tip,b1,(cx,cy),b2],fill=(255,214,64,255)); d.polygon([(cx-ux*R*0.65,cy-uy*R*0.65),b1,(cx,cy),b2],fill=(150,150,150,200))
    f=BV('ExtraBold',int(R*0.5)); lx,ly=cx+ux*R*1.0,cy+uy*R*1.0
    im=im.resize((im.width//SS,im.height//SS),Image.LANCZOS)
    paste(fr,im,c[0],c[1],scale=0.5+0.5*e_back(x),alpha=cl(x*3)); 
    nt=S2('N',lambda:text_rgba('BẮC',BV('ExtraBold',22),(255,255,255),stroke=3,stroke_fill=(10,12,16),pad=2))
    paste(fr,nt,c[0]+dirv[0]/np.linalg.norm(dirv)*(r+22),c[1]+dirv[1]/np.linalg.norm(dirv)*(r+22),alpha=cl(x*3))
    BOXES.append(('compass',(c[0]-r-30,c[1]-r-30,c[0]+r+30,c[1]+r+30),1))
# ======================== FC-A : 0369 top-down
PINS_A={'C':(505,400),'B':(560,810),'A':(535,1480)}
def fca():
    HS=np.load(WK+'H_0369_long.npy'); I0=120; D=5.5; out=Out('v2_fca'); ev=[]
    sp={k:pin_sprite(k,22) for k in 'ABC'}
    tags={'C':card_sprite('TOÀ C','gần hồ nhất · phía Tây',accent=(120,220,220),tsize=28,ssize=20),'B':card_sprite('TOÀ B','ở giữa',accent=(120,220,220),tsize=28,ssize=20),'A':card_sprite('TOÀ A','gần đường · phía Đông',accent=(120,220,220),tsize=28,ssize=20)}
    kenh=road_label('KÊNH KIM NGƯU',None,24,LAKE).rotate(90,expand=True)
    cVD=card_sprite('VÀNH ĐAI 3','khoảng 514 m từ toà A',accent=GOLD,tsize=26,ssize=20); cTam=card_sprite('ĐƯỜNG TAM TRINH','khoảng 1,4 km · 3 phút',accent=IVORY,tsize=25,ssize=20)
    hdr=card_sprite('HƯỚNG TÂY – TÂY BẮC',None,accent=CYAN,tsize=22)
    cw=[card_sprite('BẾN XE NƯỚC NGẦM','khoảng 4,5 km · 6 phút',accent=CYAN,tsize=22,ssize=18),card_sprite('NÚT PHÁP VÂN · CAO TỐC PV–CG','khoảng 3,9 km · 6 phút',accent=GOLD,tsize=20,ssize=18),card_sprite('QUỐC LỘ 1A','khoảng 4,4 km · 6 phút',accent=COPPER,tsize=22,ssize=18)]
    # fixed card positions
    wy=[80]; 
    allw=[hdr]+cw; pos=[]; y=70
    for c in allw: pos.append((790-c.width/2,y+c.height/2)); y+=c.height+12
    ARR=[('VD',PINS_A['A'],(1,0.08),GOLD,1.4),('TAM',PINS_A['A'],(0.53,0.85),IVORY,2.4),('W',PINS_A['B'],(0.33,-0.94),CYAN,3.4)]
    for i,src in enumerate(src_frames('0369',0.3+4.0,D)):
        if I0+i>=len(HS): break
        BOXES.clear(); t=i/FPS; Hi=HS[I0+i]; fr=src
        tr=lambda p:cv2.perspectiveTransform(np.float32(p).reshape(-1,1,2),Hi).reshape(-1,2)
        tint(fr,0.92,1.02)
        lay=Lay(); P=tr(seg1.POLY); lay.poly(P,(255,214,64),alpha=14); lay.line(np.vstack([P,P[:1]]),(255,214,64),6)
        tips={}
        for nm,org,d,col,t0 in ARR:
            f=e_io(prog(t,t0,1.0)); d=np.array(d); p0=tr([org])[0]; far=tr([np.array(org)+d*4000])[0]
            p1=clip_ray(p0,far-p0,m=30)
            tips[nm]=p1; arrow(lay,p0,p1,col,f)
        lay.glow_comp(fr,blur=12,gain=0.9,shadow=5)
        # kênh label
        x=prog(t,0.3,0.4)
        if x>0: p=tr([(14,1050)])[0]; paste(fr,kenh,p[0]+4,p[1],alpha=cl(x*3)); BOXES.append(('kenh',(p[0]-kenh.width/2,p[1]-kenh.height/2,p[0]+kenh.width/2,p[1]+kenh.height/2),1))
        # pins + tags
        for k,t0 in [('C',0.2),('B',0.5),('A',0.8)]:
            p=tr([PINS_A[k]])[0]; pin_draw(fr,sp[k],p,t0,t)
            tag(fr,tags[k],p,-30,-40,t0+0.45,t,'tag'+k)
        # compass
        d0=tr([(100,100),(200,100)]); dv=d0[1]-d0[0]; compass_draw(fr,(110,150),dv,0.2,t)
        # cards fixed
        def fixed(sp_,cxy,t0,name):
            x=prog(t,t0,0.4)
            if x<=0: return
            paste(fr,sp_,cxy[0]+(1-e_out3(x))*30,cxy[1],alpha=cl(x*3)); BOXES.append((name,(cxy[0]-sp_.width/2,cxy[1]-sp_.height/2,cxy[0]+sp_.width/2,cxy[1]+sp_.height/2),cl(x*3)))
        def leader(a,b,t0):
            x=prog(t,t0,0.3)
            if x>0: l=Lay(); l.line([a,b],(240,236,226),2); l.comp(fr,0.9*x)
        cpos=(1050-cVD.width/2,1405); fixed(cVD,cpos,2.3,'cVD'); leader((cpos[0]+cVD.width/2-60,cpos[1]+cVD.height/2),tips['VD']-np.array([10,0]),2.3)
        tpos=(790,1790); fixed(cTam,tpos,3.3,'cTam'); leader((tpos[0],tpos[1]-cTam.height/2),tips['TAM'],3.3)
        for (c,p_),t0 in zip(zip(allw,pos),[4.3,4.4,4.5,4.6]): fixed(c,p_,t0,'w'+str(t0))
        leader((790,pos[1][1]),tips['W'],4.3)
        if i==60: print('overlaps@2.0s',overlaps())
        if i==150: print('overlaps@5.0s',overlaps())
        out.write(fr)
    out.close(); json.dump(dict(frames=out.n,sfx=[(0.0,'whoosh'),(0.2,'pop'),(2.3,'ting'),(3.3,'ting'),(4.3,'ting')]),open(WK+'ev_v2a.json','w'))
# ======================== crop helper
CS=1920/1080.0; CWID=1080/CS
def crop_A(cx):
    x0=cx-CWID/2; return np.float32([[CS,0,-x0*CS],[0,CS,0]])
def apply(A,p): p=np.float32(p).reshape(-1,2); return np.c_[p,np.ones(len(p))]@A.T
# ======================== FC-B : 0372 pan
LAKE_W=np.float32([(0,300),(120,298),(300,305),(450,292),(560,285),(640,262),(660,215),(720,205),(850,210),(920,235),(905,275),(810,300),(790,322),(700,332),(600,322),(490,342),(445,395),(420,445),(340,490),(260,535),(190,570),(120,600),(50,640),(0,650)])
LAKE_N=np.float32([(905,118),(1050,100),(1250,97),(1400,100),(1500,108),(1560,135),(1600,165),(1500,190),(1300,200),(1100,200),(950,185),(900,160)])
VD3b=np.float32([(100,98),(300,113),(500,129),(700,154),(900,184),(1000,203),(1200,230),(1400,257),(1600,281),(1800,300),(1900,311)])
PINS_B={'C':(770,690),'B':(1180,690),'A':(1650,860)}
HOTRON=(915,368); CSRC=(770,660)
def fcb():
    HS=np.load(WK+'H_0372_11.5.npy'); D=9.0; out=Out('v2_fcb')
    sp={k:pin_sprite(k,22) for k in 'ABC'}
    cLW=card_sprite('HỒ CÔNG VIÊN YÊN SỞ',None,accent=LAKE,tsize=24); cLN=card_sprite('HỒ YÊN SỞ',None,accent=LAKE,tsize=26)
    c150=card_sprite('TOÀ C ĐẾN HỒ','khoảng 150 m',accent=LAKE,tsize=26,ssize=20); cVDn=card_sprite('TOÀ A ĐẾN VÀNH ĐAI 3','khoảng 514 m',accent=GOLD,tsize=26,ssize=20)
    lVD=road_label('VÀNH ĐAI 3 · ĐƯỜNG ĐỖ MƯỜI',None,26,GOLD)
    H0,Hc,wpos,u,v=setup372()
    for i,src in enumerate(src_frames('0372',11.5,D)):
        if i>=len(HS): break
        BOXES.clear(); t=i/FPS; Hi=HS[i]; cx=lerp(600,1480,e_io5(t/D)); A=crop_A(cx)
        fr=cv2.warpAffine(src,A,(W,H),flags=cv2.INTER_CUBIC); tint(fr,0.92,1.0)
        def tr(p): q=cv2.perspectiveTransform(np.float32(p).reshape(-1,1,2),Hi).reshape(-1,2); return apply(A,q)
        lay=Lay(); lay2=Lay()
        f=e_io(prog(t,0.2,1.4)); 
        if f>0:
            Pw=tr(LAKE_W); lay.poly(Pw,LAKE,alpha=int(40*f)); lay.line(poly_perim_partial(Pw,f),LAKE,5)
        f=e_io(prog(t,6.3,1.3))
        if f>0:
            Pn=tr(LAKE_N); lay.poly(Pn,LAKE,alpha=int(40*f)); lay.line(poly_perim_partial(Pn,f),LAKE,5)
        f=e_io(prog(t,2.2,3.2))
        if f>0:
            P=tr(POLY:=seg2.POLY); lay.poly(P,(255,214,64),alpha=int(22*e_out3(prog(t,2.2,1.2)))); lay.line(poly_perim_partial(P,f),(255,214,64),7)
        f=e_io(prog(t,3.9,3.4))
        if f>0: lay.line(partial(tr(VD3b),f),(232,196,120),11)
        f=e_io(prog(t,1.5,0.9))
        if f>0:
            a,b=tr([CSRC])[0],tr([HOTRON])[0]
            for s_,e_ in dashed([a,b],20,13,upto=f): lay.line([s_,e_],(160,240,240),6)
        f=e_io(prog(t,7.0,0.9))
        if f>0:
            a,b=tr([PINS_B['A']])[0],tr([(1650,288)])[0]
            ds=dashed([a,b],18,11,upto=f)
            for s_,e_ in ds: lay.line([s_,e_],(10,14,20),10)
            for s_,e_ in ds: lay.line([s_,e_],(255,236,170),6)
        lay.glow_comp(fr,blur=12,gain=0.9,shadow=5); lay2.comp(fr,0.95)
        for k,t0 in [('C',1.0),('B',3.2),('A',5.0)]:
            p=tr([PINS_B[k]])[0]; pin_draw(fr,sp[k],p,t0,t)
        def lab(sp_,pt,t0,name,dx=0,dy=0,tout=None):
            x=prog(t,t0,0.4); a=cl(x*3)*(1-prog(t,tout,0.4) if tout else 1)
            if a<=0.01: return
            p=tr([pt])[0]; paste(fr,sp_,p[0]+dx,p[1]+dy,scale=0.7+0.3*e_back(x),alpha=a); box_of(name,p[0]+dx,p[1]+dy,sp_,a)
        lab(cLW,(700,262),1.0,'cLW',tout=3.6); lab(cLN,(1230,150),7.0,'cLN')
        lab(c150,(830,520),2.3,'c150',dx=70,dy=0,tout=4.2)
        lab(lVD,(1330,250),5.6,'lVD',dy=-6); lab(cVDn,(1650,560),7.9,'cVDn',dx=-190,dy=0)
        # compass (perspective direction of north)
        n_w=np.array([0.375,0.927]); b=wpos['B']; 
        p0=cv2.perspectiveTransform(np.float32([[[0,0]]]),np.eye(3))  # dummy
        Mw=H0; 
        def wp2img(w): q=Mw@np.array([w[0],w[1],1.0]); return q[:2]/q[2]
        a0=wp2img(b); a1=wp2img(b+n_w*120); dv=apply(A,cv2.perspectiveTransform(np.float32([a0,a1]).reshape(-1,1,2),Hi).reshape(-1,2)); dv=dv[1]-dv[0]
        compass_draw(fr,(120,150),dv,0.3,t)
        if i==100: print('overlaps@3.3',overlaps())
        if i==230: print('overlaps@7.7',overlaps())
        out.write(fr)
    out.close(); json.dump(dict(frames=out.n,sfx=[(0.0,'whoosh'),(1.0,'pop'),(2.3,'ting'),(3.2,'pop'),(5.0,'pop'),(7.9,'ting')]),open(WK+'ev_v2b.json','w'))
# ======================== FC-C : 0380 road
ROAD=np.float32([(1294,1069),(1163,938),(1051,844),(938,750),(825,638),(713,535),(619,460)])
SIGN=(1294,790)
def fcc():
    HS=np.load(WK+'H_0380.npy'); D=3.5; out=Out('v2_fcc')
    lbl=road_label('VÀNH ĐAI 3 · ĐƯỜNG ĐỖ MƯỜI',None,28,GOLD); cs=card_sprite('GAMUDA CITY','biển hiệu bên đường',accent=IVORY,tsize=26,ssize=20)
    cd=card_sprite('TOÀ A ĐẾN VÀNH ĐAI 3','khoảng 514 m',accent=GOLD,tsize=28,ssize=22)
    for i,src in enumerate(src_frames('0380',1.0,D)):
        if i>=len(HS): break
        BOXES.clear(); t=i/FPS; Hi=HS[i]; cx=lerp(860,1080,e_io5(t/D)); A=crop_A(cx)
        fr=cv2.warpAffine(src,A,(W,H),flags=cv2.INTER_CUBIC); tint(fr,0.92,1.0)
        def tr(p): q=cv2.perspectiveTransform(np.float32(p).reshape(-1,1,2),Hi).reshape(-1,2); return apply(A,q)
        lay=Lay(); f=e_io(prog(t,0.2,1.5))
        if f>0: lay.line(partial(tr(ROAD),f),(232,196,120),12)
        lay.glow_comp(fr,blur=12,gain=0.9,shadow=5)
        x=prog(t,1.4,0.4)
        if x>0: p=tr([(1000,700)])[0]; paste(fr,lbl,p[0],p[1],scale=0.7+0.3*e_back(x),alpha=cl(x*3)*(1-prog(t,2.3,0.3)))
        x=prog(t,2.0,0.4)
        if x>0:
            p=tr([SIGN])[0]; l=Lay(); l.line([p,p+np.array([0,-120])],(240,236,226),3); l.comp(fr,x); paste(fr,cs,p[0],p[1]-120-cs.height/2,scale=0.7+0.3*e_back(x),alpha=cl(x*3))
        x=prog(t,2.6,0.4)
        if x>0: paste(fr,cd,W/2,1650,scale=0.7+0.3*e_back(x),alpha=cl(x*3))
        out.write(fr)
    out.close(); json.dump(dict(frames=out.n,sfx=[(0.0,'whoosh'),(1.4,'pop'),(2.6,'ting')]),open(WK+'ev_v2c.json','w'))
if __name__=='__main__':
    for n in sys.argv[1:]: globals()[n]()
