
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
def s5v2():
    out=Out('s5v2_stats'); T0,D=13.0,4.0
    TT=title_line([('THÔNG SỐ ',WHITE),('DỰ ÁN',YEL)],86,ext=10,outer=5)
    rows=[('36.488',' m²','Diện tích khu đất',36488),('3 TOÀ',' × 40 TẦNG','Quy mô dự án',None),('2.605',' CĂN','Tổng số căn hộ',2605),('SỔ ĐỎ',' LÂU DÀI','Pháp lý',None),('QUÝ 3/2029','','Nhận nhà',None)]
    CW,CH=960,176
    cards=[glass(CW,CH,GOLD if k%2==0 else IVORY) for k in range(5)]
    NOTE=text_rgba('Theo thông tin chủ đầu tư cung cấp',BV('Medium',27),(235,230,220),stroke=2,stroke_fill=(10,12,16))
    for i,src in enumerate(src_frames('0373',T0,D)):
        t=i/FPS; fr=cover(src,900); grade_dark(fr,0.62,0.7); vignette(fr,0.4)
        x=prog(t,0.0,0.45); paste(fr,TT,W/2,215,scale=0.4+0.6*e_back(x,2.0),alpha=cl(x*4))
        for k,(big,small,lab,cnt) in enumerate(rows):
            t0=0.4+0.34*k; x=prog(t,t0,0.5)
            if x<=0: continue
            cy=480+k*215; off=(1-e_out3(x))*260
            card=cards[k].copy()
            if cnt:
                v=int(cnt*e_out3(prog(t,t0+0.1,0.9))); s=f'{v:,}'.replace(',','.'); big=s
            tl=rich_text([(big,YEL),(small,WHITE)],PH(70),stroke=3,stroke_fill=(10,12,18),shadow=0)
            card.alpha_composite(tl,(46,16)); lb=text_rgba(lab,BV('SemiBold',29),(226,214,186),stroke=0,pad=2); card.alpha_composite(lb,(52,CH-lb.height-14))
            paste(fr,card,W/2+off,cy,alpha=cl(x*3))
        paste(fr,NOTE,W/2,1640,alpha=cl(prog(t,2.6,0.5)))
        out.write(fr)
    out.close(); json.dump(dict(frames=out.n,sfx=[(0.0,'whoosh')]+[(0.4+0.34*k+0.1,'pop' if k%2==0 else 'ting') for k in range(5)]),open(WK+'ev_s5v2.json','w'))
# ---------------- S6
def s6v2():
    out=Out('s6v2_timeline'); T0,D=7.0,5.6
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
        n=len(items); tend=0.45+0.58*(n-1)
        lf=cl((t-0.4)/(tend-0.4+0.2)); ly=lerp(Y0,Y0+SP*(n-1),lf)
        l=Lay(); l.line([(LX,Y0),(LX,ly)],GOLD,6); l.glow_comp(fr,blur=8,gain=0.7,shadow=3)
        for k,(a,b) in enumerate(sprs):
            t0=0.45+0.58*k; x=prog(t,t0,0.45)
            if x<=0: continue
            y=Y0+k*SP; sl=(1-e_out3(x))*80
            dt=dot_x=None
            l=Lay(); l.circle((LX,y),15,(14,20,30)); l.circle((LX,y),15,GOLD,th=5); 
            if k>=5: l.circle((LX,y),26,GOLD,th=2,alpha=140)
            l.comp(fr,cl(x*3))
            paste(fr,a,LX+50+sl,y-26,alpha=cl(x*3),anchor='lc'); paste(fr,b,LX+50+sl,y+34,alpha=cl(x*3),anchor='lc')
        paste(fr,NOTE,W/2,1760,alpha=cl(prog(t,4.5,0.5)))
        out.write(fr)
    out.close(); json.dump(dict(frames=out.n,sfx=[(0.0,'whoosh')]+[(0.45+0.58*k,'pop') for k in range(7)]),open(WK+'ev_s6v2.json','w'))

if __name__=='__main__':
    import sys
    for n in sys.argv[1:]: globals()[n]()
