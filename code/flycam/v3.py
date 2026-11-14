
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys; from gl import *
import v2
from v2 import *
import seg1,seg2
from water import *
from wm import water_cand
LK=(140,228,224)
OSM_PT_C2POND=np.float32([853,486])   # OSM nearest pond point of C projected into 0372 frame0 (H0 model, yaw 338)
# ---------- refined geometry (0372 frame0, t=11.5 s)
LOT372=np.float32([(340,704),(530,556),(700,527),(800,520),(1050,503),(1400,560),(1650,619),(1860,760),(1872,905),(1845,1038),(1800,1030),(1600,982),(1400,940),(1200,898),(1000,862),(850,840),(700,795),(550,750),(430,718)])
VD3c=np.float32([(75,102),(300,120),(500,140),(700,168),(900,190),(1000,203),(1220,230),(1420,255),(1620,272),(1820,298),(1915,308)])
POND=np.float32([(827,353),(850,343),(890,335),(935,333),(950,328),(995,323),(1040,327),(1062,335),(1090,342),(1110,352),(1120,362),(1130,375),(1150,390),(1148,402),(1130,402),(1110,400),(1090,405),(1070,412),(1045,415),(1020,420),(1000,418),(992,404),(988,385),(980,368),(968,368),(960,382),(945,392),(925,388),(895,386),(865,383),(845,370),(835,360)])
class PondTracker:
    def __init__(s,poly,size,ema=0.5): s.poly=poly; s.W,s.H=size; s.ema=ema; s.P=None; s.prevH=None
    def step(s,frame,Hi):
        P=cv2.perspectiveTransform(s.poly.reshape(-1,1,2),Hi).reshape(-1,2)
        x0,y0=np.maximum(P.min(0)-45,0).astype(int); x1,y1=np.minimum(P.max(0)+45,[s.W,s.H]).astype(int)
        c=frame[y0:y1,x0:x1].copy(); Q=P-[x0,y0]; sc=np.sqrt(abs(np.linalg.det(Hi[:2,:2])))
        pm=np.zeros(c.shape[:2],np.uint8); cv2.fillPoly(pm,[np.int32(Q)],255)
        k1=int(max(3,round(29*sc)))|1; k2=int(max(3,round(25*sc)))|1
        dil=cv2.dilate(pm,np.ones((k1,k1),np.uint8)); er=cv2.erode(pm,np.ones((k2,k2),np.uint8))
        m=np.full(c.shape[:2],cv2.GC_BGD,np.uint8); m[dil>0]=cv2.GC_PR_BGD; m[pm>0]=cv2.GC_PR_FGD; m[er>0]=cv2.GC_FGD
        bg=np.zeros((1,65)); fg=np.zeros((1,65))
        try: cv2.grabCut(c,m,None,bg,fg,4,cv2.GC_INIT_WITH_MASK)
        except Exception: pass
        res=((m==cv2.GC_FGD)|(m==cv2.GC_PR_FGD)).astype(np.uint8)
        full=np.zeros((s.H,s.W),np.float32); full[y0:y1,x0:x1]=res
        if s.P is not None and s.prevH is not None:
            full=s.ema*full+(1-s.ema)*cv2.warpPerspective(s.P,Hi@np.linalg.inv(s.prevH),(s.W,s.H))
        s.P=full; s.prevH=Hi.copy()
        mb=(full>0.5).astype(np.uint8)*255
        mb=cv2.morphologyEx(mb,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); return mb
def draw_runs(lay,runs,col,th,f=1.0,alpha=255):
    tot=sum(np.sum(np.hypot(*np.diff(r,axis=0).T)) for r in runs if len(r)>1)
    lim=tot*f; acc=0
    for r in runs:
        if len(r)<2: continue
        L=np.sum(np.hypot(*np.diff(r,axis=0).T))
        if acc+L<=lim: lay.line(r,col,th,alpha=alpha)
        else:
            if lim-acc>1: lay.line(partial(r,(lim-acc)/L),col,th,alpha=alpha)
            break
        acc+=L
def comp_runs(mb,W_,H_,sig=2.5): 
    S,c=contours_of(mb,sig=sig)
    if c is None: return [],None
    return runs_without_border(S,W_,H_),S
