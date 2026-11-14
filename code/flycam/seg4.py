
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys; from gl import *
OD=(str(WORK_DIR) + '/')
BJ=json.load(open(WK+'base17.json')); BASE=None
Z=17
def wpx(lat,lon):
    n=256*2**Z; return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
MPP0=156543.03*math.cos(math.radians(20.96))/2**Z   # m per base px
d=json.load(open(OD+'osm_sel.json'))['ways']; pos=json.load(open(OD+'abc_pos.json'))
T={k:tuple(v) for k,v in pos['towers'].items()}
G=lambda f:[w['pts'] for w in d.values() if f(w['tags']) and len(w['pts'])>1]
VD3=G(lambda t:'Vành đai 3' in t.get('name','') and t.get('highway')=='motorway')
TAM=G(lambda t:t.get('name','').startswith('Đường Tam Trinh') and t.get('highway') in('secondary','construction'))
PVCG=G(lambda t:t.get('name')=='Đường cao tốc Pháp Vân - Cầu Giẽ')
QL1=G(lambda t:t.get('name') in('Đường Ngọc Hồi','Đường Giải Phóng') and t.get('highway') in('trunk','primary'))
LAKES=[d[i]['pts'] for i in ('177322598','702672000','702672001')]
HH2=[(20.95991,105.85827),(20.95994,105.8615),(20.95881,105.8615),(20.95844,105.85853),(20.9588,105.8582)]
NN=(20.96500,105.84320); PV=(20.96281,105.84824); QLP=(20.9659,105.8415); TAMP=(20.96378,105.86870)
route=[(b,a) for a,b in json.load(open(OD+'route_Bến_xe.json'))]
def seg(lines,lo1,lo2,la1=-90,la2=90):
    best=None
    for L in lines:
        P=[p for p in L if lo1<=p[1]<=lo2 and la1<=p[0]<=la2]
        if len(P)>=2:
            dd=math.hypot(P[0][0]-P[-1][0],P[0][1]-P[-1][1])
            if not best or dd>best[0]: best=(dd,P)
    return best[1]
# main line geometry for drawing (ordered polylines)
def longest(lines,lo1,lo2,la1=-90,la2=90):
    return seg(lines,lo1,lo2,la1,la2)
VD3_L=[ [p for p in L if 105.848<=p[1]<=105.874 and 20.960<=p[0]<=20.970] for L in VD3]; VD3_L=[L for L in VD3_L if len(L)>=2]
TAM_L=[[p for p in L if 20.9625<=p[0]<=20.9855 and 105.862<=p[1]<=105.872] for L in TAM]; TAM_L=[L for L in TAM_L if len(L)>=2]
PV_L=[[p for p in L if 105.842<=p[1]<=105.862 and 20.9285<=p[0]<=20.9665] for L in PVCG]; PV_L=[L for L in PV_L if len(L)>=2]
QL_L=[[p for p in L if 105.8375<=p[1]<=105.856 and 20.9285<=p[0]<=20.9686] for L in QL1]; QL_L=[L for L in QL_L if len(L)>=2]
def chain(lines,start):
    """order segments into one polyline greedy from nearest to start"""
    L=[list(x) for x in lines]; out=[]; cur=start
    while L:
        best=None
        for i,s in enumerate(L):
            for rev in (0,1):
                p=s[::-1] if rev else s; dd=math.hypot(p[0][0]-cur[0],p[0][1]-cur[1])
                if best is None or dd<best[0]: best=(dd,i,p)
        _,i,p=best; out.append(p); cur=p[-1]; L.pop(i)
    return out
CAMS=[(0.0,(20.9596,105.8607),1.20),(2.6,(20.9596,105.8607),1.30),(5.4,(20.9622,105.8630),2.0),(8.0,(20.9622,105.8630),2.0),(10.2,(20.9575,105.8545),3.0),(99,(20.9575,105.8545),3.0)]
def cam_at(t):
    for (ta,ca,ma),(tb,cb,mb) in zip(CAMS,CAMS[1:]):
        if ta<=t<tb:
            x=e_io5(prog(t,ta,tb-ta)); 
            if tb==99: return ca,ma
            # interpolate in log-mpp, linear center
            return (lerp(ca[0],cb[0],x),lerp(ca[1],cb[1],x)),math.exp(lerp(math.log(ma),math.log(mb),x))
    return CAMS[-1][1],CAMS[-1][2]
class Cam:
    def __init__(s,c,mpp):
        s.cx,s.cy=wpx(*c); s.k=MPP0/mpp; s.mpp=mpp
    def p(s,lat,lon):
        x,y=wpx(lat,lon); return np.array([(x-s.cx)*s.k+W/2,(y-s.cy)*s.k+H/2])
    def P(s,pts): return np.array([s.p(a,b) for a,b in pts])
