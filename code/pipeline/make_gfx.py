#!/usr/bin/env python3
"""v2 graphic cards: top-panel overlays, footage stays visible below."""

import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from pathlib import Path

OUT = Path(str(WORK_DIR / 'gfx'))
OUT.mkdir(parents=True, exist_ok=True)

PH = (str(FONT_DIR) + "/PhuduBK.ttf")
BVB = (str(FONT_DIR) + "/BeVietnamPro-ExtraBold.ttf")
BVS = (str(FONT_DIR) + "/BeVietnamPro-SemiBold.ttf")
BVM = (str(FONT_DIR) + "/BeVietnamPro-Medium.ttf")
BVBB = (str(FONT_DIR) + "/BeVietnamPro-Black.ttf")

GOLD = (218, 175, 58)
GOLD2 = (255, 214, 90)
WHITE = (255, 255, 255)
CREAM = (245, 236, 214)
CYAN = (80, 220, 230)
YELLOW = (255, 220, 40)
DARK = (16, 14, 12)
DARK2 = (28, 24, 18)
DARK3 = (36, 30, 20)

def font(path, size):
    return ImageFont.truetype(path, size)

def round_rect(im, box, r, fill, outline=None, width=2):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)

def shadow_layer(w, h, r=28, blur=18, alpha=160, pad=28):
    canvas = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((pad, pad + 6, pad + w, pad + h + 6), radius=r, fill=(0, 0, 0, alpha))
    return canvas.filter(ImageFilter.GaussianBlur(blur))

def text_c(draw, xy, text, fnt, fill, stroke=0, scol=(0, 0, 0)):
    x, y = xy
    bb = draw.textbbox((0, 0), text, font=fnt, stroke_width=stroke)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((x - tw / 2 - bb[0], y - th / 2 - bb[1]), text, font=fnt, fill=fill,
              stroke_width=stroke, stroke_fill=scol)
    return tw, th

def card_base(w, h, r=28, bg=DARK, border=GOLD, bw=3):
    sh = shadow_layer(w, h, r=r, blur=16, alpha=170, pad=30)
    body = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(body)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=bg + (245,), outline=border + (255,), width=bw)
    canvas = Image.new("RGBA", sh.size, (0, 0, 0, 0))
    canvas.alpha_composite(sh, (0, 0))
    canvas.alpha_composite(body, (30, 30))
    return canvas  # includes pad 30

def save(im, name):
    p = OUT / name
    im.save(p)
    print("wrote", p, im.size)
    return p

# ---------- TITLE (compact) ----------
def make_title():
    w, h = 1000, 250
    im = card_base(w, h, r=30, bg=DARK, border=GOLD, bw=3)
    d = ImageDraw.Draw(im)
    # offset for pad 30
    cx, cy = 30 + w / 2, 30 + h / 2
    text_c(d, (cx, cy - 62), "HAPPY HOME", font(PH, 52), GOLD2)
    text_c(d, (cx, cy + 8), "PHỐ HIẾN", font(PH, 86), WHITE)
    text_c(d, (cx, cy + 78), "Nhà ở xã hội  ·  Vinhomes", font(BVM, 28), CREAM)
    return save(im, "title.png")

# ---------- SHOPHOUSE ----------
def make_shop():
    w, h = 1000, 360
    im = card_base(w, h, r=32, bg=(14, 22, 22), border=(70, 190, 170), bw=3)
    d = ImageDraw.Draw(im)
    cx = 30 + w / 2
    # inner accent bar
    d.rounded_rectangle((60, 70, 60 + w - 60, 70 + h - 80), radius=22, fill=(20, 36, 34, 220),
                        outline=(70, 190, 170, 80), width=1)
    text_c(d, (cx, 30 + 70), "HƠN", font(BVS, 28), CREAM)
    text_c(d, (cx, 30 + 155), "300 CĂN SHOPHOUSE", font(PH, 62), (90, 235, 210))
    text_c(d, (cx, 30 + 240), "tầng thương mại  ·  làm dịch vụ", font(BVM, 30), WHITE)
    text_c(d, (cx, 30 + 300), "theo lời dẫn", font(BVM, 22), (180, 190, 180))
    return save(im, "shop.png")