def best_anchor(mask,xr,yr,prev=None,a=0.15):
    """max distance-transform point of mask inside box xr,yr (source coords); EMA smoothed"""
    sub=np.zeros_like(mask); x0,x1=int(xr[0]),int(xr[1]); y0,y1=int(yr[0]),int(yr[1]); sub[max(y0,0):y1,max(x0,0):x1]=mask[max(y0,0):y1,max(x0,0):x1]
    sm=cv2.resize(sub,None,fx=0.25,fy=0.25,interpolation=cv2.INTER_AREA); dt=cv2.distanceTransform((sm>127).astype(np.uint8),cv2.DIST_L2,3)
    if dt.max()<3: return prev
    y,x=np.unravel_index(dt.argmax(),dt.shape); p=np.array([x*4+2,y*4+2],float)
    return p if prev is None else prev*(1-a)+p*a
# ======================== FC-A3 : 0369
def fca3(D=5.5,I0=129,out_name='v3_fca'):
    HS=np.load(WK+'H4_369.npy'); out=Out(out_name)
    sp={k:pin_sprite(k,22) for k in 'ABC'}
    tags={'C':card_sprite('TOÀ C','gần hồ nhất · phía Tây',accent=(120,220,220),tsize=28,ssize=20),'B':card_sprite('TOÀ B','ở giữa',accent=(120,220,220),tsize=28,ssize=20),'A':card_sprite('TOÀ A','gần đường · phía Đông',accent=(120,220,220),tsize=28,ssize=20)}
    kenh=road_label('KÊNH KIM NGƯU',None,24,LAKE).rotate(90,expand=True)
    cVD=card_sprite('VÀNH ĐAI 3','khoảng 514 m từ toà A',accent=GOLD,tsize=26,ssize=20); cTam=card_sprite('ĐƯỜNG TAM TRINH','khoảng 1,4 km · 3 phút',accent=IVORY,tsize=25,ssize=20)
    hdr=card_sprite('HƯỚNG TÂY – TÂY BẮC',None,accent=CYAN,tsize=22)
    cw=[card_sprite('BẾN XE NƯỚC NGẦM','khoảng 4,5 km · 6 phút',accent=CYAN,tsize=22,ssize=18),card_sprite('NÚT PHÁP VÂN · CAO TỐC PV–CG','khoảng 3,9 km · 6 phút',accent=GOLD,tsize=20,ssize=18),card_sprite('QUỐC LỘ 1A','khoảng 4,4 km · 6 phút',accent=COPPER,tsize=22,ssize=18)]
    allw=[hdr]+cw; pos=[]; y=70
    for c in allw: pos.append((790-c.width/2,y+c.height/2)); y+=c.height+12
    ARR=[('VD',PINS_A['A'],(1,0.08),GOLD,1.4),('TAM',PINS_A['A'],(0.53,0.85),IVORY,2.4),('W',PINS_A['B'],(0.33,-0.94),CYAN,3.4)]
    kx=None; ky_anchor=(30,560)
    for i,src in enumerate(src_frames('0369',0.3+I0/30.0,D)):
        if I0+i>=len(HS): break
        BOXES.clear(); t=i/FPS; Hi=HS[I0+i]; fr=src
        tr=lambda p:cv2.perspectiveTransform(np.float32(p).reshape(-1,1,2),Hi).reshape(-1,2)
        tint(fr,0.92,1.02)
        cand=water_cand(src); n,lab,st,_=cv2.connectedComponentsWithStats(cand)
        lay=Lay(); wl=Lay()
        fw=e_io(prog(t,0.15,1.2)); kmask=None
        for l in range(1,n):
            if st[l,4]>15000:
                mb=cv2.dilate((lab==l).astype(np.uint8)*255,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
                runs,S=comp_runs(mb,W,H)
                if fw>0: wl.poly(S,LK,alpha=int(34*fw)) if S is not None else None; draw_runs(wl,runs,LK,6,fw)
                if st[l,0]<5 and st[l,1]+st[l,3]>500 : kmask=(lab==l)
        wl.glow_comp(fr,blur=8,gain=0.8,shadow=3)
        P=tr(seg1.POLY); lay.poly(P,(255,214,64),alpha=14); lay.line(np.vstack([P,P[:1]]),(255,214,64),6)
        tips={}
        for nm,org,d,col,t0 in ARR:
            f=e_io(prog(t,t0,1.0)); d=np.array(d); p0=tr([org])[0]; far=tr([np.array(org)+d*4000])[0]
            p1=clip_ray(p0,far-p0,m=30); tips[nm]=p1; arrow(lay,p0,p1,col,f)
        lay.glow_comp(fr,blur=12,gain=0.9,shadow=5)
        x=prog(t,0.3,0.4)
        if x>0:
            ap=tr([ky_anchor])[0]; yy=int(np.clip(ap[1],60,H-60)); cx_=ap[0]
            if kmask is not None:
                row=np.where(kmask[yy-8:yy+8,:].any(0))[0]
                if len(row): cx_=max(row.max()/2,kenh.width/2+2)
            kx=cx_ if kx is None else kx*0.8+cx_*0.2
            paste(fr,kenh,kx,yy,alpha=cl(x*3)); BOXES.append(('kenh',(kx-kenh.width/2,yy-kenh.height/2,kx+kenh.width/2,yy+kenh.height/2),1))
        for k,t0 in [('C',0.2),('B',0.5),('A',0.8)]:
            p=tr([PINS_A[k]])[0]; pin_draw(fr,sp[k],p,t0,t); tag(fr,tags[k],p,-30,-40,t0+0.45,t,'tag'+k)
        d0=tr([(100,100),(200,100)]); compass_draw(fr,(110,150),d0[1]-d0[0],0.2,t)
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
        if i in (60,150): print('overlaps',i,overlaps())
        out.write(fr)
    out.close(); json.dump(dict(frames=out.n),open(WK+'ev_v3a.json','w'))
# ======================== FC-B3 : 0372
def fcb3(D=9.0,out_name='v3_fcb',debug=None):
    HS=np.load(WK+'H4_372.npy'); out=Out(out_name)
    sp={k:pin_sprite(k,22) for k in 'ABC'}
    cLW=card_sprite('HỒ CÔNG VIÊN YÊN SỞ',None,accent=LAKE,tsize=24); cLN=card_sprite('HỒ YÊN SỞ',None,accent=LAKE,tsize=26)
    c150=card_sprite('TOÀ C ĐẾN HỒ','khoảng 150 m',accent=LAKE,tsize=26,ssize=20); cVDn=card_sprite('TOÀ A ĐẾN VÀNH ĐAI 3','khoảng 514 m',accent=GOLD,tsize=26,ssize=20)
    lVD=road_label('VÀNH ĐAI 3 · ĐƯỜNG ĐỖ MƯỜI',None,26,GOLD); lK=road_label('KÊNH KIM NGƯU',None,26,LAKE)
    H0,Hc,wpos,u,v=setup372()
    wt=WaterTracker({'W':(375,470),'N':(1200,150),'canal':(900,980)},(1920,1080)); pt=PondTracker(POND,(1920,1080))
    anc={}; shore=None; shore0=None; lv_prev=None; C_ground=np.float32([770,664])
    for i,src in enumerate(src_frames('0372',11.5,D)):
        if i>=len(HS): break
        BOXES.clear(); t=i/FPS; Hi=HS[i]; cx=lerp(600,1480,e_io5(t/D)); A=crop_A(cx); x0=cx-CWID/2; x1=cx+CWID/2
        masks=wt.step(src,Hi); masks['pond']=pt.step(src,Hi)
        fr=cv2.warpAffine(src,A,(W,H),flags=cv2.INTER_CUBIC); tint(fr,0.92,1.0)
        def tr(p): q=cv2.perspectiveTransform(np.float32(p).reshape(-1,1,2),Hi).reshape(-1,2); return apply(A,q)
        lay=Lay(); lay2=Lay(); R={}
        for k,mb in masks.items(): R[k]=comp_runs(mb,1920,1080,sig=2.5 if k!='pond' else 2.0)
        def lake(k,t0,dur,th=5):
            f=e_io(prog(t,t0,dur)); runs,S=R[k]
            if f<=0 or S is None: return
            lay.poly(apply(A,S),LK,alpha=int(36*f)); draw_runs(lay,[apply(A,r) for r in runs],LK,th,f)
        lake('W',0.2,1.4,6); lake('pond',1.1,1.0,6); lake('N',6.3,1.3,6)
        f=e_io(prog(t,2.2,3.2))
        if f>0:
            P=tr(LOT372); lay.poly(P,(255,214,64),alpha=int(22*e_out3(prog(t,2.2,1.2)))); lay.line(poly_perim_partial(P,f),(255,214,64),7)
        f=e_io(prog(t,3.9,3.4))
        if f>0: lay.line(partial(tr(VD3c),f),(232,196,120),11)
        # dashed C -> nearest pond shore point (nearest to OSM-projected point)
        f=e_io(prog(t,1.5,0.9)); runs,S=R['pond']
        if f>0 and S is not None:
            tgt=cv2.perspectiveTransform(OSM_PT_C2POND.reshape(1,1,2),Hi)[0,0]
            j=np.argmin(np.linalg.norm(S-tgt,axis=1)); e0=cv2.perspectiveTransform(S[j].reshape(1,1,2).astype(np.float32),np.linalg.inv(Hi))[0,0]; shore0=e0 if shore0 is None else shore0*0.7+e0*0.3; shore=cv2.perspectiveTransform(shore0.reshape(1,1,2).astype(np.float32),Hi)[0,0]
            a=tr([C_ground])[0]; b=apply(A,[shore])[0]
            ds=dashed([a,b],20,13,upto=f)
            for s_,e_ in ds: lay.line([s_,e_],(10,14,20),10)
            for s_,e_ in ds: lay.line([s_,e_],(160,240,240),6)
            if f>=1: lay.circle(b,9,(160,240,240)); lay.circle(b,9,(10,14,20),th=3)
        f=e_io(prog(t,7.0,0.9))
        if f>0:
            a,b=tr([PINS_B['A']])[0],tr([(1650,296)])[0]; ds=dashed([a,b],18,11,upto=f)
            for s_,e_ in ds: lay.line([s_,e_],(10,14,20),10)
            for s_,e_ in ds: lay.line([s_,e_],(255,236,170),6)
        lay.glow_comp(fr,blur=12,gain=0.9,shadow=5)
        for k,t0 in [('C',1.0),('B',3.2),('A',5.0)]:
            p=tr([PINS_B[k]])[0]; pin_draw(fr,sp[k],p,t0,t)
        def lab_on(sp_,key,t0,name,xr,yr,tout=None,dx=0,dy=0):
            x=prog(t,t0,0.4); a=cl(x*3)*(1-prog(t,tout,0.4) if tout else 1)
            if a<=0.01: return
            mk=masks[key]; pr=best_anchor(mk,(max(xr[0],x0+sp_.width/CS/2+12),min(xr[1],x1-sp_.width/CS/2-12)),yr,anc.get(name))
            if pr is None: return
            anc[name]=pr; p=apply(A,[pr])[0]; paste(fr,sp_,p[0]+dx,p[1]+dy,scale=0.7+0.3*e_back(x),alpha=a); box_of(name,p[0]+dx,p[1]+dy,sp_,a)
        lab_on(cLW,'W',1.0,'cLW',(0,1920),(120,640),tout=4.0)
        lab_on(cLN,'N',7.0,'cLN',(0,1920),(60,230))
        lab_on(lK,'canal',2.4,'lK',(0,1920),(850,1075),tout=5.6)
        # c150 near middle of dashed line
        x=prog(t,2.3,0.4); a=cl(x*3)*(1-prog(t,4.2,0.4))
        if a>0.01 and shore is not None:
            a_=tr([C_ground])[0]; b_=apply(A,[shore])[0]; m=(a_+b_)/2
            paste(fr,c150,m[0]+110,m[1],scale=0.7+0.3*e_back(x),alpha=a); box_of('c150',m[0]+110,m[1],c150,a)
        x=prog(t,7.9,0.4)
        if x>0:
            p=tr([(1560,560)])[0]; paste(fr,cVDn,p[0],p[1],scale=0.7+0.3*e_back(x),alpha=cl(x*3)); box_of('cVDn',p[0],p[1],cVDn,cl(x*3))
        x=prog(t,5.6,0.4)
        if x>0:
            Pv=tr(VD3c); jx=np.argmin(np.abs(Pv[:,0]-(W/2+60))) ; px_=float(np.clip(Pv[jx,0],lVD.width/2+14,W-lVD.width/2-14)); py_=float(np.interp(px_,Pv[:,0],Pv[:,1]))
            lvx=px_ if lv_prev is None else lv_prev[0]*0.85+px_*0.15; lvy=py_ if lv_prev is None else lv_prev[1]*0.85+py_*0.15; lv_prev=(lvx,lvy)
            paste(fr,lVD,lvx,lvy-22,scale=0.7+0.3*e_back(x),alpha=cl(x*3)); box_of('lVD',lvx,lvy-22,lVD,cl(x*3))
        n_w=np.array([0.375,0.927]); b=wpos['B']
        def wp2img(w_): q=H0@np.array([w_[0],w_[1],1.0]); return q[:2]/q[2]
        a0=wp2img(b); a1=wp2img(b+n_w*120); dv=apply(A,cv2.perspectiveTransform(np.float32([a0,a1]).reshape(-1,1,2),Hi).reshape(-1,2)); compass_draw(fr,(120,150),dv[1]-dv[0],0.3,t)
        if i in (100,230): print('overlaps',i,overlaps())
        out.write(fr)
    out.close()
def fcc3(): v2.fcc('H3_380.npy','v3_fcc')
if __name__=='__main__':
    for n in sys.argv[1:]: globals()[n]()