def get_base():
    global BASE
    if BASE is None:
        im=cv2.imread(WK+'base17.png'); BASE=(im,cv2.resize(im,None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA))
    return BASE
def render_base(cam):
    full,half=get_base()
    # screen = (base - c)*k + W/2 ; base coords = world - ox
    cxb,cyb=cam.cx-BJ['ox'],cam.cy-BJ['oy']
    if cam.k>=0.7: img,sc,cx_,cy_=full,1.0,cxb,cyb
    else: img,sc,cx_,cy_=half,0.5,cxb*0.5,cyb*0.5
    k=cam.k/sc; A=np.float32([[k,0,W/2-cx_*k],[0,k,H/2-cy_*k]])
    return cv2.warpAffine(img,A,(W,H),flags=cv2.INTER_LINEAR if k<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def ssc(im,f=0.5): return im.resize((int(im.width*f),int(im.height*f)),Image.LANCZOS)
def card_sprite(title,sub=None,accent=GOLD,tsize=30,ssize=21):
    SS=2; ft,fs=BV('ExtraBold',tsize*SS),BV('Medium',ssize*SS); tmp=ImageDraw.Draw(Image.new('L',(1,1)))
    tb=tmp.textbbox((0,0),title,font=ft); w=tb[2]-tb[0]; h=tb[3]-tb[1]; sh=0
    if sub: sb=tmp.textbbox((0,0),sub,font=fs); w=max(w,sb[2]-sb[0]); sh=sb[3]-sb[1]+8*SS
    pad=14*SS; bw,bh=w+2*pad+6*SS,h+sh+2*pad; im=Image.new('RGBA',(bw,bh),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,bw-1,bh-1],radius=10*SS,fill=(14,20,28,238),outline=(240,236,226,90),width=int(1.5*SS)); d.rectangle([0,8*SS,6*SS,bh-8*SS],fill=accent+(255,))
    d.text((pad+6*SS-tb[0],pad-tb[1]),title,font=ft,fill=(250,247,240,255))
    if sub: d.text((pad+6*SS-sb[0],pad+h+8*SS-sb[1]),sub,font=fs,fill=(226,214,186,255))
    return ssc(im)
def road_label(txt,P,size=24,color=GOLD,frac=0.5):
    """sprite rotated to line angle; returns (img, midpoint-frac index data)"""
    SS=2; f=BV('Bold',size*SS); tmp=ImageDraw.Draw(Image.new('L',(1,1))); bb=tmp.textbbox((0,0),txt,font=f); tw,th=bb[2]-bb[0],bb[3]-bb[1]; pad=10*SS
    im=Image.new('RGBA',(tw+2*pad,th+2*pad),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,im.width-1,im.height-1],radius=8*SS,fill=(16,22,30,225),outline=color+(150,),width=int(1.5*SS)); d.text((pad-bb[0],pad-bb[1]),txt,font=f,fill=color+(255,))
    return ssc(im)
def pin_sprite(letter,r=14,color=(196,72,60)):
    SS=4; R=r*SS; w=int(R*2.6); h=int(R*3.6); im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); cx=w/2; cy=R*1.2
    d.polygon([(cx,h-4),(cx-R*0.78,cy+R*0.62),(cx+R*0.78,cy+R*0.62)],fill=color+(255,)); d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=color+(255,),outline=(250,245,235,255),width=int(2*SS))
    f=BV('ExtraBold',int(R*1.15)); bb=d.textbbox((0,0),letter,font=f); d.text((cx-(bb[2]+bb[0])/2,cy-(bb[3]+bb[1])/2),letter,font=f,fill=(255,255,255,255))
    return ssc(im,1/SS)   # tip at bottom-center
def dot_sprite(color,r=10):
    SS=4; R=r*SS; im=Image.new('RGBA',(R*2+8*SS,R*2+8*SS),(0,0,0,0)); d=ImageDraw.Draw(im); c=R+4*SS
    d.ellipse([c-R,c-R,c+R,c+R],fill=(250,247,240,255),outline=color+(255,),width=3*SS); d.ellipse([c-R*0.45,c-R*0.45,c+R*0.45,c+R*0.45],fill=color+(255,)); return ssc(im,1/SS)