# ---------- 8 TỶ ----------
def make_price():
    w, h = 1000, 380
    im = card_base(w, h, r=32, bg=(28, 20, 8), border=GOLD, bw=3)
    d = ImageDraw.Draw(im)
    cx = 30 + w / 2
    d.rounded_rectangle((70, 70, 70 + w - 80, 70 + h - 80), radius=22, fill=(40, 28, 10, 200),
                        outline=GOLD + (90,), width=1)
    text_c(d, (cx, 30 + 78), "KHOẢNG", font(BVS, 28), CREAM)
    text_c(d, (cx, 30 + 168), "8 TỶ TRỞ LÊN", font(PH, 78), GOLD2)
    text_c(d, (cx, 30 + 258), "một căn ở đây thì quá hợp lý", font(BVB, 32), WHITE)
    text_c(d, (cx, 30 + 312), "lời dẫn  ·  chưa phải bảng giá chính thức", font(BVM, 22), (200, 180, 130))
    return save(im, "price.png")

# ---------- AMENITY ----------
def make_amenity():
    w, h = 1000, 420
    im = card_base(w, h, r=32, bg=(10, 20, 28), border=(70, 200, 220), bw=3)
    d = ImageDraw.Draw(im)
    cx = 30 + w / 2
    # two pills
    def pill(xy, tw, th, label, sub):
        x, y = xy
        d.rounded_rectangle((x, y, x + tw, y + th), radius=20, fill=(16, 36, 48, 230),
                            outline=(70, 200, 220, 200), width=2)
        text_c(d, (x + tw / 2, y + th * 0.42), label, font(PH, 36), (160, 240, 245))
        text_c(d, (x + tw / 2, y + th * 0.72), sub, font(BVM, 22), CREAM)
    gap = 24
    tw = (w - 80 - gap) / 2
    y0 = 30 + 70
    pill((30 + 40, y0), tw, 200, "HỌC VIỆN", "CẢNH SÁT")
    pill((30 + 40 + tw + gap, y0), tw, 200, "HỌC VIỆN", "AN NINH")
    text_c(d, (cx, 30 + 360), "Quy hoạch tại Phố Hiến  ·  sau này", font(BVM, 26), CREAM)
    return save(im, "amenity.png")

# ---------- 4400 ----------
def make_4400():
    w, h = 1000, 400
    im = card_base(w, h, r=32, bg=DARK, border=GOLD, bw=3)
    d = ImageDraw.Draw(im)
    cx = 30 + w / 2
    text_c(d, (cx, 30 + 90), "KHOẢNG", font(BVS, 28), CREAM)
    text_c(d, (cx, 30 + 190), "4.400 CĂN HỘ", font(PH, 82), YELLOW)
    text_c(d, (cx, 30 + 300), "nhà ở xã hội", font(BVB, 40), WHITE)
    return save(im, "c4400.png")

# ---------- INVEST / LIỀN KỀ ----------
def make_invest():
    w, h = 1000, 420
    im = card_base(w, h, r=32, bg=(22, 16, 10), border=(210, 150, 70), bw=3)
    d = ImageDraw.Draw(im)
    cx = 30 + w / 2
    text_c(d, (cx, 30 + 70), "CĂN LIỀN KỀ", font(PH, 52), GOLD2)
    # three mini chips
    labels = ["DỊCH VỤ", "CHO THUÊ", "CÀ PHÊ"]
    tw, th = 280, 90
    total = 3 * tw + 2 * 20
    x0 = 30 + (w - total) / 2
    y = 30 + 140
    for i, lab in enumerate(labels):
        x = x0 + i * (tw + 20)
        d.rounded_rectangle((x, y, x + tw, y + th), radius=16, fill=(40, 28, 14, 230),
                            outline=GOLD + (180,), width=2)
        text_c(d, (x + tw / 2, y + th / 2), lab, font(BVB, 30), WHITE)
    text_c(d, (cx, 30 + 330), "hợp lý để đầu tư", font(BVB, 36), CREAM)
    return save(im, "invest.png")

