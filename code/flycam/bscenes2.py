
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys; sys.path.insert(0,str(GM_B))
import bscenes as B
from bscenes import *
B2=(str(GM_B2) + '/')
def brackets(fr,x0,y0,x1,y1,m,f,L=54,th=6,col=CORAL):
    if f<=0: return
    x0-=m; y0-=m; x1+=m; y1+=m; l=min(L,(x1-x0)/3)*e_out3(f)
    c=Lay(); d=Lay()
    for (px,py,dx,dy) in ((x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)):
        pts=[(px,py+dy*l),(px,py),(px+dx*l,py)]
        c.line(pts,(255,255,255),th+5); d.line(pts,col,th)
    c.comp(fr,0.9*cl(f*3)); d.comp(fr,cl(f*3))
# ---------------- O : 0381 GAMUDA LAND sign opener
def O_state(): return dict(sg=np.load(B2+'O_sign.npy'))
def O(i,src,st,D=4.8,N=144):
    BOXES.clear(); t=i/FPS; sg=st['sg'][i]; cx=(sg[0]+sg[1])/2; ca=CropA(cx); s=ca.s
    fr=grade_light(ca.img(src)); veil(fr,0,640,0.80,0.74); veil(fr,640,930,0.74,0.0)
    kick=S('k1',lambda:tsp('GAMUDA CITY  ·  YÊN SỞ  ·  HÀ NỘI',ITT(28,650),INK,track=7))
    l1=S('t1',lambda:tsp('Gamuda',FRZ(200,300,144),INK,pad=10)); l2=S('t2',lambda:tsp('Central Park',FRZ(150,300,144,True),(30,60,100),pad=10))
    sub=S('s1',lambda:tsp('36.488 m²   ·   3 toà × 40 tầng   ·   2.605 căn',ITT(31,520),INK,pad=6))
    reveal_up(fr,kick,540,150,prog(t,0.5,0.6),'kick'); reveal_up(fr,l1,540,290,prog(t,0.7,0.9),'l1'); reveal_up(fr,l2,540,455,prog(t,1.0,0.9),'l2')
    x=e_out3(prog(t,1.6,0.9))
    if x>0:
        l=Lay(); l.line([(540-190*x,578),(540+190*x,578)],CORAL,4); l.comp(fr,1.0)
    reveal_up(fr,sub,540,645,prog(t,2.0,0.7),'sub')
    X0=(sg[0]-ca.x0)*s; X1=(sg[1]-ca.x0)*s; Y0=sg[2]*s; Y1=sg[3]*s
    brackets(fr,X0,Y0,X1,Y1,26,e_io(prog(t,2.4,0.8)))
    BOXES.append(('signO',(int(X0-30),int(Y0-30),int(X1+30),int(Y1+30)),1))
    white_dip(fr,i,N,lead=8,tail=6); return fr
# ---------------- S1b : 0377 VD3 + lakes, no title (title moved to opener)
def S1b(i,src,st,D=5.6,N=168):
    BOXES.clear(); t=i/FPS; cx=lerp(700,1250,e_io5(t/D)); ca=CropA(cx); H=st['H'][i]
    fr=grade_light(ca.img(src))
    for k,t0,fl in (('L',0.5,1.3),('M',0.9,1.3),('R',1.3,1.3)):
        water_draw(fr,ca,st['R'][k][i],TEALF,TEAL,e_io(prog(t,t0,fl)),0.24)
    f=lerp(0.22,1.0,e_io(prog(t,1.0,2.4)))
    if t>=1.0:
        Q=tr_pts(H,ca,VD1); draw_line_sheen(fr,np.array(Q),CORAL,10,f,sheen=True,headlen=240)
    Pv=lambda p:tr_pts(H,ca,[p])[0]
    a=cl(prog(t,2.4,0.4)*3)
    if a>0: lchip(fr,S('cVD',lambda:pill('VÀNH ĐAI 3 · ĐƯỜNG ĐỖ MƯỜI',None,solid=CORAL,tsize=27)),Pv((1150,655)),0,-120,a,'cVD',CORAL,pop=prog(t,2.4,0.4))
    a=cl(prog(t,2.2,0.4)*3)
    if a>0: lchip(fr,S('cL',lambda:pill('HỒ YÊN SỞ',None,solid=TEAL,tsize=26)),Pv((1172,347)),0,-70,a,'cL',TEAL,pop=prog(t,2.2,0.4))
    a=cl(prog(t,3.4,0.4)*3)
    if a>0: put(fr,S('c514',lambda:pill('Toà A cách Vành đai 3','khoảng 514 m',dot=CORAL,tsize=28,ssize=24)),540,1210,a,scale=0.85+0.15*e_back(prog(t,3.4,0.4)),name='c514')
    white_dip(fr,i,N,lead=6,tail=6); return fr
