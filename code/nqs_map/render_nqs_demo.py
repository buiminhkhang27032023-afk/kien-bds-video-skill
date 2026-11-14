#!/usr/bin/env python3
"""NQS-style 9:16 map demo for Gamuda Central Park HH2 (Yên Sở)."""

import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import math, os, sys, json, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
import cv2

ROOT = Path(str(JOB_DIR))
WORK = ROOT / "work"
WORK.mkdir(exist_ok=True)
TILE_DIR = Path(str(TILE_DIR))
TILE_DIR.mkdir(exist_ok=True)
sys.path.insert(0, str(_BdsPath(__file__).resolve().parent))
import seg4 as S

W, H, FPS = 1080, 1920, 30
DUR = 11.0
NFR = int(DUR * FPS)
CEN = S.CEN  # site center
TOW = S.T
HH2 = list(S.HH2) + [S.HH2[0]]
_lake = json.loads((WORK / "lake_gamuda.json").read_text())
LAKE = _lake["pts"]  # OSM "Hồ sinh thái Gamuda City", mép ~146 m từ toà C
FD = "/usr/share/fonts/truetype/sand-box/google/Be Vietnam Pro/"

def font(weight, size):
    return ImageFont.truetype(FD + f"BeVietnamPro-{weight}.ttf", size)

# palette (NQS neon / luxury)
GOLD = (248, 220, 72)
GOLD2 = (248, 200, 88)
YELLOW = (248, 248, 16)
CYAN = (32, 232, 232)
LIME = (40, 248, 16)
ORANGE = (248, 152, 32)
WHITE = (255, 255, 255)
CREAM = (245, 236, 214)
COPPER = (152, 80, 56)
TEAL_F = (20, 160, 170)

def wpx(lat, lon, z):
    n = 256 * (2 ** z)
    x = (lon + 180.0) / 360.0 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y

def tile_img(z, x, y):
    fn = TILE_DIR / f"esri_{z}_{x}_{y}.jpg"
    if not fn.exists() or fn.stat().st_size < 1000:
        url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
        req = urllib.request.Request(url, headers={"User-Agent": "GrokBotMap/1.0"})
        data = urllib.request.urlopen(req, timeout=30).read()
        fn.write_bytes(data)
    return Image.open(fn).convert("RGB")

