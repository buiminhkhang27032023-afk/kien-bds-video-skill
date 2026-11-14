
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys; sys.path.insert(0,str(GM_B))
from bl import *
import pickle
from v3 import draw_runs
BDX=BD
def tr_pts(H,ca,P):
    q=cv2.perspectiveTransform(np.float32(P).reshape(-1,1,2),H).reshape(-1,2); return ca.pts(q)
def water_draw(fr,ca,SR,col_f,col_l,f,fill=0.26,th=4,case=5):
    S,runs=SR
    if S is None or f<=0: return
    P=ca.pts(S); l=Lay(); l.poly(P,col_f,alpha=int(255*fill*min(1,f*1.5))); l.comp(fr,1.0)
    rs=[ca.pts(r) for r in runs]
    c=Lay(); d=Lay(); draw_runs(c,rs,(255,255,255),th+case,f); draw_runs(d,rs,col_l,th,f); c.comp(fr,0.92); d.comp(fr,1.0)
def reveal_up(fr,sp,cx,cy,p,name='',a=1.0):
    """text rises from behind an invisible edge at its box bottom (editorial mask reveal)"""
    if p<=0: return
    h,w=sp.size[1],sp.size[0]; arr=np.array(sp)
    off=int((1-e_out3(p))*h*1.05); tmp=np.zeros_like(arr)
    if off<h: tmp[off:]=arr[:h-off]
    r=paste(fr,tmp,cx,cy,alpha=a*cl(p*3))
    if name and a*cl(p*3)>0.5: BOXES.append((name,r,1))
def fade_in(p): return cl(p*2.2)
def white_dip(fr,i,n,lead=6,tail=6):
    if i<lead: white_mix(fr,1-i/lead)
    if i>=n-tail: white_mix(fr,(i-(n-tail)+1)/tail)
def lchip(fr,sp,pt,dx,dy,a,name,col=INK,leader=True,pop=1.0):
    if a<=0.01: return
    cx,cy=pt[0]+dx,pt[1]+dy; bw,bh=sp.size; cx=min(max(cx,bw/2+28),W-bw/2-28)
    if leader:
        l=Lay(); end=(min(max(pt[0],cx-bw/2+30),cx+bw/2-30),cy+(bh/2-8 if dy<0 else -(bh/2-8))); l.line([pt,end],col,2.5); l.comp(fr,0.85*a)
        l=Lay(); l.circle(pt,8,(255,255,255)); l.circle(pt,5,col); l.comp(fr,a)
    put(fr,sp,cx,cy,a,scale=0.8+0.2*e_back(pop),name=name)
SPR={}
def S(k,fn):
    if k not in SPR: SPR[k]=fn()
    return SPR[k]