# ---------- COMPARE chart ----------
def make_compare():
    w, h = 1016, 560
    im = card_base(w, h, r=32, bg=DARK, border=GOLD, bw=3)
    d = ImageDraw.Draw(im)
    # two columns
    col_w, col_h = 430, 400
    y = 30 + 90
    gap = 40
    x1 = 30 + (w - (2 * col_w + gap)) / 2
    x2 = x1 + col_w + gap
    # left HN
    d.rounded_rectangle((x1, y, x1 + col_w, y + col_h), radius=22, fill=(28, 26, 24, 230),
                        outline=(120, 110, 90, 200), width=2)
    # right PH highlighted
    d.rounded_rectangle((x2, y, x2 + col_w, y + col_h), radius=22, fill=(42, 32, 12, 235),
                        outline=GOLD + (255,), width=3)
    def col(x, title, main, sub, main_color, title_color=CREAM):
        cx = x + col_w / 2
        text_c(d, (cx, y + 55), title, font(BVB, 30), title_color)
        text_c(d, (cx, y + 175), main, font(PH, 52), main_color)
        # wrap sub if needed
        text_c(d, (cx, y + 290), sub, font(BVM, 28), WHITE)
    col(x1, "HÀ NỘI", "HƠN 8 TỶ", "chỉ mua được 2PN", WHITE)
    col(x2, "PHỐ HIẾN", "KHOẢNG 8 TỶ", "75 m² · 4 tầng · MT 5 m", GOLD2, GOLD2)
    # VS badge
    vs_r = 36
    vsx, vsy = 30 + w / 2, y + col_h / 2
    d.ellipse((vsx - vs_r, vsy - vs_r, vsx + vs_r, vsy + vs_r), fill=GOLD + (255,))
    text_c(d, (vsx, vsy), "VS", font(BVBB, 26), DARK)
    text_c(d, (30 + w / 2, 30 + 42), "SO SÁNH CÙNG TẦM GIÁ", font(BVS, 24), CREAM)
    return save(im, "compare.png")

# ---------- CTA ----------
def make_cta():
    w, h = 1000, 360
    im = card_base(w, h, r=32, bg=(12, 16, 28), border=GOLD, bw=3)
    d = ImageDraw.Draw(im)
    cx = 30 + w / 2
    text_c(d, (cx, 30 + 90), "INBOX EM CƯỜNG", font(PH, 58), GOLD2)
    text_c(d, (cx, 30 + 190), "để nhận thông tin bảng giá", font(BVB, 34), WHITE)
    text_c(d, (cx, 30 + 270), "tham khảo  ·  không kèm số điện thoại", font(BVM, 24), CREAM)
    return save(im, "cta.png")

# ---------- rounded mask for map panel ----------
def make_map_mask():
    w, h = 1016, 1000
    r = 40
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=255)
    save(im.convert("RGBA"), "map_mask.png")
    # gold frame ring (transparent inside)
    fr = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=r, outline=GOLD + (255,), width=5)
    # inner thin
    d.rounded_rectangle((8, 8, w - 9, h - 9), radius=r - 6, outline=(255, 230, 160, 80), width=1)
    save(fr, "map_frame.png")
    # soft shadow
    sh = shadow_layer(w, h, r=r, blur=20, alpha=180, pad=36)
    save(sh, "map_shadow.png")
    # caption bar to sit on the map
    cap_w, cap_h = 860, 110
    cap = card_base(cap_w, cap_h, r=20, bg=(10, 10, 10), border=GOLD, bw=2)
    d = ImageDraw.Draw(cap)
    cx = 30 + cap_w / 2
    text_c(d, (cx, 30 + cap_h / 2 - 16), "HAPPY HOME PHỐ HIẾN", font(PH, 36), GOLD2)
    text_c(d, (cx, 30 + cap_h / 2 + 28), "Hưng Yên  ·  bán kính khoảng 1 km", font(BVM, 22), CREAM)
    save(cap, "map_caption.png")

if __name__ == "__main__":
    make_title(); make_shop(); make_price(); make_amenity()
    make_4400(); make_invest(); make_compare(); make_cta()
    make_map_mask()
    print("all gfx done")