def hdr_sprite(title,sub):
    SS=2; ft=BV('ExtraBold',40*SS); fs=BV('SemiBold',23*SS); tmp=ImageDraw.Draw(Image.new('L',(1,1))); tb=tmp.textbbox((0,0),title,font=ft); sb=tmp.textbbox((0,0),sub,font=fs)
    w=max(tb[2]-tb[0],sb[2]-sb[0])+60*SS; h=(tb[3]-tb[1])+(sb[3]-sb[1])+56*SS; im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],radius=12*SS,fill=(14,20,28,232)); d.rectangle([0,12*SS,7*SS,h-12*SS],fill=GOLD+(255,))
    d.text((30*SS-tb[0],20*SS-tb[1]),title,font=ft,fill=(250,247,240,255)); d.text((30*SS-sb[0],20*SS+(tb[3]-tb[1])+14*SS-sb[1]),sub,font=fs,fill=(226,214,186,255)); return ssc(im)
def nearest_on_polyline(pt,lines):
    best=None
    for L in lines:
        for a,b in zip(L,L[1:]):
            ax,ay=a; bx,by=b; px,py=pt; dx,dy=bx-ax,by-ay; tt=cl(((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy+1e-18)); q=(ax+tt*dx,ay+tt*dy)
            dd=math.hypot((q[0]-px)*104000,(q[1]-py)*110600)
            if not best or dd<best[0]: best=(dd,q)
    return best

DURM=15.7
def clip_lines(lines,start,f,maxd):
    """reveal polylines by geodesic distance from start (<= f*maxd metres)"""
    thr=f*maxd; out=[]
    dist=lambda p:math.hypot((p[0]-start[0])*110600,(p[1]-start[1])*104000)
    for L in lines:
        cur=[]
        for a,b in zip(L,L[1:]):
            da,db=dist(a),dist(b)
            if da<=thr and db<=thr:
                if not cur: cur=[a]
                cur.append(b)
            elif da<=thr<db:
                tt=(thr-da)/(db-da); q=(a[0]+(b[0]-a[0])*tt,a[1]+(b[1]-a[1])*tt)
                if not cur: cur=[a]
                cur.append(q); out.append(cur); cur=[]
            elif db<=thr<da:
                tt=(thr-db)/(da-db); q=(b[0]+(a[0]-b[0])*tt,b[1]+(a[1]-b[1])*tt)
                out.append([q,b]); cur=[]
            else:
                if cur and len(cur)>1: out.append(cur)
                cur=[]
        if len(cur)>1: out.append(cur)
    return out
CEN=(sum(T[k][0] for k in 'ABC')/3,sum(T[k][1] for k in 'ABC')/3)
A_VD=(514,(20.96390540643649,105.86152745774545)); C_LAKE=(146,(20.9604001,105.8585488))
print('A->VD3',A_VD,'C->lake',C_LAKE) if __name__=='__main__' else None
SPR={}
def S(key,fn):
    if key not in SPR: SPR[key]=fn()
    return SPR[key]
def card_place(ax,ay,dx,dy,sp):
    bw,bh=sp.size; bx=ax+dx-(bw/2 if dx==0 else (0 if dx>0 else bw)); by=ay+dy-(bh/2 if dy==0 else (0 if dy>0 else bh)); return bx,by,bw,bh
BOXES=[]
def put_card(fr,anchor,dx,dy,sp,t0,t,tout=None,leader=True,name=''):
    x=prog(t,t0,0.4); a=cl(x*3)
    if tout is not None: a*=1-prog(t,tout,0.5)
    if a<=0.01: return
    bx,by,bw,bh=card_place(anchor[0],anchor[1],dx,dy,sp); sl=(1-e_out3(x))*18
    if leader:
        ex=min(max(anchor[0],bx),bx+bw); ey=min(max(anchor[1],by),by+bh)
        l=Lay(); l.line([anchor,(ex,ey+sl)],(240,236,226),2); l.comp(fr,0.9*a)
    paste(fr,sp,bx+bw/2,by+bh/2+sl,alpha=a,anchor='c'); BOXES.append((name,(bx,by,bx+bw,by+bh),a))
def render(t):
    BOXES.clear()
    c,mpp=cam_at(t); cam=Cam(c,mpp); fr=render_base(cam)
    # lakes
    la=e_out3(prog(t,5.4,0.9))
    if la>0:
        l=Lay()
        for Lk in LAKES: P=cam.P(Lk); l.poly(P,LAKE,alpha=int(48*la)); l.line(np.vstack([P,P[:1]]),LAKE,3,alpha=int(210*la))
        l.comp(fr,1.0)
    # roads
    l=Lay(); P=lambda lines:[cam.P(x) for x in lines]
    f=e_io(prog(t,2.9,1.3))
    if f>0:
        for q in P(clip_lines(VD3_L,(20.9640,105.8615),f,4200)): l.line(q,GOLD,9)
    f=e_io(prog(t,4.6,1.0))
    if f>0:
        for q in P(clip_lines(TAM_L,(20.9638,105.8688),f,2100)):
            for a,b in dashed(q,22,12): l.line([a,b],IVORY,7)
    f=e_io(prog(t,11.2,1.0))
    if f>0:
        for q in P(clip_lines(PV_L,PV,f,4200)): l.line(q,GOLD,7)
    f=e_io(prog(t,12.6,1.0))
    if f>0:
        for q in P(clip_lines(QL_L,QLP,f,4200)): l.line(q,COPPER,7)
    l.comp(fr,1.0)
    f=e_io(prog(t,8.8,2.2))
    if f>0:
        l=Lay(); q=partial(cam.P(route),f); l.line(q,CYAN,6); l.glow_comp(fr,blur=8,gain=0.8,shadow=3)
    # lot polygon
    pf=e_io(prog(t,0.2,1.0))
    if pf>0:
        l=Lay(); Pp=cam.P(HH2); l.poly(Pp,(95,200,200),alpha=int(72*pf)); l.line(poly_perim_partial(Pp,pf),(120,220,220),3); l.comp(fr,1.0)
    cen=cam.p(*CEN)
    # rings
    for (t0,t1,Rm,lab,tout) in [(2.4,3.6,1000,'BÁN KÍNH 1 KM',9.6),(10.3,11.3,2000,'BÁN KÍNH 2 KM',99)]:
        x=e_out3(prog(t,t0,t1-t0)); fa=1-prog(t,tout,0.6) if tout<90 else 1
        if x>0 and fa>0:
            r=Rm/cam.mpp*x; th=np.linspace(0,2*math.pi,181); ring=np.c_[cen[0]+r*np.cos(th),cen[1]+r*np.sin(th)]
            l=Lay()
            for a,b in dashed(ring,18,14): l.line([a,b],(240,236,226),2)
            l.comp(fr,0.85*fa)
            if x>=1:
                sp=S('ring'+lab,lambda:card_sprite(lab,None,accent=(240,236,226),tsize=22)); top=(cen[0],cen[1]-r)
                paste(fr,sp,top[0],top[1],alpha=fa); BOXES.append(('ring'+lab,(top[0]-sp.width/2,top[1]-sp.height/2,top[0]+sp.width/2,top[1]+sp.height/2),fa))
    # connectors A->VD3, C->lake
    x=e_io(prog(t,4.3,0.5))
    if x>0:
        a=cam.p(*T['A']); b=cam.p(*A_VD[1]); fa=1-prog(t,7.4,0.5); l=Lay()
        for s_,e_ in dashed([a,a+(b-a)*x],10,8): l.line([s_,e_],(250,247,240),3)
        l.comp(fr,fa)
    x=e_io(prog(t,6.3,0.5))
    if x>0:
        a=cam.p(*T['C']); b=cam.p(*C_LAKE[1]); fa=1-prog(t,7.4,0.5); l=Lay()
        for s_,e_ in dashed([a,a+(b-a)*x],10,8): l.line([s_,e_],(250,247,240),3)
        l.comp(fr,fa)
    # dots
    for tt,pt,col in [(11.0,NN,CYAN),(12.2,PV,GOLD),(13.6,QLP,COPPER),(4.9,TAMP,IVORY)]:
        x=prog(t,tt-0.25,0.3)
        if x>0:
            sp=S('dot'+str(col),lambda:dot_sprite(col,10)); p=cam.p(*pt); paste(fr,sp,p[0],p[1],scale=0.4+0.6*e_back(x))
    # pins
    for k,tt in [('C',0.5),('B',0.7),('A',0.9)]:
        x=prog(t,tt,0.6)
        if x>0:
            sp=S('pin'+k,lambda:pin_sprite(k,14)); p=cam.p(*T[k]); drop=(1-e_out3(min(1,x*1.4)))*-140
            bounce=abs(math.sin(x*math.pi*2.2))*(1-x)*14 if x>0.7 else 0
            paste(fr,sp,p[0],p[1]+drop-bounce,alpha=cl(x*4),anchor='bc')
    # road labels
    x=prog(t,4.2,0.4)
    if x>0:
        sp=S('lVD',lambda:road_label('VÀNH ĐAI 3 · ĐƯỜNG ĐỖ MƯỜI',None,24,GOLD)); p=cam.p(20.96425,105.8590); paste(fr,sp,p[0],p[1],alpha=cl(x*3)); BOXES.append(('lVD',(p[0]-sp.width/2,p[1]-sp.height/2,p[0]+sp.width/2,p[1]+sp.height/2),cl(x*3)))
    # cards ------
    pA,pB,pC=cam.p(*T['A']),cam.p(*T['B']),cam.p(*T['C'])
    put_card(fr,pB,0,100,S('cB',lambda:card_sprite('3 TOÀ × 40 TẦNG','2.605 căn · 36.488 m²',accent=(120,220,220),tsize=28,ssize=20)),1.3,t,tout=7.0,leader=True,name='cB')
    mid=(cam.p(*T['A'])+cam.p(*A_VD[1]))/2
    put_card(fr,mid,16,0,S('cVD',lambda:card_sprite('A → VÀNH ĐAI 3','khoảng 514 m',accent=GOLD,tsize=26,ssize=20)),4.5,t,tout=7.4,name='cVD')
    put_card(fr,cam.p(*TAMP),-14,-75,S('cTam',lambda:card_sprite('ĐƯỜNG TAM TRINH','khoảng 1,4 km · 3 phút',accent=IVORY,tsize=24,ssize=19)),5.4,t,tout=7.4,name='cTam')
    put_card(fr,cam.p(20.9700,105.8590),0,0,S('cLake',lambda:card_sprite('HỒ YÊN SỞ',None,accent=LAKE,tsize=26)),5.8,t,leader=False,name='cLake')
    mid2=(cam.p(*T['C'])+cam.p(*C_LAKE[1]))/2
    put_card(fr,mid2,-14,40,S('c150',lambda:card_sprite('C → HỒ','khoảng 150 m',accent=LAKE,tsize=24,ssize=19)),6.6,t,tout=7.4,name='c150')
    # wide cards
    put_card(fr,pB,0,110,S('cLot',lambda:card_sprite('GAMUDA CENTRAL PARK','HH2 · toà A – B – C',accent=(120,220,220),tsize=24,ssize=19)),9.4,t,name='cLot') if t>=9.4 else None
    put_card(fr,cam.p(*NN),30,-95,S('cNN',lambda:card_sprite('BẾN XE NƯỚC NGẦM','khoảng 4,5 km · 6 phút',accent=CYAN,tsize=23,ssize=18)),11.0,t,name='cNN')
    put_card(fr,cam.p(*PV),0,80,S('cPV',lambda:card_sprite('NÚT PHÁP VÂN · CAO TỐC PV–CG','khoảng 3,9 km · 6 phút',accent=GOLD,tsize=21,ssize=18)),12.2,t,name='cPV')
    put_card(fr,cam.p(*QLP),20,-210,S('cQL',lambda:card_sprite('QUỐC LỘ 1A','khoảng 4,4 km · 6 phút',accent=COPPER,tsize=23,ssize=18)),13.6,t,name='cQL')
    # header + footer
    hx=prog(t,0.0,0.5); sp=S('hdr',lambda:hdr_sprite('GAMUDA CENTRAL PARK','Yên Sở · Hoàng Mai · Hà Nội'))
    paste(fr,sp,36-(1-e_out3(hx))*500,60,anchor='tl'); BOXES.append(('hdr',(36,60,36+sp.width,60+sp.height),1))
    ft=S('ftr',lambda:text_rgba('Nền: Esri World Imagery · Đường, hồ: © OpenStreetMap · Thời gian ô tô theo OSRM, không tính kẹt xe · Vị trí toà ±30 m',BV('Regular',17),(205,200,190),pad=2))
    shade_grad(fr,H-60,H,0.0,0.7); paste(fr,ft,W/2,H-22,alpha=0.9)
    vignette(fr,0.35)
    return fr
def overlaps():
    bad=[]
    B=[b for b in BOXES if b[2]>0.5]
    for i in range(len(B)):
        for j in range(i+1,len(B)):
            a,b=B[i][1],B[j][1]
            if a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]: bad.append((B[i][0],B[j][0]))
    for n,bx,a in B:
        if a>0.5 and (bx[0]<0 or bx[1]<0 or bx[2]>W or bx[3]>H): bad.append(('OOB',n))
    return bad
def main():
    a,b=int(sys.argv[1]),int(sys.argv[2]); out=Out(f's4_map_{a:04d}')
    for i in range(a,b): out.write(render(i/FPS))
    out.close()
if __name__=='__main__':
    if sys.argv[1]=='test':
        for tt in [float(x) for x in sys.argv[2:]]:
            fr=render(tt); cv2.imwrite(f'{str(GM_FR)}/s4_{tt}.png',fr); print(tt,overlaps())
    else: main()