# ======================= S1 : 0377 intro + VD3
VD1=np.float32([(0,652),(500,653),(1000,655),(1500,657),(1920,660)])
def S1_state(): return dict(H=np.load(BD+'HA.npy'),R=pickle.load(open(BD+'water_S1.pkl','rb')))
def S1(i,src,st,D=5.6,N=168):
    BOXES.clear(); t=i/FPS; cx=lerp(700,1250,e_io5(t/D)); ca=CropA(cx); H=st['H'][i]
    fr=grade_light(ca.img(src)); veil(fr,1130,1920,0.0,0.84)
    for k,t0,fl in (('L',0.9,1.3),('M',1.3,1.3),('R',1.7,1.3)):
        water_draw(fr,ca,st['R'][k][i],TEALF,TEAL,e_io(prog(t,t0,fl)),0.24)
    # VD3 line
    f=lerp(0.22,1.0,e_io(prog(t,1.8,2.4)))
    if t>=1.8:
        Q=tr_pts(H,ca,VD1); draw_line_sheen(fr,np.array(Q),CORAL,10,f,sheen=True,headlen=240)
    # text block
    kick=S('k1',lambda:tsp('GAMUDA CITY  ·  YÊN SỞ  ·  HÀ NỘI',ITT(28,650),INK,track=7))
    l1=S('t1',lambda:tsp('Gamuda',FRZ(200,300,144),INK,pad=10)); l2=S('t2',lambda:tsp('Central Park',FRZ(150,300,144,True),(30,60,100),pad=10))
    sub=S('s1',lambda:tsp('36.488 m²   ·   3 toà × 40 tầng   ·   2.605 căn',ITT(31,520),INK,pad=6))
    reveal_up(fr,kick,540,1325,prog(t,0.5,0.6),'kick'); reveal_up(fr,l1,540,1475,prog(t,0.7,0.9),'l1'); reveal_up(fr,l2,540,1640,prog(t,1.0,0.9),'l2')
    x=e_out3(prog(t,1.6,0.9))
    if x>0:
        l=Lay(); l.line([(540-190*x,1752),(540+190*x,1752)],CORAL,4); l.comp(fr,1.0)
    reveal_up(fr,sub,540,1822,prog(t,2.0,0.7),'sub')
    # chips
    Pv=lambda p:tr_pts(H,ca,[p])[0]
    a=cl(prog(t,3.2,0.4)*3)
    if a>0: lchip(fr,S('cVD',lambda:pill('VÀNH ĐAI 3 · ĐƯỜNG ĐỖ MƯỜI',None,solid=CORAL,tsize=27)),Pv((1150,655)),0,-120,a,'cVD',CORAL,pop=prog(t,3.2,0.4))
    a=cl(prog(t,3.0,0.4)*3)
    if a>0: lchip(fr,S('cL',lambda:pill('HỒ YÊN SỞ',None,solid=TEAL,tsize=26)),Pv((1172,347)),0,-70,a,'cL',TEAL,pop=prog(t,3.0,0.4))
    a=cl(prog(t,4.0,0.4)*3)
    if a>0: put(fr,S('c514',lambda:pill('Toà A cách Vành đai 3','khoảng 514 m',dot=CORAL,tsize=28,ssize=24)),540,1010,a,scale=0.85+0.15*e_back(prog(t,4.0,0.4)),name='c514')
    white_dip(fr,i,N,lead=15,tail=6); return fr
# ======================= S2 : 0373 lakes + VD3
VD2=None
def S2_state(): return dict(Hn=np.load(BD+'HB_near.npy'),Hf=np.load(BD+'HB_far.npy'),R=pickle.load(open(BD+'water_S2.pkl','rb')),VD=np.load(BD+'B_VD.npy'))
def S2(i,src,st,D=7.0,N=210):
    BOXES.clear(); t=i/FPS; cx=lerp(700,1500,e_io5(t/D)); ca=CropA(cx); Hn=st['Hn'][i]; Hf=st['Hf'][i]
    fr=grade_light(ca.img(src))
    water_draw(fr,ca,st['R']['P'][i],TEALF,TEAL,e_io(prog(t,0.35,1.3)),0.24)
    water_draw(fr,ca,st['R']['M'][i],TEALF,TEAL,e_io(prog(t,1.3,1.3)),0.24)
    water_draw(fr,ca,st['R']['F'][i],TEALF,TEAL,e_io(prog(t,4.2,1.3)),0.24)
    f=lerp(0.07,1.0,e_io(prog(t,2.3,2.9)))
    if t>=2.3:
        Q=tr_pts(Hf,ca,st['VD']); draw_line_sheen(fr,np.array(Q),CORAL,10,f,sheen=True,headlen=240)
    Pn=lambda p:tr_pts(Hn,ca,[p])[0]; Pf=lambda p:tr_pts(Hf,ca,[p])[0]
    def ch(key,txt,col,pt,dx,dy,t0,tout=None,sub=None,fn=Pn):
        a=cl(prog(t,t0,0.4)*3)*(1-prog(t,tout,0.5) if tout else 1)
        if a>0: lchip(fr,S(key,lambda:pill(txt,sub,solid=col,tsize=26,ssize=21)),fn(pt),dx,dy,a,key,col,pop=prog(t,t0,0.4))
    ch('c2P','HỒ NỘI KHU',TEAL,(860,860),0,60,1.0,tout=3.6)
    ch('c2M','HỒ YÊN SỞ',TEAL,(450,545),0,-80,1.9,tout=4.3)
    ch('c2Pk','CÔNG VIÊN YÊN SỞ',LEAF,(300,433),0,-110,1.2,tout=3.4)
    ch('c2VD','VÀNH ĐAI 3',CORAL,(1250,395),0,-130,3.6,tout=5.3,fn=Pf,sub='tuyến trên cao · đường Đỗ Mười')
    ch('c2F','HỒ YÊN SỞ',TEAL,(1500,330),0,-60,5.4,fn=Pf)
    white_dip(fr,i,N,lead=6,tail=6); return fr