# ---------------- G : 0380 main gate + GAMUDA CITY sign, outro
def G_state(): return dict(sg=np.load(B2+'G_sign.npy'))
def G(i,src,st,D=5.0,N=150):
    BOXES.clear(); t=i/FPS; sg=st['sg'][i]; xs=(sg[0]+sg[1])/2; ys=(sg[2]+sg[3])/2; s=lerp(2.35,2.65,e_io(cl(t/D)))
    SX,SY=600,1420
    A=np.float32([[s,0,SX-s*xs],[0,s,SY-s*ys]])
    fr=grade_light(cv2.warpAffine(src,A,(W,H),flags=cv2.INTER_CUBIC)); white_mix(fr,0.04)
    e=e_out3(prog(t,0.0,0.9)); bot=lerp(170,830,e)
    blur_panel(fr,40,36,1040,bot,rad=70,alpha=0.80,blur=18)
    l=Lay(); x=e_out3(prog(t,0.7,0.9)); l.line([(540-300*x,108),(540+300*x,108)],CORAL,4); l.comp(fr,1.0)
    kk=S('k6',lambda:tsp('HH2 · GAMUDA CITY · YÊN SỞ · HOÀNG MAI · HÀ NỘI',ITT(25,620),INK2,track=3))
    l1=S('l6a',lambda:tsp('Gamuda',FRZ(150,300,144),INK,pad=8)); l2=S('l6b',lambda:tsp('Central Park',FRZ(122,300,144,True),(30,60,100),pad=8))
    sm=S('sm6',lambda:tsp('3 toà × 40 tầng   ·   2.605 căn   ·   Nhận nhà Quý 3/2029',ITT(29,560),INK,pad=4))
    if kk.width>940: kk=kk.resize((940,int(kk.height*940/kk.width)),Image.LANCZOS)
    reveal_up(fr,kk,540,160,prog(t,0.6,0.6)); reveal_up(fr,l1,540,248,prog(t,0.5,0.8)); reveal_up(fr,l2,540,388,prog(t,0.75,0.8)); reveal_up(fr,sm,540,505,prog(t,1.3,0.6))
    x=prog(t,1.8,0.5)
    if x>0:
        pul=1+0.02*math.sin((t-1.8)*6) if x>=1 else 1
        cta=S('cta',lambda:pill('Nhận thông tin sớm  →',None,solid=CORAL,tsize=40,pad_x=60,minw=620))
        put(fr,cta,540,640,cl(x*3),scale=(0.8+0.2*e_back(x))*pul)
        nt=S('nt6',lambda:tsp('Nhắn tin để được tư vấn & đặt lịch tham quan nhà mẫu',ITT(27,480),INK2,pad=3)); paste(fr,nt,540,742,alpha=cl(prog(t,2.2,0.5)))
    # sign brackets + gate chip (outside the lettering)
    hw=(sg[1]-sg[0])/2*s; hh=(sg[3]-sg[2])/2*s
    f=e_io(prog(t,0.9,0.8)); brackets(fr,SX-hw,SY-hh,SX+hw,SY+hh,44,f,L=52,th=6)
    top=SY-hh-44
    a=cl(prog(t,1.6,0.4)*3)
    if a>0: lchip(fr,S('cG',lambda:pill('CỔNG CHÍNH','Gamuda City · Yên Sở',dot=CORAL,tsize=36,ssize=26,pad_x=32)),np.array([SX,top]),0,-150,a,'cG',CORAL,pop=prog(t,1.6,0.4))
    BOXES.append(('signG',(int(SX-hw-30),int(SY-hh-30),int(SX+hw+30),int(SY+hh+30)),1))
    if i<6: white_mix(fr,1-i/6.0)
    if i>=N-14: white_mix(fr,(i-(N-14))/14.0)
    return fr
SCN['O']=dict(clip='0381',t0=11.4,N=144,st=O_state,fn=O)
SCN['S1b']=dict(clip='0377',t0=0.2,N=168,st=S1_state,fn=S1b)
SCN['G']=dict(clip='0380',t0=13.2,N=150,st=G_state,fn=G)
if __name__=='__main__':
    if sys.argv[1]=='test': B.run(sys.argv[2],0,SCN[sys.argv[2]]['N'],test=set(int(x) for x in sys.argv[3:]))
    else: B.run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
