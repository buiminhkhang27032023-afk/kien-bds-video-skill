#!/usr/bin/env python3
"""NQS-style 7.5s map+line demo over real Phố Hiến / Hưng Yên satellite tiles."""

import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import math, json, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(str(WORK_DIR))
OUTD = Path(str(JOB_DIR / 'work' / 'demo_frames'))
OUTD.mkdir(parents=True, exist_ok=True)

W, H = 1080, 1920
FPS = 30
DUR = 7.5
N = int(round(DUR * FPS))
SITE = (106.0902, 20.6771)  # Phố Hiến (vị trí dự án đã dùng, trong khu Phố Hiến)

FB = str(ROOT / "PhuduBlack.ttf")
FBLACK = "/usr/share/fonts/truetype/sand-box/google/Be Vietnam Pro/BeVietnamPro-Black.ttf"
FBOLD = "/usr/share/fonts/truetype/sand-box/google/Be Vietnam Pro/BeVietnamPro-Bold.ttf"

RED = (225, 6, 10)
GOLD = (240, 194, 26)
YELN = (239, 253, 29)
WHT = (252, 252, 252)
BLK = (15, 15, 15)

def clamp(x, a=0, b=1):
    return max(a, min(b, x))
def ease_out(k):
    k = clamp(k); return 1 - (1 - k) ** 3
def ease_io(k):
    k = clamp(k); return k * k * (3 - 2 * k)
def ease_out_back(k, s=1.4):
    k = clamp(k)
    if k == 0: return 0
    k = k - 1
    return 1 + (s + 1) * k ** 3 + s * k ** 2
def elastic(k):
    k = clamp(k)
    if k in (0, 1): return k
    return 2 ** (-10 * k) * math.sin((k * 10 - 0.75) * 2 * math.pi / 3) + 1

_fc = {}
def font(size, path=FBLACK):
    k = (path, int(size))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]

def merc(lon, lat, z):
    n = 2 ** z
    return (lon + 180) / 360 * n * 256, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n * 256

MOS = {}
for z in (17, 16):
    toks = open(ROOT / f"m{z}_10842.jpg.meta").read().split()
    _, x0, y0 = toks[0], toks[1], toks[2]
    img = cv2.imread(str(ROOT / f"m{z}_10842.jpg"))
    pyr = [img]
    for i in range(3):
        pyr.append(cv2.pyrDown(pyr[-1]))
    MOS[z] = dict(x0=int(x0) * 256, y0=int(y0) * 256, pyr=pyr,
                  mpp=156543.03 * math.cos(math.radians(SITE[1])) / 2 ** z)

OFF = [0.0, 0.0]

def render_bg(Wm, z):
    M = MOS[z]
    s = Wm / W
    f = s / M["mpp"]
    lv = 0
    while f / (2 ** lv) >= 2 and lv < 3:
        lv += 1
    img = M["pyr"][lv]
    fl = f / (2 ** lv)
    sx, sy = merc(*SITE, z)
    sx += OFF[0] / M["mpp"]
    sy += OFF[1] / M["mpp"]
    cx = (sx - M["x0"]) / 2 ** lv
    cy = (sy - M["y0"]) / 2 ** lv
    A = np.array([[fl, 0, cx - fl * W / 2], [0, fl, cy - fl * H / 2]], np.float32)
    return cv2.warpAffine(img, A, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=(8, 10, 10))

def to_screen(lon, lat, Wm):
    z = 17
    sx, sy = merc(*SITE, z)
    px, py = merc(lon, lat, z)
    mpp = MOS[17]["mpp"]
    s = Wm / W
    return W / 2 + ((px - sx) * mpp - OFF[0]) / s, H / 2 + ((py - sy) * mpp - OFF[1]) / s

def Wcam(t):
    # 2200m -> 10500m, 0.25-5.4s ease-io, then hold
    if t < 0.25:
        return 2200
    return 2200 * (7200 / 2200) ** ease_io((t - 0.25) / 5.15)

def cam_off(t):
    # slight west pan only — mosaic ends ~4.1 km west of the site
    k = ease_io((t - 0.3) / 5.0)
    return (-480 * k, 220 * k)