# ======================= S3 : 0372 lot + pins + iris -> map
import bmap
def S3_state(): return dict(H=np.load(BD+'HC.npy'),LOT=np.load(BD+'C_LOT.npy'),PINS={k:np.float32(v) for k,v in json.load(open(BD+'C_PINS.json')).items()})
def S3(i,src,st,D=5.5,N=165):
    BOXES.clear(); t=i/FPS; H=st['H'][i]; qx={k:float(cv2.perspectiveTransform(np.float32([[st['PINS'][k]]]).reshape(-1,1,2),H)[0,0,0]) for k in 'ABC'}
    cxA=(qx['A']+qx['B'])/2; cxB=(qx['B']+qx['C'])/2; cx=lerp(lerp(qx['A']-130+0*cxA,cxA,e_out3(cl(t/1.6))),cxB,e_io(prog(t,2.4,1.0)))+lerp(0,-50,cl((t-3.4)/2.0)); ca=CropA(cx); H=st['H'][i]
    fr=grade_light(ca.img(src))
    P=tr_pts(H,ca,st['LOT']); f=e_io(prog(t,0.15,1.5))
    if f>0:
        l=Lay(); l.poly(P,(255,255,255),alpha=int(255*0.14*min(1,f*2))); l.comp(fr,1.0)
        Q=poly_perim_partial(P,f) if f<1 else np.vstack([P,P[:1]])
        c=Lay(); c.line(Q,(255,255,255),17); c.comp(fr,0.95); d=Lay(); d.line(Q,INDIGO,9); d.glow_comp(fr,blur=7,gain=0.5)
    sp={k:S('pin'+k,lambda k=k:pin_nv(k,38)) for k in 'ABC'}
    pos={k:tr_pts(H,ca,[st['PINS'][k]])[0] for k in 'ABC'}
    for k,t0 in (('A',0.5),('B',1.1),('C',3.3)):
        x=prog(t,t0,0.6)
        if x>0:
            drop=-(1-e_out3(min(1,x*1.4)))*140; bounce=abs(math.sin(x*math.pi*2.2))*(1-x)*14 if x>0.7 else 0
            paste(fr,sp[k],pos[k][0],pos[k][1]+drop-bounce,alpha=cl(x*4),anchor='bc')
    def ch(key,title,sub,k,t0,tout,dx=0,dy=-190):
        a=cl(prog(t,t0,0.4)*3)*(1-prog(t,tout,0.4))
        if a>0: lchip(fr,S(key,lambda:pill(title,sub,dot=INDIGO,tsize=45,ssize=32,pad_x=34)),pos[k]+[0,-132],dx,-110,a,key,INDIGO,pop=prog(t,t0,0.4))
    ch('cA','TOÀ A','gần đường Đỗ Mười','A',0.8,2.0,0,-150)
    ch('cB','TOÀ B','ở giữa','B',1.4,3.4,0,-150)
    ch('cC','TOÀ C','gần hồ nhất','C',3.6,4.7,0,-150)
    # lot tag
    top=tr_pts(H,ca,[st['LOT'][np.argmin(st['LOT'][:,1])]])[0]
    a=cl(prog(t,0.9,0.4)*3)*(1-prog(t,1.9,0.4))
    if a>0 and 0<top[0]<W: put(fr,S('hh2',lambda:pill('HH2 · GAMUDA CENTRAL PARK','36.488 m² · 3 toà × 40 tầng',solid=INDIGO,tsize=27,ssize=21)),min(max(top[0],300),780),max(top[1]-90,180),a,name='hh2')
    # iris -> map
    if t>=4.5:
        tm=t-4.5; r=1600*e_io(prog(t,4.5,1.0)); c0=P.mean(0) if True else (540,960)
        mf,_=bmap.map_frame(tm); mask=np.zeros((H_,W_),np.uint8)
        cv2.circle(mask,(int(c0[0]*16),int(c0[1]*16)),int(r*16),255,-1,cv2.LINE_AA,4); m=(cv2.GaussianBlur(mask,(0,0),1.2).astype(np.float32)/255)[...,None]
        fr[:]=(fr*(1-m)+mf*m).astype(np.uint8)
        ring=Lay(); ring.circle(c0,r,(255,255,255),th=8,alpha=int(255*(1-prog(t,5.2,0.3)))); ring.glow_comp(fr,blur=10,gain=0.7)
    if t<0.5: white_mix(fr,1-t/0.5) if False else None
    white_dip(fr,i,N,lead=6,tail=0); return fr
