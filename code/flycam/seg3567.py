
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import sys; from gl import *
import seg2
from seg2 import bg_fill,WM,WY0,WH,label_pill
def glass(w,h,accent=GOLD,r=26,alpha=220):
    SS=2; im=Image.new('RGBA',(w*SS,h*SS),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w*SS-1,h*SS-1],radius=r*SS,fill=(14,20,30,alpha),outline=(240,236,226,70),width=2*SS); d.rounded_rectangle([0,0,10*SS,h*SS-1],radius=5*SS,fill=accent+(255,))
    return im.resize((w,h),Image.LANCZOS)
def cover(src,cx,dark=0.5,scale_w=608):
    x0=int(cl(cx-scale_w/2,0,1920-scale_w)); c=src[:,x0:x0+scale_w]; return cv2.resize(c,(W,H),interpolation=cv2.INTER_CUBIC)
def grade_dark(fr,a=0.5,sat=0.8):
    tint(fr,sat,1.0); fr[:]=(fr*(1-a)+np.array([20,14,10],np.float32)*a).astype(np.uint8)
# ---------------- S3
def s3():
    out=Out('s3_vd3'); T0,D=1.0,3.5
    L1=title_line([('VÀNH ĐAI 3',YEL)],100,ext=11,outer=6); L2=title_line([('ĐƯỜNG ĐỖ MƯỜI',WHITE)],70,ext=9,outer=5)
    chip=glass(820,120,GOLD); d=ImageDraw.Draw(chip); 
    t1=rich_text([('Toà A cách Vành đai 3 ',WHITE),('khoảng 514 m',YEL)],BV('ExtraBold',38),stroke=0,shadow=0); chip.alpha_composite(t1,((820-t1.width)//2,(120-t1.height)//2))
    NOTE=text_rgba('Khoảng cách đo theo bản đồ OpenStreetMap, ±30 m',BV('Medium',26),(235,230,220),stroke=2,stroke_fill=(10,12,16))
    X0=300; SC=1080/1565.0
    for i,src in enumerate(src_frames('0380',T0,D)):
        t=i/FPS; fr=bg_fill(src); win=cv2.resize(src[:,X0:X0+1565],(W,WH),interpolation=cv2.INTER_AREA); tint(win,0.92,1.0)
        al=(WM[WY0:WY0+WH,:1]*e_out3(prog(t,0,0.2)))[...,None]; fr[WY0:WY0+WH]=(fr[WY0:WY0+WH]*(1-al)+win*al).astype(np.uint8)
        for im,y,t0 in [(L1,300,0.1),(L2,430,0.3)]:
            x=prog(t,t0,0.45)
            if x>0: paste(fr,im,W/2,y,scale=0.4+0.6*e_back(x,2.0),alpha=cl(x*4))
        x=prog(t,1.0,0.45)
        if x>0: paste(fr,chip,W/2,WY0+WH+110,scale=0.7+0.3*e_back(x),alpha=cl(x*3))
        x=prog(t,1.5,0.4)
        if x>0: paste(fr,NOTE,W/2,WY0+WH+210,alpha=cl(x))
        out.write(fr)
    out.close(); json.dump(dict(frames=out.n,sfx=[(0.0,'whoosh'),(0.1,'pop'),(1.0,'ting')]),open(WK+'ev_s3.json','w'))
# ---------------- S5
def s5():
    out=Out('s5_stats'); T0,D=13.0,6.0
    TT=title_line([('THÔNG SỐ ',WHITE),('DỰ ÁN',YEL)],86,ext=10,outer=5)
    rows=[('36.488',' m²','Diện tích khu đất',36488),('3 TOÀ',' × 40 TẦNG','Quy mô dự án',None),('2.605',' CĂN','Tổng số căn hộ',2605),('SỔ ĐỎ',' LÂU DÀI','Pháp lý',None),('QUÝ 3/2029','','Nhận nhà',None)]
    CW,CH=960,176
    cards=[glass(CW,CH,GOLD if k%2==0 else IVORY) for k in range(5)]
    NOTE=text_rgba('Theo thông tin chủ đầu tư cung cấp',BV('Medium',27),(235,230,220),stroke=2,stroke_fill=(10,12,16))
    for i,src in enumerate(src_frames('0373',T0,D)):
        t=i/FPS; fr=cover(src,900); grade_dark(fr,0.62,0.7); vignette(fr,0.4)
        x=prog(t,0.0,0.45); paste(fr,TT,W/2,215,scale=0.4+0.6*e_back(x,2.0),alpha=cl(x*4))
        for k,(big,small,lab,cnt) in enumerate(rows):
            t0=0.45+0.62*k; x=prog(t,t0,0.5)
            if x<=0: continue
            cy=480+k*215; off=(1-e_out3(x))*260
            card=cards[k].copy()
            if cnt:
                v=int(cnt*e_out3(prog(t,t0+0.1,0.9))); s=f'{v:,}'.replace(',','.'); big=s
            tl=rich_text([(big,YEL),(small,WHITE)],PH(70),stroke=3,stroke_fill=(10,12,18),shadow=0)
            card.alpha_composite(tl,(46,16)); lb=text_rgba(lab,BV('SemiBold',29),(226,214,186),stroke=0,pad=2); card.alpha_composite(lb,(52,CH-lb.height-14))
            paste(fr,card,W/2+off,cy,alpha=cl(x*3))
        paste(fr,NOTE,W/2,1640,alpha=cl(prog(t,3.4,0.5)))
        out.write(fr)
    out.close(); json.dump(dict(frames=out.n,sfx=[(0.0,'whoosh')]+[(0.45+0.62*k+0.1,'pop' if k%2==0 else 'ting') for k in range(5)]),open(WK+'ev_s5.json','w'))
# ---------------- S6
def s6():
    out=Out('s6_timeline'); T0,D=7.0,8.0
    TT=title_line([('LỘ TRÌNH ',WHITE),('RA MẮT',YEL)],86,ext=10,outer=5)
    items=[('16/11','Đào tạo từ chủ đầu tư'),('23/11','Kick-off dự án'),('26/11','Khai trương nhà mẫu & sa bàn'),('06/12','Giải chạy “Chạy vì trái tim”'),('11–12/12','City Tour'),('Giữa 12/2026','Dự kiến ra hàng'),('Tuần 1/2027','Giấy phép mở bán & ký HĐMB')]
    SP=185; Y0=400; LX=140
    sprs=[]
    for dtxt,desc in items:
        a=text_rgba(dtxt,PH(58),YEL,stroke=3,stroke_fill=(10,12,18),pad=6); b=text_rgba(desc,BV('SemiBold',34),(246,242,232),stroke=2,stroke_fill=(10,12,16),pad=4)
        sprs.append((a,b))
    NOTE=text_rgba('Lịch theo thông tin chủ đầu tư cung cấp, có thể thay đổi',BV('Medium',27),(235,230,220),stroke=2,stroke_fill=(10,12,16))
    for i,src in enumerate(src_frames('0379',T0,D)):
        t=i/FPS; fr=cover(src,960); grade_dark(fr,0.68,0.65); vignette(fr,0.4)
        x=prog(t,0.0,0.45); paste(fr,TT,W/2,215,scale=0.4+0.6*e_back(x,2.0),alpha=cl(x*4))
        n=len(items); tend=0.5+0.9*(n-1)
        lf=cl((t-0.4)/(tend-0.4+0.2)); ly=lerp(Y0,Y0+SP*(n-1),lf)
        l=Lay(); l.line([(LX,Y0),(LX,ly)],GOLD,6); l.glow_comp(fr,blur=8,gain=0.7,shadow=3)
        for k,(a,b) in enumerate(sprs):
            t0=0.5+0.9*k; x=prog(t,t0,0.45)
            if x<=0: continue
            y=Y0+k*SP; sl=(1-e_out3(x))*80
            dt=dot_x=None
            l=Lay(); l.circle((LX,y),15,(14,20,30)); l.circle((LX,y),15,GOLD,th=5); 
            if k>=5: l.circle((LX,y),26,GOLD,th=2,alpha=140)
            l.comp(fr,cl(x*3))
            paste(fr,a,LX+50+sl,y-26,alpha=cl(x*3),anchor='lc'); paste(fr,b,LX+50+sl,y+34,alpha=cl(x*3),anchor='lc')
        paste(fr,NOTE,W/2,1760,alpha=cl(prog(t,6.4,0.5)))
        out.write(fr)
    out.close(); json.dump(dict(frames=out.n,sfx=[(0.0,'whoosh')]+[(0.5+0.9*k,'pop') for k in range(7)]),open(WK+'ev_s6.json','w'))
# ---------------- S7 outro
def s7():
    out=Out('s7_outro'); T0,D=9.5,4.5
    L1=title_line([('GAMUDA',WHITE)],150,ext=14,outer=7,track=6); L2=title_line([('CENTRAL ',YEL),('PARK',WHITE)],122,ext=12,outer=6)
    SUM=rich_text([('3 TOÀ × 40 TẦNG',WHITE),('  ·  ',YEL),('2.605 CĂN',WHITE),('  ·  ',YEL),('NHẬN NHÀ Q3/2029',YEL)],BV('ExtraBold',37),stroke=3,stroke_fill=(10,12,18),shadow=5)
    if SUM.width>1030: SUM=SUM.resize((1030,int(SUM.height*1030/SUM.width)),Image.LANCZOS)
    SS=2; f=PH(46*SS); tmp=ImageDraw.Draw(Image.new('L',(1,1))); txt='LIÊN HỆ ĐỂ NHẬN THÔNG TIN SỚM'; bb=tmp.textbbox((0,0),txt,font=f)
    w,h=bb[2]-bb[0]+80*SS,bb[3]-bb[1]+50*SS; cta=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(cta); d.rounded_rectangle([0,0,w-1,h-1],radius=h//2,fill=(255,214,64,255),outline=(255,244,200,255),width=4*SS)
    d.text((40*SS-bb[0],25*SS-bb[1]),txt,font=f,fill=(24,22,26,255)); cta=cta.resize((w//SS,h//SS),Image.LANCZOS)
    for i,src in enumerate(src_frames('0381',T0,D)):
        t=i/FPS; fr=cover(src,960); tint(fr,0.9,1.0); shade_grad(fr,0,1100,0.62,0.30); shade_grad(fr,1100,1920,0.30,0.62); vignette(fr,0.35)
        for im,y,t0,sc0 in [(L1,360,0.0,1),(L2,505,0.2,1),(SUM,650,0.75,1)]:
            x=prog(t,t0,0.5)
            if x>0: paste(fr,im,W/2,y,scale=(0.4+0.6*e_back(x,2.0))*sc0,alpha=cl(x*4))
        x=prog(t,1.4,0.5)
        if x>0: pulse=1+0.025*math.sin((t-1.4)*7) if x>=1 else 1; paste(fr,cta,W/2,1480,scale=(0.5+0.5*e_back(x,2.0))*pulse,alpha=cl(x*4))
        fo=prog(t,D-0.9,0.9)
        if fo>0: fr=(fr*(1-fo)).astype(np.uint8)
        out.write(fr)
    out.close(); json.dump(dict(frames=out.n,sfx=[(0.0,'whoosh'),(0.2,'pop'),(0.75,'pop'),(1.4,'ding')]),open(WK+'ev_s7.json','w'))
if __name__=='__main__':
    for n in sys.argv[1:]: globals()[n]()