# vignette
yy, xx = np.mgrid[0:H, 0:W]
vig = np.clip(1 - 0.55 * (((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.60)) ** 2), 0.38, 1).astype(np.float32)[..., None]

ct16 = json.load(open(ROOT / "ct16.json"))
R = json.load(open(ROOT / "routes2.json"))
# route to Bệnh viện Đa khoa tỉnh Hưng Yên (OSM/OSRM, job trước)
def clean_route(key):
    v = R[key]
    pts = [SITE]
    # skip geom[0] if it is the snap just south of the site (avoids a hook along CT.16)
    geom = [tuple(c) for c in v["geom"]]
    if geom:
        pts += geom[1:] if math.hypot(geom[0][0]-SITE[0], geom[0][1]-SITE[1]) < 0.002 else geom
    # end at official lon/lat
    pts.append((v["lon"], v["lat"]))
    out = [pts[0]]
    for p in pts[1:]:
        if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 1e-6:
            out.append(p)
    return out
bv_geom = clean_route("bv")

def polyline_partial(pts, k):
    if k <= 0 or len(pts) < 2:
        return []
    L = [0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    tgt = L[-1] * clamp(k)
    out = [pts[0]]
    for i in range(1, len(pts)):
        if L[i] <= tgt:
            out.append(pts[i])
        else:
            a, b = pts[i - 1], pts[i]
            r = (tgt - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
            out.append((a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r))
            break
    return out

def glow_line(lay, pts, col, core=10, glow=True):
    if len(pts) < 2:
        return
    if glow:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(g).line(pts, fill=col + (100,), width=int(core * 2.4), joint="curve")
        lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(11)))
    d = ImageDraw.Draw(lay)
    d.line(pts, fill=col + (255,), width=core, joint="curve")
    d.line(pts, fill=(255, 255, 255, 150), width=max(2, core // 4), joint="curve")

def dashed_partial(lay, pts, col, w=8, dash=26, gap=18, k=1, glow=True):
    if k <= 0 or len(pts) < 2:
        return
    pts = polyline_partial(pts, k)
    # flatten dashes
    segs = []
    acc = 0
    on = True
    for a, b in zip(pts, pts[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        pos = 0
        while pos < seg:
            L = (dash if on else gap) - acc
            st = min(seg - pos, L)
            if on:
                p0 = (a[0] + (b[0] - a[0]) * pos / seg, a[1] + (b[1] - a[1]) * pos / seg)
                p1 = (a[0] + (b[0] - a[0]) * (pos + st) / seg, a[1] + (b[1] - a[1]) * (pos + st) / seg)
                segs.append((p0, p1))
            pos += st
            acc += st
            if acc >= (dash if on else gap) - 1e-6:
                acc = 0
                on = not on
    if not segs:
        return
    if glow:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dg = ImageDraw.Draw(g)
        for p0, p1 in segs:
            dg.line([p0, p1], fill=col + (90,), width=int(w * 2.2))
        lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(lay)
    for p0, p1 in segs:
        d.line([p0, p1], fill=col + (255,), width=w)

def pin_white(s=1.0):
    w, h = int(48 * s), int(66 * s)
    im = Image.new("RGBA", (w, h + 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = w / 2 - 2
    cx, cy = w / 2, r + 3
    # shadow
    d.ellipse([cx - r * 0.55, h + 2, cx + r * 0.55, h + 12], fill=(0, 0, 0, 110))
    # teardrop
    d.polygon([(cx - r * 0.78, cy + r * 0.45), (cx, h - 2), (cx + r * 0.78, cy + r * 0.45)], fill=WHT)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHT, outline=(210, 210, 210), width=2)
    d.ellipse([cx - r * 0.38, cy - r * 0.38, cx + r * 0.38, cy + r * 0.38], fill=(45, 45, 48))
    return im

PIN = pin_white()

def label_pill(text, fill=(255, 255, 255, 245), fg=(20, 20, 20), size=28, pad=(18, 10), lines=None):
    lines = lines or [text]
    f = font(size, FBLACK if size >= 26 else FBOLD)
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    bbs = [tmp.textbbox((0, 0), ln, font=f) for ln in lines]
    tw = max(b[2] - b[0] for b in bbs)
    th = sum(b[3] - b[1] for b in bbs) + (len(lines) - 1) * 4
    w, h = tw + pad[0] * 2, th + pad[1] * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 10, fill=fill)
    y = pad[1]
    for ln, b in zip(lines, bbs):
        lw = b[2] - b[0]
        d.text((pad[0] + (tw - lw) / 2 - b[0], y - b[1]), ln, font=f, fill=fg)
        y += (b[3] - b[1]) + 4
    return im

def with_pointer(pill, side="down"):
    """Add a triangular pointer. Returns (image, tip offset from image center)."""
    pw, ph = pill.size
    tri = 16
    if side == "down":
        im = Image.new("RGBA", (pw, ph + tri), (0, 0, 0, 0))
        im.paste(pill, (0, 0), pill)
        d = ImageDraw.Draw(im)
        cx = pw // 2
        d.polygon([(cx - 14, ph - 1), (cx + 14, ph - 1), (cx, ph + tri - 1)], fill=pill.getpixel((pw // 2, ph // 2)))
        # ensure fill from a corner of the pill (opaque)
        fill = (255, 255, 255, 245)
        d.polygon([(cx - 14, ph - 1), (cx + 14, ph - 1), (cx, ph + tri - 1)], fill=fill)
        return im, (0, (ph + tri) / 2)  # tip is at bottom; to place tip at (x,y), paste center at (x, y - tip_y + h/2) wait
    if side == "up":
        im = Image.new("RGBA", (pw, ph + tri), (0, 0, 0, 0))
        im.paste(pill, (0, tri), pill)
        d = ImageDraw.Draw(im)
        cx = pw // 2
        fill = (255, 255, 255, 245)
        d.polygon([(cx - 14, tri), (cx + 14, tri), (cx, 0)], fill=fill)
        return im, (0, -(ph + tri) / 2)
    return pill, (0, 0)

def paste_c(lay, im, x, y, scale=1.0, anchor="center"):
    if scale <= 0.01:
        return
    if scale != 1.0:
        nw, nh = max(1, int(im.width * scale)), max(1, int(im.height * scale))
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    if anchor == "center":
        px, py = int(x - im.width / 2), int(y - im.height / 2)
    elif anchor == "tip_down":
        # pointer at bottom center; tip sits at (x,y)
        px, py = int(x - im.width / 2), int(y - im.height)
    elif anchor == "tip_up":
        px, py = int(x - im.width / 2), int(y)
    elif anchor == "pin_tip":
        # teardrop tip is near y = height - 16 (shadow below)
        tip = im.height - int(16 * (im.height / 80))
        px, py = int(x - im.width / 2), int(y - tip)
    else:
        px, py = int(x), int(y)
    lay.alpha_composite(im, (px, py))

# pre-render labels
LBL_SITE = label_pill("PHỐ HIẾN", size=30, pad=(20, 11))
LBL_SITE, _ = with_pointer(LBL_SITE, "down")
LBL_BV = label_pill("", size=24, pad=(16, 9), lines=["BV ĐA KHOA", "TỈNH HƯNG YÊN"])
LBL_BV, _ = with_pointer(LBL_BV, "down")
LBL_CT = label_pill("CAO TỐC CT.16", fill=GOLD + (255,), fg=(20, 20, 18), size=26, pad=(16, 9))

# bottom title
def make_title():
    l1 = "VỊ TRÍ"
    l2 = "PHỐ HIẾN – HƯNG YÊN"
    f1 = font(78, FB)
    f2 = font(70, FB)
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    b1 = tmp.textbbox((0, 0), l1, font=f1)
    b2 = tmp.textbbox((0, 0), l2, font=f2)
    w = max(b1[2] - b1[0], b2[2] - b2[0]) + 40
    h = (b1[3] - b1[1]) + (b2[3] - b2[1]) + 36
    im = Image.new("RGBA", (w, h + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # soft shadow
    for dx, dy in ((2, 3), (0, 4), (3, 2)):
        d.text(((w - (b1[2] - b1[0])) / 2 - b1[0] + dx, 4 + dy), l1, font=f1, fill=(0, 0, 0, 140))
        d.text(((w - (b2[2] - b2[0])) / 2 - b2[0] + dx, 4 + (b1[3] - b1[1]) + 12 + dy), l2, font=f2, fill=(0, 0, 0, 140))
    im = im.filter(ImageFilter.GaussianBlur(2))
    d = ImageDraw.Draw(im)
    d.text(((w - (b1[2] - b1[0])) / 2 - b1[0], 4), l1, font=f1, fill=WHT)
    d.text(((w - (b2[2] - b2[0])) / 2 - b2[0], 4 + (b1[3] - b1[1]) + 12), l2, font=f2, fill=GOLD)
    return im

TITLE = make_title()

# attribution small
ATTR_F = font(16, FBOLD)
def draw_attr(lay):
    t = "Nền: Esri World Imagery"
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    bb = tmp.textbbox((0, 0), t, font=ATTR_F)
    d = ImageDraw.Draw(lay)
    d.text((24, H - 42), t, font=ATTR_F, fill=(220, 220, 220, 160))

def frame(i):
    t = i / FPS
    Wm = Wcam(t)
    OFF[:] = cam_off(t)
    if Wm < 2800:
        bg = render_bg(Wm, 17)
    elif Wm > 3600:
        bg = render_bg(Wm, 16)
    else:
        k = (Wm - 2800) / 800
        bg = cv2.addWeighted(render_bg(Wm, 17), 1 - k, render_bg(Wm, 16), k, 0)
    bg = np.clip(bg.astype(np.float32) * 0.62 * vig, 0, 255).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(bg, cv2.COLOR_BGR2RGB)).convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    S = lambda lon, lat: to_screen(lon, lat, Wm)

    # CT.16 gold dashed reveal 1.6-4.6s
    kct = ease_out((t - 1.6) / 3.0)
    if kct > 0:
        pts = [S(*p) for p in ct16]
        dashed_partial(lay, pts, GOLD, w=9, dash=28, gap=18, k=kct, glow=True)
        if kct > 0.55:
            # label near a point ~1.2 km north of site along CT.16
            lp = S(106.0833, 20.7028)  # CT.16, ~2.9 km north of site
            sc = ease_out_back((t - 3.3) / 0.35)
            paste_c(lay, LBL_CT, lp[0] + 90, lp[1] - 8, scale=sc)

    # red route to BV 0.7-4.4s
    kr = ease_out((t - 0.7) / 3.7)
    if kr > 0:
        pts = [S(*p) for p in bv_geom]
        glow_line(lay, polyline_partial(pts, kr), RED, core=11)
        if kr >= 1:
            ex, ey = pts[-1]
            sc = ease_out_back((t - 4.4) / 0.35)
            paste_c(lay, PIN, ex, ey, scale=sc * 0.85, anchor="pin_tip")
            # keep the whole pill inside the frame
            lx = ex + 36
            half = LBL_BV.width * sc / 2
            lx = min(max(lx, 16 + half), W - 16 - half)
            paste_c(lay, LBL_BV, lx, ey - 78, scale=sc, anchor="tip_down")

    # site pin + label (label well above the pin head)
    sx, sy = S(*SITE)
    kp = elastic((t - 0.12) / 0.65)
    if kp > 0:
        paste_c(lay, PIN, sx, sy, scale=kp, anchor="pin_tip")
        ks = ease_out_back((t - 0.45) / 0.35)
        if ks > 0:
            paste_c(lay, LBL_SITE, sx, sy - 78, scale=ks, anchor="tip_down")

    im.alpha_composite(lay)

    # bottom title 5.15s
    kt = ease_out((t - 5.15) / 0.45)
    if kt > 0:
        # slight rise
        ty = H - 220 - (1 - kt) * 24
        tmp = TITLE.copy()
        # apply alpha
        a = tmp.split()[-1].point(lambda p: int(p * kt))
        tmp.putalpha(a)
        im.alpha_composite(tmp, (int((W - tmp.width) / 2), int(ty)))

    draw_attr(im)
    return im.convert("RGB")

def main():
    for i in range(N):
        fr = frame(i)
        fr.save(OUTD / f"fr_{i:04d}.jpg", quality=93, subsampling=0)
        if i % 30 == 0 or i == N - 1:
            print(f"  frame {i}/{N-1} t={i/FPS:.2f}s", flush=True)
    print("frames done", N)

if __name__ == "__main__":
    main()