H_,W_=H,W
# ======================= MAP
def MAP_state(): return {}
def MAP(i,src,st,N=330):
    tm=1.0+i/FPS; fr,_=bmap.map_frame(tm)
    # footer note
    ft=S('mft',lambda:tsp('Nền: Esri World Imagery · Đường, hồ: © OpenStreetMap · Thời gian ô tô theo OSRM, không tính kẹt xe',ITT(19,450),INK2,pad=2))
    fa_=cl(prog(tm,1.0,0.6)); veil(fr,H-80,H,0.0,0.7*fa_); paste(fr,ft,W/2,H-30,alpha=0.95*fa_)
    # header
    a=prog(tm,0.0,0.6); k1=S('mk',lambda:tsp('GAMUDA CENTRAL PARK · HH2',ITT(26,650),INK,track=7)); h1=S('mh',lambda:tsp('Vị trí & kết nối',FRZ(80,420,144),INK,pad=8))
    reveal_up(fr,k1,300,92,prog(tm,1.0,0.6),'mk'); reveal_up(fr,h1,330,176,prog(tm,1.15,0.8),'mh')
    white_dip(fr,i,N,lead=0,tail=6); return fr
# ======================= S4 stats / S5 timeline / S6 outro  (backgrounds untracked, frosted light panels)
def bg_light(src,cx,wash=0.20):
    f,_=crop_win(src,cx); f=grade_light(f); white_mix(f,wash); return f
def wrap(txt,font,maxw):
    words=txt.split(); lines=[]; cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if font.getlength(t)<=maxw or not cur: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines
def S4(i,src,st,D=4.8,N=144):
    BOXES.clear(); t=i/FPS; fr=bg_light(src,lerp(800,1100,e_io(t/D)),0.16); veil(fr,0,420,0.5,0.0)
    pa=e_out3(prog(t,0.0,0.7)); blur_panel(fr,70,380,1010,1650,alpha=0.66*pa)
    k=S('k4',lambda:tsp('THÔNG SỐ DỰ ÁN',ITT(28,650),INK,track=7)); h=S('h4',lambda:tsp('Quy mô & thông tin chính',FRZ(74,300,144),INK,pad=8))
    reveal_up(fr,k,370,150,prog(t,0.1,0.6),'k4'); reveal_up(fr,h,505,240,prog(t,0.25,0.8),'h4')
    rows=[('DIỆN TÍCH KHU ĐẤT','36.488',' m²',36488,CORAL),('QUY MÔ','3 toà',' × 40 tầng',None,TEAL),('TỔNG SỐ CĂN HỘ','2.605',' căn',2605,INDIGO),('PHÁP LÝ','Sổ đỏ',' lâu dài',None,AMBER),('NHẬN NHÀ','Quý 3',' / 2029',None,LEAF)]
    y0=480; step=250
    for k_,(lab,big,unit,cnt,col) in enumerate(rows):
        t0=0.5+0.34*k_; x=prog(t,t0,0.6)
        if x<=0: continue
        cy=y0+k_*step
        l=Lay(); l.line([(110,cy+105),(110+(1080-220)*e_out3(x),cy+105)],(210,218,228),2); l.comp(fr,0.9)
        l=Lay(); l.line([(110,cy-55),(110,cy-55+110*e_out3(x))],col,8); l.comp(fr,1.0)
        lb=S('lab4'+lab,lambda lab=lab:tsp(lab,ITT(26,620),INK2,track=5,pad=3)); reveal_up(fr,lb,150+lb.width/2-3,cy-62,x,'lb'+lab)
        v=big
        if cnt: v=f'{int(cnt*e_out3(prog(t,t0+0.15,1.0))):,}'.replace(',','.')
        bs=tsp(v,FRZ(112,300,144),INK,pad=6); us=S('un4'+unit,lambda unit=unit:tsp(unit,ITT(42,520),INK2,pad=4))
        bx=150; reveal_up(fr,bs,bx+bs.width/2-6,cy+22,prog(t,t0+0.1,0.7))
        reveal_up(fr,us,bx+bs.width-12+us.width/2,cy+52,prog(t,t0+0.1,0.7))
    nt=S('n4',lambda:tsp('Theo thông tin chủ đầu tư cung cấp',ITT(26,450),INK2,pad=3))
    paste(fr,nt,540,1722,alpha=cl(prog(t,2.6,0.5)))
    white_dip(fr,i,N,lead=6,tail=6); return fr