def build_mosaic(z, lat0, lon0, lat1, lon1):
    """lat0<lat1, lon0<lon1. Return (mosaic RGB, x0, y0) in z-pixel space."""
    x0, y1 = wpx(lat0, lon0, z)  # south-west: larger y
    x1, y0 = wpx(lat1, lon1, z)
    tx0, ty0 = int(x0 // 256), int(y0 // 256)
    tx1, ty1 = int(x1 // 256), int(y1 // 256)
    cache = WORK / f"mosaic_z{z}_{tx0}_{ty0}_{tx1}_{ty1}.jpg"
    meta = WORK / f"mosaic_z{z}_{tx0}_{ty0}_{tx1}_{ty1}.json"
    if cache.exists() and meta.exists():
        print("reuse mosaic", cache)
        m = json.loads(meta.read_text())
        return Image.open(cache).convert("RGB"), m["ox"], m["oy"], z
    print(f"build mosaic z{z} tiles {tx0}:{tx1} x {ty0}:{ty1}")
    M = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for i in range(tx0, tx1 + 1):
        for j in range(ty0, ty1 + 1):
            try:
                M.paste(tile_img(z, i, j), ((i - tx0) * 256, (j - ty0) * 256))
            except Exception as e:
                print("tile fail", z, i, j, e)
    M.save(cache, quality=92)
    meta.write_text(json.dumps({"ox": tx0 * 256, "oy": ty0 * 256, "z": z}))
    return M, tx0 * 256, ty0 * 256, z

# one wide mosaic z15 (~4.8 m/px) and one detailed z17 (~1.2 m/px)
# bbox covers Yên Sở + Pháp Vân + a bit of inner Hoàng Mai
MOS15, OX15, OY15, Z15 = build_mosaic(15, 20.910, 105.810, 21.020, 105.910)
MOS17, OX17, OY17, Z17 = build_mosaic(17, 20.940, 105.835, 20.980, 105.890)
print("mosaics", MOS15.size, MOS17.size)

def grade(im, dark=1.0):
    """dark=0 natural-dark, dark=1 full luxury crush."""
    im = ImageEnhance.Color(im).enhance(0.72 - 0.32 * dark)
    im = ImageEnhance.Brightness(im).enhance(0.78 - 0.32 * dark)
    im = ImageEnhance.Contrast(im).enhance(1.06 + 0.12 * dark)
    # slight olive/warm shift toward NQS
    a = np.asarray(im).astype(np.float32)
    a[..., 2] *= 0.90  # reduce blue
    a[..., 1] *= 0.97
    a = np.clip(a, 0, 255).astype(np.uint8)
    im = Image.fromarray(a)
    return im

# pre-grade both
g15p, g17p = WORK/"mosaic_z15_graded.jpg", WORK/"mosaic_z17_graded.jpg"
if g15p.exists() and g17p.exists():
    print("reuse graded mosaics")
    G15 = Image.open(g15p).convert("RGB")
    G17 = Image.open(g17p).convert("RGB")
else:
    print("grading…")
    G15 = grade(MOS15, dark=0.35)
    G17 = grade(MOS17, dark=0.75)
    G15.save(g15p, quality=92)
    G17.save(g17p, quality=92)
    print("graded")

ARR15 = np.asarray(G15)
ARR17 = np.asarray(G17)

def crop_from(mos, ox, oy, z, lat, lon, mpp, out_w, out_h):
    """Crop mosaic so that (lat,lon) is center, mpp meters/pixel at output."""
    mpp_z = 156543.03 * math.cos(math.radians(lat)) / (2 ** z)
    k = mpp / mpp_z  # mosaic pixels per output pixel
    cx, cy = wpx(lat, lon, z)
    mx, my = cx - ox, cy - oy
    hw, hh = out_w * k / 2, out_h * k / 2
    box = [mx - hw, my - hh, mx + hw, my + hh]
    # PIL resize(box=) requires the box to lie inside the image
    pad_l = max(0, int(math.ceil(0 - box[0])))
    pad_t = max(0, int(math.ceil(0 - box[1])))
    pad_r = max(0, int(math.ceil(box[2] - mos.width)))
    pad_b = max(0, int(math.ceil(box[3] - mos.height)))
    src = mos
    if pad_l or pad_t or pad_r or pad_b:
        src = Image.new("RGB", (mos.width + pad_l + pad_r, mos.height + pad_t + pad_b), (10, 12, 12))
        src.paste(mos, (pad_l, pad_t))
        box = [box[0] + pad_l, box[1] + pad_t, box[2] + pad_l, box[3] + pad_t]
    box = (
        max(0, box[0]), max(0, box[1]),
        min(src.width, box[2]), min(src.height, box[3]),
    )
    return src.resize((out_w, out_h), Image.Resampling.BILINEAR, box=box)

def merc_scale(lat, z):
    return 156543.03 * math.cos(math.radians(lat)) / (2 ** z)

def to_px(lat, lon, cam):
    """cam: (clat, clon, mpp). return (x,y) in output pixels."""
    clat, clon, mpp = cam
    # delta mercator meters
    # use local equirect approx (ok at this scale) + mercator y
    x0, y0 = wpx(clat, clon, 17)
    x, y = wpx(lat, lon, 17)
    mpp17 = merc_scale(clat, 17)
    dx = (x - x0) * mpp17 / mpp
    dy = (y - y0) * mpp17 / mpp
    return W / 2 + dx, H / 2 + dy

# easing
def clamp(x, a=0, b=1):
    return a if x < a else b if x > b else x

def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)

def smoother(x):
    x = clamp(x)
    return x * x * x * (x * (x * 6 - 15) + 10)

def expo_io(x):
    x = clamp(x)
    if x == 0: return 0
    if x == 1: return 1
    if x < 0.5:
        return 0.5 * (2 ** (20 * x - 10))
    return 1 - 0.5 * (2 ** (-20 * x + 10))

def back_out(x):
    x = clamp(x)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def prog(t, t0, dur):
    return clamp((t - t0) / dur) if dur > 0 else 1

# camera keyframes (t, lat, lon, mpp)
CAMK = [
    (0.00, 20.9638, 105.8562, 3.35),   # wide Yên Sở / hồ, site still readable
    (1.15, 20.9628, 105.8574, 2.70),
    (1.25, 20.9620, 105.8582, 2.10),
    (2.05, 20.9596, 105.8601, 0.92),   # smash to site
    (3.80, 20.9597, 105.8602, 0.88),
    (6.50, 20.9604, 105.8604, 1.15),
    (8.40, 20.9610, 105.8596, 1.35),
    (11.0, 20.9612, 105.8594, 1.40),
]

def cam_at(t):
    for (t0, a0, o0, m0), (t1, a1, o1, m1) in zip(CAMK, CAMK[1:]):
        if t <= t1 or t1 == CAMK[-1][0]:
            u = (t - t0) / (t1 - t0) if t1 != t0 else 1
            # smash zoom segment uses expo
            if 1.15 <= t0 <= 1.25 or 1.15 <= t1 <= 2.10:
                e = expo_io(u)
            else:
                e = smoother(u)
            lat = a0 + (a1 - a0) * e
            lon = o0 + (o1 - o0) * e
            # log mpp
            mpp = math.exp(math.log(m0) + (math.log(m1) - math.log(m0)) * e)
            return lat, lon, mpp
    return CAMK[-1][1], CAMK[-1][2], CAMK[-1][3]

def zoom_blur(arr, amount, steps=7):
    if amount <= 0.002:
        return arr
    h, w = arr.shape[:2]
    acc = arr.astype(np.float32)
    for i in range(1, steps + 1):
        s = 1.0 + amount * i / steps
        z = cv2.resize(arr, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
        y0 = (z.shape[0] - h) // 2
        x0 = (z.shape[1] - w) // 2
        acc += z[y0:y0 + h, x0:x0 + w]
    return np.clip(acc / (steps + 1), 0, 255).astype(np.uint8)

def pick_base(cam):
    lat, lon, mpp = cam
    if mpp < 1.55:
        mos, ox, oy, z = G17, OX17, OY17, 17
    else:
        mos, ox, oy, z = G15, OX15, OY15, 15
    return crop_from(mos, ox, oy, z, lat, lon, mpp, W, H)

# geometry helpers
def merge_lines(lines, max_gap=80):
    """lines: list of list of (lat,lon). Return list of polylines in meters-ish, keep as-is (multi)."""
    return [[(p[0], p[1]) for p in ln] for ln in lines if len(ln) >= 2]

def poly_len_px(pts):
    s = 0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        s += math.hypot(x2 - x1, y2 - y1)
    return s

def partial_poly(pts, f):
    if f <= 0 or len(pts) < 2:
        return []
    if f >= 1:
        return pts
    total = poly_len_px(pts)
    need = total * f
    out = [pts[0]]
    acc = 0
    for a, b in zip(pts, pts[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        if acc + d >= need:
            t = (need - acc) / d if d else 0
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            return out
        out.append(b)
        acc += d
    return out

def haversine(a, b):
    R = 6371000
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dphi = p2 - p1
    dl = math.radians(b[1] - a[1])
    x = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(x))

def ring_pts(center, radius_m, n=180):
    lat, lon = center
    pts = []
    for i in range(n + 1):
        ang = 2 * math.pi * i / n
        # dest point
        d = radius_m / 6371000
        lat1 = math.radians(lat)
        lon1 = math.radians(lon)
        lat2 = math.asin(math.sin(lat1) * math.cos(d) + math.cos(lat1) * math.sin(d) * math.cos(ang))
        lon2 = lon1 + math.atan2(math.sin(ang) * math.sin(d) * math.cos(lat1),
                                 math.cos(d) - math.sin(lat1) * math.sin(lat2))
        pts.append((math.degrees(lat2), math.degrees(lon2)))
    return pts

def closest_point_on_lines(lines, target):
    best, bd = None, 1e18
    for ln in lines:
        for p in ln:
            d = haversine(p, target)
            if d < bd:
                bd, best = d, p
    return best, bd

# prepare road polylines clipped near site for drawing
def clip_lines_bbox(lines, lat0, lat1, lon0, lon1):
    out = []
    for ln in lines:
        cur = []
        for p in ln:
            ok = lat0 <= p[0] <= lat1 and lon0 <= p[1] <= lon1
            if ok:
                cur.append((p[0], p[1]))
            else:
                if len(cur) >= 2:
                    out.append(cur)
                cur = []
        if len(cur) >= 2:
            out.append(cur)
    return out

VD3_FULL = json.loads((WORK / "vd3_oneway.json").read_text())
# one carriageway, west → east
if VD3_FULL[0][1] > VD3_FULL[-1][1]:
    VD3_FULL = list(reversed(VD3_FULL))
# clip to the visible corridor so stroke-reveal happens on-screen (not from 105.807)
VD3_FULL = [p for p in VD3_FULL if 105.848 <= p[1] <= 105.878]
VD3 = [VD3_FULL]
TAM = clip_lines_bbox(S.TAM_L, 20.955, 20.972, 105.860, 105.885)

def longest_run(lines):
    if not lines:
        return []
    return max(lines, key=lambda ln: sum(haversine(a, b) for a, b in zip(ln, ln[1:])))

VD3_MAIN = VD3_FULL
TAM_MAIN = longest_run(TAM)

def draw_lines_batch(canvas, list_of_pts, color, width, alpha=255, glow=10):
    """Draw many polylines with a single tight-bbox glow blur."""
    segs = [pts for pts in list_of_pts if pts and len(pts) >= 2]
    if not segs:
        return
    xs, ys = [], []
    for pts in segs:
        for x, y in pts:
            xs.append(x)
            ys.append(y)
    pad = int(width + glow * 4 + 8)
    x0 = max(0, int(min(xs)) - pad)
    y0 = max(0, int(min(ys)) - pad)
    x1 = min(canvas.size[0], int(max(xs)) + pad)
    y1 = min(canvas.size[1], int(max(ys)) + pad)
    if x1 <= x0 or y1 <= y0:
        return
    bw, bh = x1 - x0, y1 - y0
    if glow and glow > 0:
        g = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        gc = color + (min(255, int(alpha * 0.7)),)
        gw = int(width + glow * 2)
        for pts in segs:
            ip = [(int(x - x0), int(y - y0)) for x, y in pts]
            gd.line(ip, fill=gc, width=gw, joint="curve")
        ga = np.asarray(g)
        k = max(3, int(glow) * 2 + 1)
        if k % 2 == 0:
            k += 1
        ga = cv2.GaussianBlur(ga, (k, k), glow * 0.85)
        canvas.alpha_composite(Image.fromarray(ga), (x0, y0))
    lay = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    r = max(1, int(width / 2))
    fill = color + (alpha,)
    for pts in segs:
        ip = [(int(x - x0), int(y - y0)) for x, y in pts]
        d.line(ip, fill=fill, width=int(width), joint="curve")
        d.ellipse([ip[0][0] - r, ip[0][1] - r, ip[0][0] + r, ip[0][1] + r], fill=fill)
        d.ellipse([ip[-1][0] - r, ip[-1][1] - r, ip[-1][0] + r, ip[-1][1] + r], fill=fill)
    canvas.alpha_composite(lay, (x0, y0))


def draw_glow_line(canvas, pts, color, width, alpha=255, glow=10):
    draw_lines_batch(canvas, [pts], color, width, alpha, glow)

def draw_dash_line(canvas, pts, color, width, dash=22, gap=12, alpha=255, glow=6):
    if len(pts) < 2:
        return
    # flatten dashed
    segs = []
    on = True
    acc = 0
    buf = [pts[0]]
    period_on, period_off = dash, gap
    for a, b in zip(pts, pts[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        t = 0
        while t < seg:
            remain = (period_on if on else period_off) - acc
            step = min(remain, seg - t)
            x = a[0] + (b[0] - a[0]) * (t + step) / seg
            y = a[1] + (b[1] - a[1]) * (t + step) / seg
            if on:
                buf.append((x, y))
            t += step
            acc += step
            if acc >= (period_on if on else period_off) - 1e-6:
                if on and len(buf) >= 2:
                    segs.append(buf)
                buf = [(x, y)]
                acc = 0
                on = not on
    if on and len(buf) >= 2:
        segs.append(buf)
    draw_lines_batch(canvas, segs, color, width, alpha, glow)

def draw_poly_fill(canvas, pts, fill, outline, width, fill_a, out_a=255, glow=8):
    if len(pts) < 3:
        return
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ip = [(int(x), int(y)) for x, y in pts]
    d.polygon(ip, fill=fill + (fill_a,))
    canvas.alpha_composite(lay)
    if outline:
        closed = ip + [ip[0]]
        draw_glow_line(canvas, closed, outline, width, out_a, glow)

def pill(text, sub, bg, fg=WHITE, tsize=28, ssize=20):
    ft = font("ExtraBold", tsize)
    fs = font("Medium", ssize) if sub else None
    pad_x, pad_y = 16, 10
    bb = ft.getbbox(text)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    sw = sh = 0
    if sub:
        sb = fs.getbbox(sub)
        sw, sh = sb[2] - sb[0], sb[3] - sb[1]
        tw = max(tw, sw)
        th = th + 6 + sh
    img = Image.new("RGBA", (tw + 2 * pad_x, th + 2 * pad_y), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, img.width - 1, img.height - 1], radius=12, fill=bg + (235,))
    d.text((pad_x - bb[0], pad_y - bb[1]), text, font=ft, fill=fg + (255,))
    if sub:
        d.text((pad_x - sb[0], pad_y + (bb[3] - bb[1]) + 6 - sb[1]), sub, font=fs, fill=fg + (230,))
    # soft shadow
    shad = Image.new("RGBA", (img.width + 16, img.height + 16), (0, 0, 0, 0))
    s2 = Image.new("RGBA", img.size, (0, 0, 0, 160))
    s2.putalpha(img.split()[-1].point(lambda v: int(v * 0.55)))
    s2 = s2.filter(ImageFilter.GaussianBlur(4))
    shad.paste(s2, (8, 8), s2)
    shad.alpha_composite(img, (4, 3))
    return shad

def project_pin(scale=1.0):
    """Gold-rimmed rounded card + teardrop, NQS luxury pin."""
    tw, th = 280, 118
    card = Image.new("RGBA", (tw, th + 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    # shadow
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([12, 14, tw - 4, th + 8], radius=22, fill=(0, 0, 0, 140))
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    card.alpha_composite(sh)
    # gold rim circle-ish rounded rect
    d.rounded_rectangle([8, 6, tw - 8, th - 2], radius=20, fill=(42, 32, 18, 245), outline=GOLD + (255,), width=4)
    f1 = font("Medium", 16)
    f2 = font("ExtraBold", 22)
    t1, t2 = "GAMUDA", "CENTRAL PARK"
    b1, b2 = f1.getbbox(t1), f2.getbbox(t2)
    d.text(((tw - (b1[2] - b1[0])) / 2 - b1[0], 22 - b1[1]), t1, font=f1, fill=GOLD2 + (255,))
    d.text(((tw - (b2[2] - b2[0])) / 2 - b2[0], 48 - b2[1]), t2, font=f2, fill=CREAM + (255,))
    # teardrop
    cx, cy, r = tw // 2, th + 14, 13
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD + (255,))
    d.polygon([(cx - r + 2, cy + 2), (cx + r - 2, cy + 2), (cx, cy + 28)], fill=GOLD + (255,))
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(40, 30, 16, 255))
    if scale != 1.0:
        nw, nh = int(card.width * scale), int(card.height * scale)
        card = card.resize((max(1, nw), max(1, nh)), Image.Resampling.LANCZOS)
    return card

def letter_pin(letter, scale=1.0):
    r = 28
    img = Image.new("RGBA", (r * 2 + 16, r * 2 + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = (r + 8, r + 8)
    d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=(30, 24, 12, 240), outline=GOLD + (255,), width=3)
    f = font("ExtraBold", 28)
    bb = f.getbbox(letter)
    d.text((c[0] - (bb[2] - bb[0]) / 2 - bb[0], c[1] - (bb[3] - bb[1]) / 2 - bb[1] - 1),
           letter, font=f, fill=CREAM + (255,))
    if scale != 1.0:
        img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.Resampling.LANCZOS)
    return img

def paste_center(canvas, sprite, xy, anchor="center"):
    x, y = xy
    w, h = sprite.size
    if anchor == "center":
        px, py = int(x - w / 2), int(y - h / 2)
    elif anchor == "pin":  # teardrop tip near bottom-center
        px, py = int(x - w / 2), int(y - h + 8)
    else:
        px, py = int(x), int(y)
    canvas.alpha_composite(sprite, (px, py))
    return (px, py, px + w, py + h)

def text_on_path(canvas, text, pts, color, size=30, offset=-18):
    """Place label rotated at mid of visible polyline."""
    if len(pts) < 2 or not text:
        return
    # mid by length
    total = poly_len_px(pts)
    mid = total / 2
    acc = 0
    ax = ay = ang = 0
    for a, b in zip(pts, pts[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        if acc + d >= mid:
            t = (mid - acc) / d if d else 0
            ax = a[0] + (b[0] - a[0]) * t
            ay = a[1] + (b[1] - a[1]) * t
            ang = math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))
            break
        acc += d
    else:
        ax, ay = pts[len(pts) // 2]
        ang = 0
    if ang > 90:
        ang -= 180
    if ang < -90:
        ang += 180
    f = font("ExtraBold", size)
    bb = f.getbbox(text)
    tw, th = bb[2] - bb[0] + 8, bb[3] - bb[1] + 8
    T = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(T)
    # dark halo
    for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1)]:
        d.text((4 - bb[0] + dx, 4 - bb[1] + dy), text, font=f, fill=(0, 0, 0, 200))
    d.text((4 - bb[0], 4 - bb[1]), text, font=f, fill=color + (255,))
    # offset perpendicular (screen up roughly)
    R = T.rotate(ang, expand=True, resample=Image.Resampling.BICUBIC)
    rad = math.radians(ang)
    ox = offset * math.sin(rad)
    oy = offset * math.cos(rad)
    paste_center(canvas, R, (ax + ox, ay + oy), "center")

def title_block(text, sub, scale=1.0, alpha=255):
    f1 = font("ExtraBold", 64)
    f2 = font("Medium", 28)
    b1, b2 = f1.getbbox(text), f2.getbbox(sub)
    w = max(b1[2] - b1[0], b2[2] - b2[0]) + 8
    h = (b1[3] - b1[1]) + 16 + (b2[3] - b2[1])
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # shadow
    d.text(((-b1[0]), -b1[1] + 2), text, font=f1, fill=(0, 0, 0, 200))
    d.text(((-b1[0]), -b1[1]), text, font=f1, fill=WHITE + (alpha,))
    d.text(((w - (b2[2] - b2[0])) / 2 - b2[0], (b1[3] - b1[1]) + 12 - b2[1]),
           sub, font=f2, fill=GOLD2 + (alpha,))
    if scale != 1:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.Resampling.LANCZOS)
    return im

PIN = project_pin()
LP = {k: letter_pin(k) for k in "ABC"}
PILLS = {
    "vd3": pill("VÀNH ĐAI 3", "khoảng 514 m", YELLOW, fg=(20, 20, 10), tsize=26, ssize=20),
    "lake": pill("HỒ SINH THÁI", "khoảng 150 m từ toà C", CYAN, fg=(10, 30, 30), tsize=26, ssize=20),
    "tam": pill("TAM TRINH", "khoảng 1,4 km · 3 phút", LIME, fg=(10, 30, 10), tsize=26, ssize=20),
    "pv": pill("PHÁP VÂN · PV–CG", "khoảng 3,9 km · 6 phút", ORANGE, tsize=22, ssize=18),
    "ql": pill("QUỐC LỘ 1A", "khoảng 4,4 km · 6 phút", (152, 80, 240), tsize=22, ssize=18),
    "nn": pill("BẾN XE NƯỚC NGẦM", "khoảng 4,5 km · 6 phút", (248, 80, 80), tsize=22, ssize=18),
    "r500": pill("BÁN KÍNH khoảng 500 m", None, (20, 20, 20), fg=GOLD, tsize=22),
}

def vignette(arr, strength=0.45):
    h, w = arr.shape[:2]
    yy, xx = np.ogrid[:h, :w]
    cy, cx = h / 2, w / 2
    r = np.sqrt(((xx - cx) / (w * 0.72)) ** 2 + ((yy - cy) / (h * 0.72)) ** 2)
    v = np.clip(1 - strength * np.clip(r - 0.45, 0, 1) ** 1.4, 0, 1)
    out = arr.astype(np.float32) * v[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


def frame(t):
    cam = cam_at(t)
    base = pick_base(cam)
    arr = np.asarray(base)
    # smash zoom blur 1.20–2.05
    zb = 0.0
    if 1.18 <= t <= 2.10:
        # peak around 1.55
        u = (t - 1.18) / (2.10 - 1.18)
        zb = 0.085 * math.sin(math.pi * u)
    if zb > 0:
        arr = zoom_blur(arr, zb, steps=8)
    arr = vignette(arr, 0.40)
    canvas = Image.fromarray(arr).convert("RGBA")

    def P(latlon_list):
        return [to_px(p[0], p[1], cam) for p in latlon_list]

    # --- lot ---
    f_lot = smoother(prog(t, 2.15, 0.85))
    if f_lot > 0:
        pts = P(HH2)
        # reveal perimeter then fill
        fill_a = int(70 * f_lot)
        draw_poly_fill(canvas, pts, GOLD2, WHITE, 5, fill_a, out_a=int(255 * min(1, f_lot * 1.2)), glow=7)

    # --- 500 m ring from tower A ---
    f_ring = smoother(prog(t, 3.15, 0.70))
    if f_ring > 0:
        rp = ring_pts(TOW["A"], 500 * f_ring if f_ring < 1 else 500, n=160)
        draw_dash_line(canvas, P(rp), GOLD, 3, dash=16, gap=10, alpha=int(220 * f_ring), glow=5)

    # --- Vành đai 3 ---
    f_vd = smoother(prog(t, 4.00, 1.25))
    if f_vd > 0:
        for ln in VD3:
            pts = P(ln)
            draw_glow_line(canvas, partial_poly(pts, f_vd), YELLOW, 11, 255, glow=12)
        if f_vd > 0.55:
            midseg = [p for p in VD3_MAIN if 105.854 <= p[1] <= 105.866]
            if len(midseg) >= 2:
                a = int(255 * smoother(prog(t, 4.70, 0.30)))
                if a > 10:
                    text_on_path(canvas, "VÀNH ĐAI 3", P(midseg), YELLOW, size=30, offset=-26)

    # --- lake ---
    f_lk = smoother(prog(t, 5.40, 0.90))
    if f_lk > 0:
        pts = P(LAKE + [LAKE[0]])
        draw_poly_fill(canvas, pts, TEAL_F, CYAN, 4, int(90 * f_lk), out_a=int(255 * f_lk), glow=8)

    # --- Tam Trinh ---
    f_tm = smoother(prog(t, 6.70, 1.10))
    if f_tm > 0:
        for ln in TAM:
            pts = P(ln)
            draw_glow_line(canvas, partial_poly(pts, f_tm), LIME, 9, 255, glow=10)
        # pill carries the name — path text clips at the frame edge

    # --- pins & pills (screen-stable size) ---
    # project pin at B
    f_pin = back_out(prog(t, 2.45, 0.40))
    if f_pin > 0:
        xy = to_px(*TOW["B"], cam)
        sp = PIN if abs(f_pin - 1) < 0.01 else project_pin(scale=0.15 + 0.85 * f_pin)
        paste_center(canvas, sp, (xy[0], xy[1] - 10), "pin")

    # A B C letter pins
    for i, k in enumerate("ABC"):
        fp = back_out(prog(t, 8.20 + i * 0.18, 0.32))
        if fp > 0:
            xy = to_px(*TOW[k], cam)
            sp = LP[k] if abs(fp - 1) < 0.01 else letter_pin(k, scale=0.2 + 0.8 * fp)
            # offset so they don't cover project pin too much — A right, C left, B slightly down
            off = {"A": (36, 46), "B": (0, 58), "C": (-36, 46)}[k]
            paste_center(canvas, sp, (xy[0] + off[0], xy[1] + off[1]), "center")

    def put_pill(key, latlon, t0, dx, dy, leader=True, col=WHITE):
        a = smoother(prog(t, t0, 0.30))
        if a <= 0:
            return
        xy = to_px(*latlon, cam)
        sp = PILLS[key]
        if a < 1:
            sp = sp.resize((max(1, int(sp.width * (0.7 + 0.3 * a))),
                            max(1, int(sp.height * (0.7 + 0.3 * a)))), Image.Resampling.LANCZOS)
        tx, ty = xy[0] + dx, xy[1] + dy
        # keep on screen (safe area)
        bw, bh = sp.size
        tx = min(max(tx, bw / 2 + 20), W - bw / 2 - 20)
        ty = min(max(ty, bh / 2 + 130), H - bh / 2 - 210)
        if leader:
            lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            d.line([xy, (tx, ty)], fill=col + (int(200 * a),), width=2)
            canvas.alpha_composite(lay)
        if a < 1:
            # fade
            sp = sp.copy()
            sp.putalpha(sp.split()[-1].point(lambda v: int(v * a)))
        paste_center(canvas, sp, (tx, ty), "center")

    if f_ring > 0.7 and t < 5.15:
        put_pill("r500", TOW["A"], 3.55, 200, 210, leader=False, col=GOLD)
    put_pill("vd3", (20.96425, 105.8590), 5.05, -80, -150, col=YELLOW)
    put_pill("lake", S.C_LAKE[1], 6.05, -220, 70, col=CYAN) if t < 8.7 else None
    put_pill("tam", (20.9655, 105.8688), 7.50, -40, -120, col=LIME)
    put_pill("pv", S.PV, 8.70, 80, 220, col=ORANGE)
    put_pill("ql", S.QLP, 9.00, 30, -200, col=(152, 80, 240))
    put_pill("nn", S.NN, 9.30, 40, 40, col=(248, 80, 80))

    # opening typography
    ft = smoother(prog(t, 0.15, 0.45)) * (1 - smoother(prog(t, 1.15, 0.35)))
    if ft > 0.02:
        sc = 0.92 + 0.08 * ft
        tb = title_block("YÊN SỞ · HÀ NỘI", "GAMUDA CENTRAL PARK  ·  HH2", scale=sc, alpha=int(255 * ft))
        paste_center(canvas, tb, (W / 2, 280), "center")

    return canvas.convert("RGB")


def render_preview(times, tag="prev"):
    for t in times:
        im = frame(t)
        p = WORK / f"{tag}_{t:.2f}.png"
        im.save(p)
        print("wrote", p)


def _save_frame(i):
    t = i / FPS
    im = frame(t)
    dest = WORK / "frames" / f"f_{i:04d}.jpg"
    im.save(dest, quality=92, subsampling=0)
    return i

def render_all(workers=None):
    import multiprocessing as mp
    out_dir = WORK / "frames"
    out_dir.mkdir(exist_ok=True)
    # drop leftover pngs from earlier attempts
    for p in out_dir.glob("f_*.png"):
        p.unlink()
    workers = workers or max(1, (os.cpu_count() or 4) - 0)
    print(f"rendering {NFR} frames with {workers} workers…")
    ctx = mp.get_context("fork")
    with ctx.Pool(workers) as pool:
        done = 0
        for i in pool.imap(_save_frame, range(NFR), chunksize=4):
            done += 1
            if done % 30 == 0 or done == NFR:
                print(f"  frame {done}/{NFR}")
    print("frames done")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "all":
        render_all()
    else:
        times = [float(x) for x in sys.argv[1:]] or [0.6, 1.6, 2.8, 4.6, 6.2, 8.0, 10.0]
        render_preview(times)
