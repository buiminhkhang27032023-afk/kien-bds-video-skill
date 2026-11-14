
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys,os; from gl import *
import v2; from v2 import *
import seg1,seg2
import v3; from v3 import LOT372,VD3c,POND,PondTracker,draw_runs,LK,OSM_PT_C2POND
from water import *
from wm import water_cand
from scipy.signal import savgol_filter
from scipy.ndimage import median_filter
SC=float(os.environ.get('SC','1'))
def sgf(a,win=31,order=3):
    a=np.asarray(a,float); w=min(win|1,(len(a)//2)*2-1); return savgol_filter(a,w,order,axis=0,mode='interp')
def medsg(a,m=9,win=31):
    a=np.asarray(a,float); return sgf(median_filter(a,size=(m,1),mode='nearest'),win)
def fill_nan(a):
    a=np.array(a,float)
    for k in range(a.shape[1]):
        ok=~np.isnan(a[:,k])
        if ok.sum()==0: return None
        a[~ok,k]=np.interp(np.where(~ok)[0],np.where(ok)[0],a[ok,k])
    return a
def half(Hm): S=np.diag([.5,.5,1.]); return S@Hm@np.linalg.inv(S)
def tfilter_iter(M,Hs,R=8,sig=3.5):
    """yield temporally filtered (ground-aligned, zero-phase) float masks in half-res coords"""
    n=len(M); h,w=M.shape[1:]; Hh=[half(x) for x in Hs]; inv=[np.linalg.inv(x) for x in Hh]; ones=np.full((h,w),255,np.uint8)
    for i in range(n):
        num=np.zeros((h,w),np.float32); den=np.zeros((h,w),np.float32)
        for j in range(max(0,i-R),min(n,i+R+1)):
            wt=np.exp(-0.5*((j-i)/sig)**2)
            if j==i: wm=M[j].astype(np.float32)/255; val=1.0
            else:
                rel=Hh[i]@inv[j]; wm=cv2.warpPerspective(M[j],rel,(w,h)).astype(np.float32)/255; val=(cv2.warpPerspective(ones,rel,(w,h),flags=cv2.INTER_NEAREST)>0).astype(np.float32)
            num+=wt*wm*val; den+=wt*val
        yield i,np.where(den>0,num/np.maximum(den,1e-6),M[i].astype(np.float32)/255)
def contour_half(mb_half,sig=2.5):
    cs,_=cv2.findContours(mb_half,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    if not cs: return None,[]
    c=max(cs,key=cv2.contourArea); S=smooth_closed(c[:,0,:].astype(float),3.0,sig)*2.0
    return S,runs_without_border(S,1920,1080)
def collect(frames_iter,fns):
    """fns: key-> f(frame,i)->full-res uint8 mask; returns key->[n,540,960] uint8"""
    out={k:[] for k in fns}
    for i,fr in enumerate(frames_iter):
        for k,f in fns.items(): out[k].append(cv2.resize(f(fr,i),(960,540),interpolation=cv2.INTER_AREA))
    return {k:np.array(v) for k,v in out.items()}
CX=lambda t,D: lerp(600,1480,e_io5(t/D))
# ======================== FC-B4 : 0372
def fcb4(D=9.0,out_name='v4_fcb'):
    Hn=np.load(WK+'H6_372n.npy'); Hf=np.load(WK+'H6_372f.npy'); n=min(len(Hn),len(Hf),int(D*30))
    Hn,Hf=Hn[:n],Hf[:n]
    wtn=WaterTracker({'W':(375,470),'canal':(900,980)},(1920,1080),ema=1.0); wtf=WaterTracker({'N':(1200,150)},(1920,1080),ema=1.0); pt=PondTracker(POND,(1920,1080),ema=1.0)
    M={k:[] for k in ('W','canal','N','pond')}
    for i,fr in enumerate(src_frames('0372',11.5,D)):
        if i>=n: break
        a=wtn.step(fr,Hn[i]); b=wtf.step(fr,Hf[i]); p=pt.step(fr,Hn[i])
        for k,mm in (('W',a['W']),('canal',a['canal']),('N',b['N']),('pond',p)): M[k].append(cv2.resize(mm,(960,540),interpolation=cv2.INTER_AREA))
    M={k:np.array(v) for k,v in M.items()}; print('masks collected',{k:v.shape for k,v in M.items()},flush=True)
    sp={k:pin_sprite(k,int(round(22*SC))) for k in 'ABC'}
    cLW=card_sprite('HỒ CÔNG VIÊN YÊN SỞ',None,accent=LAKE,tsize=24); cLN=card_sprite('HỒ YÊN SỞ',None,accent=LAKE,tsize=26)
    _t2,_s2=int(round(26*SC)),int(round(20*SC)); c150=card_sprite('TOÀ C ĐẾN HỒ','khoảng 150 m',accent=LAKE,tsize=_t2,ssize=_s2); cVDn=card_sprite('TOÀ A ĐẾN VÀNH ĐAI 3','khoảng 514 m',accent=GOLD,tsize=_t2,ssize=_s2)
    lVD=road_label('VÀNH ĐAI 3 · ĐƯỜNG ĐỖ MƯỜI',None,26,GOLD); lK=road_label('KÊNH KIM NGƯU',None,26,LAKE)
    H0,Hc,wpos,u,v=setup372()
    Hs_of={'W':Hn,'canal':Hn,'pond':Hn,'N':Hf}
    labspec={'W':(cLW,(0,1920),(120,640)),'N':(cLN,(0,1920),(40,520)),'canal':(lK,(0,1920),(850,1075))}
    R={k:[None]*n for k in M}; ANC={k:[None]*n for k in labspec}; SHORE=[None]*n
    for k in M:
        for i,mf in tfilter_iter(M[k],Hs_of[k]):
            mb=(mf>0.5).astype(np.uint8)*255
            S,runs=contour_half(mb); R[k][i]=(S,runs)
            if k in labspec and not (k=='N' and i<140):
                sp_,xr,yr=labspec[k]; t=i/FPS; cx=CX(t,D); x0=cx-CWID/2; x1=cx+CWID/2; m=sp_.width/CS/2+12
                lo,hi=max(xr[0],x0+m),min(xr[1],x1-m)
                sub=np.zeros_like(mb); sub[int(yr[0]/2):int(yr[1]/2),int(lo/2):int(hi/2)]=mb[int(yr[0]/2):int(yr[1]/2),int(lo/2):int(hi/2)]
                dt=cv2.distanceTransform((sub>127).astype(np.uint8),cv2.DIST_L2,3)
                if dt.max()>=3: yy,xx=np.unravel_index(dt.argmax(),dt.shape); ANC[k][i]=np.array([xx*2+1,yy*2+1],float)
            if k=='pond' and S is not None:
                tgt=cv2.perspectiveTransform(OSM_PT_C2POND.reshape(1,1,2),Hn[i])[0,0]; j=np.argmin(np.linalg.norm(S-tgt,axis=1))
                SHORE[i]=cv2.perspectiveTransform(S[j].reshape(1,1,2).astype(np.float32),np.linalg.inv(Hn[i]))[0,0]
    # smooth label anchors / shore point in ground (frame0) coords
    for k in labspec:
        pts0=[None if a is None else cv2.perspectiveTransform(a.reshape(1,1,2).astype(np.float32),np.linalg.inv(Hs_of[k][i]))[0,0] for i,a in enumerate(ANC[k])]
        arr=fill_nan([[np.nan,np.nan] if p is None else p for p in pts0])
        if arr is None: continue
        arr=medsg(arr,9,31)
        ANC[k]=[cv2.perspectiveTransform(arr[i].reshape(1,1,2).astype(np.float32),Hs_of[k][i])[0,0] for i in range(n)]
    arr=fill_nan([[np.nan,np.nan] if p is None else p for p in SHORE]); arr=medsg(arr,9,25)
    SHORE=[cv2.perspectiveTransform(arr[i].reshape(1,1,2).astype(np.float32),Hn[i])[0,0] for i in range(n)]
    # VD3 label series (screen coords), smoothed
    LV=[]
    for i in range(n):
        A=crop_A(CX(i/FPS,D)); Pv=apply(A,cv2.perspectiveTransform(VD3c.reshape(-1,1,2),Hf[i]).reshape(-1,2))
        jx=np.argmin(np.abs(Pv[:,0]-(W/2+60))); px_=float(np.clip(Pv[jx,0],lVD.width/2+14,W-lVD.width/2-14)); LV.append([px_,float(np.interp(px_,Pv[:,0],Pv[:,1]))])
    LV=sgf(np.array(LV),41); print('pass2 done',flush=True)
    out=Out(out_name); C_ground=np.float32([770,664]); VDend=np.float32([1650,296])
    for i,src in enumerate(src_frames('0372',11.5,D)):
        if i>=n: break
        BOXES.clear(); t=i/FPS; Hi=Hn[i]; Hfi=Hf[i]; cx=CX(t,D); A=crop_A(cx)
        fr=cv2.warpAffine(src,A,(W,H),flags=cv2.INTER_CUBIC); tint(fr,0.92,1.0)
        def tr(p): q=cv2.perspectiveTransform(np.float32(p).reshape(-1,1,2),Hi).reshape(-1,2); return apply(A,q)
        def trf(p): q=cv2.perspectiveTransform(np.float32(p).reshape(-1,1,2),Hfi).reshape(-1,2); return apply(A,q)
        lay=Lay()
        def lake(k,t0,dur,th=6):
            f=e_io(prog(t,t0,dur)); S,runs=R[k][i]
            if f<=0 or S is None: return
            lay.poly(apply(A,S),LK,alpha=int(36*f)); draw_runs(lay,[apply(A,r) for r in runs],LK,th,f)
        lake('W',0.2,1.4); lake('pond',1.1,1.0); lake('N',6.3,1.3)
        f=e_io(prog(t,2.2,3.2)); fo=1-e_io(prog(t,6.2,0.9))
        if f>0 and fo>0.01:
            P=tr(LOT372); lay.poly(P,(255,214,64),alpha=int(22*e_out3(prog(t,2.2,1.2))*fo)); lay.line(poly_perim_partial(P,f),(255,214,64),7,alpha=int(255*fo))
        f=e_io(prog(t,3.9,3.4))
        if f>0: lay.line(partial(trf(VD3c),f),(232,196,120),11)
        f=e_io(prog(t,1.5,0.9))
        if f>0 and SHORE[i] is not None:
            a=tr([C_ground])[0]; b=apply(A,[SHORE[i]])[0]
            ds=dashed([a,b],20,13,upto=f)
            for s_,e_ in ds: lay.line([s_,e_],(10,14,20),10)
            for s_,e_ in ds: lay.line([s_,e_],(160,240,240),6)
            if f>=1: lay.circle(b,9,(160,240,240)); lay.circle(b,9,(10,14,20),th=3)
        f=e_io(prog(t,7.0,0.9))
        if f>0:
            a,b=tr([PINS_B['A']])[0],trf([VDend])[0]; ds=dashed([a,b],18,11,upto=f)
            for s_,e_ in ds: lay.line([s_,e_],(10,14,20),10)
            for s_,e_ in ds: lay.line([s_,e_],(255,236,170),6)
        lay.glow_comp(fr,blur=12,gain=0.9,shadow=5)
        for k,t0 in [('C',1.0),('B',3.2),('A',5.0)]:
            p=tr([PINS_B[k]])[0]; pin_draw(fr,sp[k],p,t0,t)
        def lab_on(sp_,key,t0,name,tout=None):
            x=prog(t,t0,0.4); a=cl(x*3)*(1-prog(t,tout,0.4) if tout else 1)
            if a<=0.01: return
            pr=ANC[key][i]; 
            if pr is None: return
            p=apply(A,[pr])[0]; paste(fr,sp_,p[0],p[1],scale=0.7+0.3*e_back(x),alpha=a); box_of(name,p[0],p[1],sp_,a)
        lab_on(cLW,'W',1.0,'cLW',tout=4.0); lab_on(cLN,'N',7.0,'cLN'); lab_on(lK,'canal',2.4,'lK',tout=5.6)
        x=prog(t,2.3,0.4); a=cl(x*3)*(1-prog(t,4.2,0.4))
        if a>0.01 and SHORE[i] is not None:
            a_=tr([C_ground])[0]; b_=apply(A,[SHORE[i]])[0]; m=(a_+b_)/2
            cx150=float(np.clip(m[0]+110*SC,c150.width/2+16,W-c150.width/2-16)); paste(fr,c150,cx150,m[1],scale=0.7+0.3*e_back(x),alpha=a); box_of('c150',cx150,m[1],c150,a)
        x=prog(t,7.9,0.4)
        if x>0:
            p=tr([(1560,560)])[0]; px_=float(np.clip(p[0],cVDn.width/2+16,W-cVDn.width/2-90)); paste(fr,cVDn,px_,p[1],scale=0.7+0.3*e_back(x),alpha=cl(x*3)); box_of('cVDn',px_,p[1],cVDn,cl(x*3))
        x=prog(t,5.6,0.4)
        if x>0: paste(fr,lVD,LV[i][0],LV[i][1]-22,scale=0.7+0.3*e_back(x),alpha=cl(x*3)); box_of('lVD',LV[i][0],LV[i][1]-22,lVD,cl(x*3))
        n_w=np.array([0.375,0.927]); b=wpos['B']
        def wp2img(w_): q=H0@np.array([w_[0],w_[1],1.0]); return q[:2]/q[2]
        a0=wp2img(b); a1=wp2img(b+n_w*120); dv=apply(A,cv2.perspectiveTransform(np.float32([a0,a1]).reshape(-1,1,2),Hi).reshape(-1,2)); compass_draw(fr,(120,150),dv[1]-dv[0],0.3,t)
        if i in (100,230): print('overlaps',i,overlaps(),flush=True)
        out.write(fr)
    out.close()
# ======================== FC-A4 : 0369
def fca4(D=5.5,I0=129,out_name='v4_fca'):
    HS=np.load(WK+'H6_369.npy'); n=len(HS)
    # pass 1: water union masks for whole range I0..end
    def wf(fr,i):
        cand=water_cand(fr); nn,lab,st,_=cv2.connectedComponentsWithStats(cand); m=np.zeros_like(cand)
        for l in range(1,nn):
            if st[l,4]>15000: m[lab==l]=255
        return cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    cnt=min(int(D*30),n-I0)
    M=[]
    for i,fr in enumerate(src_frames('0369',0.3+I0/30.0,D)):
        if i>=cnt: break
        M.append(cv2.resize(wf(fr,i),(540,960),interpolation=cv2.INTER_AREA))
    M=np.array(M); Hh=HS[I0:I0+cnt]
    # half-res geometry for 1080x1920 source: size 540x960
    n2=len(M); WCONT=[None]*n2; KX=[None]*n2; ky_anchor=(30,560)
    Hhalf=[half(x) for x in Hh]; inv=[np.linalg.inv(x) for x in Hhalf]; ones=np.full(M.shape[1:],255,np.uint8)
    for i in range(n2):
        num=np.zeros(M.shape[1:],np.float32); den=np.zeros_like(num)
        for j in range(max(0,i-8),min(n2,i+9)):
            wt=np.exp(-0.5*((j-i)/3.5)**2)
            if j==i: wm=M[j].astype(np.float32)/255; val=1.0
            else:
                rel=Hhalf[i]@inv[j]; wm=cv2.warpPerspective(M[j],rel,(540,960)).astype(np.float32)/255; val=(cv2.warpPerspective(ones,rel,(540,960),flags=cv2.INTER_NEAREST)>0).astype(np.float32)
            num+=wt*wm*val; den+=wt*val
        mf=np.where(den>0,num/np.maximum(den,1e-6),M[i].astype(np.float32)/255); mb=(mf>0.5).astype(np.uint8)*255
        nn,lab,st,_=cv2.connectedComponentsWithStats(mb); items=[]
        for l in range(1,nn):
            if st[l,4]>3500:
                cs,_=cv2.findContours((lab==l).astype(np.uint8)*255,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
                c=max(cs,key=cv2.contourArea); S=smooth_closed(c[:,0,:].astype(float),3.0,2.5)*2.0; items.append((S,runs_without_border(S,1080,1920)))
        WCONT[i]=items
        ap=cv2.perspectiveTransform(np.float32([[ky_anchor]]),Hh[i])[0,0]; yy=int(np.clip(ap[1],60,H-60))
        row=mb[yy//2,:]; 
        if row[0]>0:
            wr=np.argmax(row==0) if (row==0).any() else 540; KX[i]=wr*2/2.0
    kenh=road_label('KÊNH KIM NGƯU',None,24,LAKE).rotate(90,expand=True)
    kx_arr=fill_nan([[np.nan if v is None else v,0] for v in KX]); kx_arr=sgf(kx_arr[:,:1],41)[:,0] if kx_arr is not None else None
    print('fca pass1/2 done',flush=True)
    out=Out(out_name)
    sp={k:pin_sprite(k,int(round(22*SC))) for k in 'ABC'}
    _ts,_ss=int(round(28*SC)),int(round(20*SC))
    tags={'C':card_sprite('TOÀ C','gần hồ nhất · phía Tây',accent=(120,220,220),tsize=_ts,ssize=_ss),'B':card_sprite('TOÀ B','ở giữa',accent=(120,220,220),tsize=_ts,ssize=_ss),'A':card_sprite('TOÀ A','gần đường · phía Đông',accent=(120,220,220),tsize=_ts,ssize=_ss)}
    cVD=card_sprite('VÀNH ĐAI 3','khoảng 514 m từ toà A',accent=GOLD,tsize=26,ssize=20); cTam=card_sprite('ĐƯỜNG TAM TRINH','khoảng 1,4 km · 3 phút',accent=IVORY,tsize=25,ssize=20)
    hdr=card_sprite('HƯỚNG TÂY – TÂY BẮC',None,accent=CYAN,tsize=22)
    cw=[card_sprite('BẾN XE NƯỚC NGẦM','khoảng 4,5 km · 6 phút',accent=CYAN,tsize=22,ssize=18),card_sprite('NÚT PHÁP VÂN · CAO TỐC PV–CG','khoảng 3,9 km · 6 phút',accent=GOLD,tsize=20,ssize=18),card_sprite('QUỐC LỘ 1A','khoảng 4,4 km · 6 phút',accent=COPPER,tsize=22,ssize=18)]
    allw=[hdr]+cw; pos=[]; y=70
    for c in allw: pos.append((790-c.width/2,y+c.height/2)); y+=c.height+12
    ARR=[('VD',PINS_A['A'],(1,0.08),GOLD,1.4),('TAM',PINS_A['A'],(0.53,0.85),IVORY,2.4),('W',PINS_A['B'],(0.33,-0.94),CYAN,3.4)]
    for i,src in enumerate(src_frames('0369',0.3+I0/30.0,D)):
        if i>=n2: break
        BOXES.clear(); t=i/FPS; Hi=Hh[i]; fr=src
        tr=lambda p:cv2.perspectiveTransform(np.float32(p).reshape(-1,1,2),Hi).reshape(-1,2)
        tint(fr,0.92,1.02); lay=Lay(); wl=Lay(); fw=e_io(prog(t,0.15,1.2))
        if fw>0:
            for S,runs in WCONT[i]: wl.poly(S,LK,alpha=int(34*fw)); draw_runs(wl,runs,LK,6,fw)
        wl.glow_comp(fr,blur=8,gain=0.8,shadow=3)
        P=tr(seg1.POLY); lay.poly(P,(255,214,64),alpha=14); lay.line(np.vstack([P,P[:1]]),(255,214,64),6)
        tips={}
        for nm,org,d,col,t0 in ARR:
            f=e_io(prog(t,t0,1.0)); d=np.array(d); p0=tr([org])[0]; far=tr([np.array(org)+d*4000])[0]
            p1=clip_ray(p0,far-p0,m=30); tips[nm]=p1; arrow(lay,p0,p1,col,f)
        lay.glow_comp(fr,blur=12,gain=0.9,shadow=5)
        x=prog(t,0.3,0.4)
        if x>0:
            ap=tr([ky_anchor])[0]; yy=int(np.clip(ap[1],60,H-60)); cxk=max(kx_arr[i]/2 if kx_arr is not None else ap[0],kenh.width/2+2)
            paste(fr,kenh,cxk,yy,alpha=cl(x*3)); BOXES.append(('kenh',(cxk-kenh.width/2,yy-kenh.height/2,cxk+kenh.width/2,yy+kenh.height/2),1))
        for k,t0 in [('C',0.2),('B',0.5),('A',0.8)]:
            p=tr([PINS_A[k]])[0]; pin_draw(fr,sp[k],p,t0,t); tag(fr,tags[k],p,-int(30*SC),-int(40*SC),t0+0.45,t,'tag'+k)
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
        if i in (60,150): print('overlaps',i,overlaps(),flush=True)
        out.write(fr)
    out.close()
def fca5(): fca4(out_name='v5_fca')
def fcb5(): fcb4(out_name='v5_fcb')
def fcc4(): v2.fcc('H6_380.npy','v4_fcc')
if __name__=='__main__':
    for nme in sys.argv[1:]: globals()[nme]()