def S5(i,src,st,D=4.8,N=144):
    BOXES.clear(); t=i/FPS; fr=bg_light(src,lerp(900,700,e_io(t/D)),0.16)
    pa=e_out3(prog(t,0.0,0.7)); blur_panel(fr,50,360,1030,1800,alpha=0.68*pa)
    k=S('k5',lambda:tsp('LỘ TRÌNH',ITT(28,650),INK,track=7)); h=S('h5',lambda:tsp('Từ nay đến ngày ra hàng',FRZ(74,300,144),INK,pad=8))
    reveal_up(fr,k,200,150,prog(t,0.1,0.6),'k5'); reveal_up(fr,h,520,240,prog(t,0.25,0.8),'h5')
    items=[('16/11','Đào tạo từ chủ đầu tư'),('23/11','Kick-off dự án'),('26/11','Khai trương nhà mẫu & sa bàn'),('06/12','Giải chạy “Chạy vì trái tim”'),('11–12/12','City Tour'),('Giữa 12/2026','Dự kiến ra hàng'),('Tuần 1/2027','Giấy phép mở bán & ký HĐMB')]
    y0=470; step=190; AX=545
    n=len(items); f=cl((t-0.4)/(0.4+0.5*(n-1)+0.2-0.4+0.2))
    l=Lay(); l.line([(AX,y0-30),(AX,lerp(y0-30,y0+step*(n-1)+30,e_io(f)))],(150,164,184),4); l.comp(fr,1.0)
    for k_,(d,desc) in enumerate(items):
        t0=0.5+0.5*k_; x=prog(t,t0,0.5)
        if x<=0: continue
        cy=y0+k_*step; hi=k_>=5; col=CORAL if hi else INDIGO
        l=Lay(); l.circle((AX,cy),17,(255,255,255)); l.circle((AX,cy),11,col)
        if hi: l.circle((AX,cy),28,col,th=3,alpha=150)
        l.comp(fr,cl(x*3))
        ds=S('d5'+d,lambda d=d,hi=hi:tsp(d,FRZ(56,400 if hi else 340,144),CORAL if hi else INK,pad=4))
        reveal_up(fr,ds,AX-48-ds.width/2,cy-4,x,'d'+d)
        lines=wrap(desc,ITT(30,520),400); 
        for j,ln in enumerate(lines):
            sp=S('s5'+ln,lambda ln=ln:tsp(ln,ITT(30,520),INK,pad=3)); reveal_up(fr,sp,AX+48+sp.width/2,cy-4+(j-(len(lines)-1)/2)*36,x,'s'+ln+d)
    nt=S('n5',lambda:tsp('Lịch theo thông tin chủ đầu tư cung cấp, có thể thay đổi',ITT(25,450),INK2,pad=3))
    paste(fr,nt,540,1752,alpha=cl(prog(t,4.0,0.5)))
    white_dip(fr,i,N,lead=6,tail=6); return fr
def S6(i,src,st,D=4.6,N=138):
    BOXES.clear(); t=i/FPS; fr=bg_light(src,lerp(760,1000,e_io(t/D)),0.10)
    e=e_out3(prog(t,0.0,0.9)); top=lerp(1960,1010,e)
    blur_panel(fr,-60,top,W+60,H+160,rad=70,alpha=0.76,blur=18)
    l=Lay(); x=e_out3(prog(t,0.7,0.9)); l.line([(540-300*x,top+84),(540+300*x,top+84)],CORAL,4); l.comp(fr,1.0)
    kk=S('k6',lambda:tsp('HH2 · GAMUDA CITY · YÊN SỞ · HOÀNG MAI · HÀ NỘI',ITT(25,620),INK2,track=3)); 
    l1=S('l6a',lambda:tsp('Gamuda',FRZ(150,300,144),INK,pad=8)); l2=S('l6b',lambda:tsp('Central Park',FRZ(122,300,144,True),(30,60,100),pad=8))
    sm=S('sm6',lambda:tsp('3 toà × 40 tầng   ·   2.605 căn   ·   Nhận nhà Quý 3/2029',ITT(29,560),INK,pad=4))
    if kk.width>1000: kk=kk.resize((1000,int(kk.height*1000/kk.width)),Image.LANCZOS)
    reveal_up(fr,l1,540,top+205,prog(t,0.5,0.8)); reveal_up(fr,l2,540,top+345,prog(t,0.75,0.8))
    reveal_up(fr,kk,540,top+130,prog(t,0.6,0.6)); reveal_up(fr,sm,540,top+462,prog(t,1.3,0.6))
    x=prog(t,1.8,0.5)
    if x>0:
        pul=1+0.02*math.sin((t-1.8)*6) if x>=1 else 1
        cta=S('cta',lambda:pill('Nhận thông tin sớm  →',None,solid=CORAL,tsize=40,pad_x=60,minw=620))
        put(fr,cta,540,top+590,cl(x*3),scale=(0.8+0.2*e_back(x))*pul)
        nt=S('nt6',lambda:tsp('Nhắn tin để được tư vấn & đặt lịch tham quan nhà mẫu',ITT(27,480),INK2,pad=3)); paste(fr,nt,540,top+690,alpha=cl(prog(t,2.2,0.5)))
    fo=prog(t,D-0.7,0.7); white_mix(fr,fo*0.0); 
    white_dip(fr,i,N,lead=6,tail=0)
    if i>=N-14: white_mix(fr,(i-(N-14))/14.0)
    return fr
# ======================= runner
SCN={'S1':dict(clip='0377',t0=0.2,N=168,st=S1_state,fn=S1),'S2':dict(clip='0373',t0=1.0,N=210,st=S2_state,fn=S2),'S3':dict(clip='0372',t0=4.8,N=165,st=S3_state,fn=S3),'S4':dict(clip='0374',t0=24.0,N=144,st=lambda:{},fn=S4),'S5':dict(clip='0379',t0=13.0,N=144,st=lambda:{},fn=S5),'S6':dict(clip='0374',t0=38.5,N=138,st=lambda:{},fn=S6),'MAP':dict(clip='0372',t0=4.8,N=330,st=MAP_state,fn=MAP)}
def frames_for(name,a,b):
    c=SCN[name]; return src_frames(c['clip'],c['t0']+a/30.0,(b-a)/30.0+0.2)
def run(name,a,b,test=None):
    c=SCN[name]; st=c['st'](); out=None if test else Out(f'B_{name}_{a:04d}')
    for k,src in enumerate(frames_for(name,a,b)):
        i=a+k
        if i>=b: break
        if test is not None and i not in test: continue
        fr=c['fn'](i,src,st,N=c['N']) if name!='MAP' else c['fn'](i,None,st)
        if test is not None: cv2.imwrite(BD+f'test_{name}_{i}.jpg',cv2.resize(fr,None,fx=0.5,fy=0.5)); print(name,i,overlaps(),flush=True)
        else: out.write(fr)
    if out: out.close()
if __name__=='__main__':
    if sys.argv[1]=='test': run(sys.argv[2],0,SCN[sys.argv[2]]['N'],test=set(int(x) for x in sys.argv[3:]))
    else: run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
