#!/usr/bin/env python3
"""5.5s NQS-style map: Phố Hiến / Happy Home. 1080x1920 30fps."""

import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import math, os, json, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import cv2

WORK = Path(str(WORK_DIR))
TILE_DIR = WORK / "tiles"
TILE_DIR.mkdir(exist_ok=True)
OUT_DIR = WORK / "map_frames"
OUT_DIR.mkdir(exist_ok=True)
W, H, FPS = 1080, 1920, 30
DUR = 5.50
NFR = int(round(DUR * FPS))
SITE = (20.6766, 106.0896)  # iPhone GPS of this clip, acc ~192 m
FD = "/usr/share/fonts/truetype/sand-box/google/Be Vietnam Pro/"
def font(weight, size):
    return ImageFont.truetype(FD + f"BeVietnamPro-{weight}.ttf", size)

GOLD = (248, 220, 72)
GOLD2 = (248, 200, 88)
CREAM = (245, 236, 214)
WHITE = (255, 255, 255)
YELLOW = (248, 248, 16)

def wpx(lat, lon, z):
    n = 256 * (2 ** z)
    x = (lon + 180.0) / 360.0 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y

def merc_scale(lat, z):
    return 156543.03 * math.cos(math.radians(lat)) / (2 ** z)

def tile_img(z, x, y):
    fn = TILE_DIR / f"esri_{z}_{x}_{y}.jpg"
    if not fn.exists() or fn.stat().st_size < 1000:
        url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
        req = urllib.request.Request(url, headers={"User-Agent": "GrokBotMap/1.0"})
        data = urllib.request.urlopen(req, timeout=30).read()
        fn.write_bytes(data)
    return Image.open(fn).convert("RGB")

def build_mosaic(z, lat0, lon0, lat1, lon1):
    x0, y1 = wpx(lat0, lon0, z)
    x1, y0 = wpx(lat1, lon1, z)
    tx0, ty0 = int(x0 // 256), int(y0 // 256)
    tx1, ty1 = int(x1 // 256), int(y1 // 256)
    cache = WORK / f"mosaic_z{z}_{tx0}_{ty0}_{tx1}_{ty1}.jpg"
    meta = WORK / f"mosaic_z{z}_{tx0}_{ty0}_{tx1}_{ty1}.json"
    if cache.exists() and meta.exists():
        m = json.loads(meta.read_text())
        return Image.open(cache).convert("RGB"), m["ox"], m["oy"], z
    print(f"build mosaic z{z} {tx0}:{tx1} x {ty0}:{ty1}")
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

MOS15, OX15, OY15, _ = build_mosaic(15, 20.620, 106.020, 20.740, 106.160)
MOS17, OX17, OY17, _ = build_mosaic(17, 20.660, 106.070, 20.695, 106.115)
print("mosaics", MOS15.size, MOS17.size)

def grade(im, dark=0.5):
    im = ImageEnhance.Color(im).enhance(0.72 - 0.28 * dark)
    im = ImageEnhance.Brightness(im).enhance(0.80 - 0.28 * dark)
    im = ImageEnhance.Contrast(im).enhance(1.08 + 0.10 * dark)
    a = np.asarray(im).astype(np.float32)
    a[..., 2] *= 0.90
    a[..., 1] *= 0.97
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

g15p, g17p = WORK / "g15.jpg", WORK / "g17.jpg"
if g15p.exists() and g17p.exists():
    G15, G17 = Image.open(g15p).convert("RGB"), Image.open(g17p).convert("RGB")
else:
    G15, G17 = grade(MOS15, 0.35), grade(MOS17, 0.70)
    G15.save(g15p, quality=92); G17.save(g17p, quality=92)

def crop_from(mos, ox, oy, z, lat, lon, mpp, out_w, out_h):
    mpp_z = merc_scale(lat, z)
    k = mpp / mpp_z
    cx, cy = wpx(lat, lon, z)
    mx, my = cx - ox, cy - oy
    hw, hh = out_w * k / 2, out_h * k / 2
    box = [mx - hw, my - hh, mx + hw, my + hh]
    pad_l = max(0, int(math.ceil(0 - box[0])))
    pad_t = max(0, int(math.ceil(0 - box[1])))
    pad_r = max(0, int(math.ceil(box[2] - mos.width)))
    pad_b = max(0, int(math.ceil(box[3] - mos.height)))
    src = mos
    if pad_l or pad_t or pad_r or pad_b:
        src = Image.new("RGB", (mos.width + pad_l + pad_r, mos.height + pad_t + pad_b), (10, 12, 12))
        src.paste(mos, (pad_l, pad_t))
        box = [box[0] + pad_l, box[1] + pad_t, box[2] + pad_l, box[3] + pad_t]
    box = (max(0, box[0]), max(0, box[1]), min(src.width, box[2]), min(src.height, box[3]))
    return src.resize((out_w, out_h), Image.Resampling.BILINEAR, box=box)

def clamp(x, a=0, b=1):
    return a if x < a else b if x > b else x
def smoother(x):
    x = clamp(x)
    return x * x * x * (x * (x * 6 - 15) + 10)
def expo_io(x):
    x = clamp(x)
    if x == 0: return 0
    if x == 1: return 1
    if x < 0.5: return 0.5 * (2 ** (20 * x - 10))
    return 1 - 0.5 * (2 ** (-20 * x + 10))
def back_out(x):
    x = clamp(x)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

# t, lat, lon, mpp
CAMK = [
    (0.00, 20.6860, 106.0780, 5.20),
    (1.15, 20.6820, 106.0830, 3.20),
    (2.15, 20.6766, 106.0896, 1.15),
    (5.50, 20.6766, 106.0896, 1.05),
]

def cam_at(t):
    for (t0, a0, o0, m0), (t1, a1, o1, m1) in zip(CAMK, CAMK[1:]):
        if t <= t1 or t1 == CAMK[-1][0]:
            u = (t - t0) / (t1 - t0) if t1 != t0 else 1
            e = expo_io(u) if (1.15 <= t0 <= 1.25 or t1 <= 2.25) else smoother(u)
            lat = a0 + (a1 - a0) * e
            lon = o0 + (o1 - o0) * e
            mpp = math.exp(math.log(m0) + (math.log(m1) - math.log(m0)) * e)
            return lat, lon, mpp
    return CAMK[-1][1], CAMK[-1][2], CAMK[-1][3]

def to_px(lat, lon, cam):
    clat, clon, mpp = cam
    x0, y0 = wpx(clat, clon, 17)
    x, y = wpx(lat, lon, 17)
    mpp17 = merc_scale(clat, 17)
    return W / 2 + (x - x0) * mpp17 / mpp, H / 2 + (y - y0) * mpp17 / mpp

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
    if mpp < 2.2:
        mos, ox, oy, z = G17, OX17, OY17, 17
    else:
        mos, ox, oy, z = G15, OX15, OY15, 15
    return crop_from(mos, ox, oy, z, lat, lon, mpp, W, H)

def vignette(arr, strength=0.42):
    h, w = arr.shape[:2]
    yy, xx = np.ogrid[:h, :w]
    r = np.sqrt(((xx - w / 2) / (w * 0.72)) ** 2 + ((yy - h / 2) / (h * 0.72)) ** 2)
    v = np.clip(1 - strength * np.clip(r - 0.45, 0, 1) ** 1.4, 0, 1)
    return np.clip(arr.astype(np.float32) * v[..., None], 0, 255).astype(np.uint8)

def ring_pts(center, radius_m, n=160):
    lat, lon = center
    pts = []
    for i in range(n + 1):
        ang = 2 * math.pi * i / n
        d = radius_m / 6371000
        lat1, lon1 = math.radians(lat), math.radians(lon)
        lat2 = math.asin(math.sin(lat1) * math.cos(d) + math.cos(lat1) * math.sin(d) * math.cos(ang))
        lon2 = lon1 + math.atan2(math.sin(ang) * math.sin(d) * math.cos(lat1),
                                 math.cos(d) - math.sin(lat1) * math.sin(lat2))
        pts.append((math.degrees(lat2), math.degrees(lon2)))
    return pts

def draw_lines_batch(canvas, list_of_pts, color, width, alpha=255, glow=10):
    segs = [pts for pts in list_of_pts if pts and len(pts) >= 2]
    if not segs: return
    xs, ys = [], []
    for pts in segs:
        for x, y in pts:
            xs.append(x); ys.append(y)
    pad = int(width + glow * 4 + 8)
    x0 = max(0, int(min(xs)) - pad); y0 = max(0, int(min(ys)) - pad)
    x1 = min(canvas.size[0], int(max(xs)) + pad); y1 = min(canvas.size[1], int(max(ys)) + pad)
    if x1 <= x0 or y1 <= y0: return
    bw, bh = x1 - x0, y1 - y0
    if glow > 0:
        g = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        gc = color + (min(255, int(alpha * 0.7)),)
        for pts in segs:
            ip = [(int(x - x0), int(y - y0)) for x, y in pts]
            gd.line(ip, fill=gc, width=int(width + glow * 2), joint="curve")
        ga = np.asarray(g)
        k = max(3, int(glow) * 2 + 1)
        if k % 2 == 0: k += 1
        ga = cv2.GaussianBlur(ga, (k, k), glow * 0.85)
        canvas.alpha_composite(Image.fromarray(ga), (x0, y0))
    lay = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    r = max(1, int(width / 2)); fill = color + (alpha,)
    for pts in segs:
        ip = [(int(x - x0), int(y - y0)) for x, y in pts]
        d.line(ip, fill=fill, width=int(width), joint="curve")
    canvas.alpha_composite(lay, (x0, y0))

def draw_dash_line(canvas, pts, color, width, dash=18, gap=11, alpha=255, glow=6):
    if len(pts) < 2: return
    segs, on, acc, buf = [], True, 0, [pts[0]]
    for a, b in zip(pts, pts[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1]); t = 0
        while t < seg:
            remain = (dash if on else gap) - acc
            step = min(remain, seg - t)
            x = a[0] + (b[0] - a[0]) * (t + step) / seg
            y = a[1] + (b[1] - a[1]) * (t + step) / seg
            if on: buf.append((x, y))
            t += step; acc += step
            if acc >= (dash if on else gap) - 1e-6:
                if on and len(buf) >= 2: segs.append(buf)
                buf = [(x, y)]; acc = 0; on = not on
    if on and len(buf) >= 2: segs.append(buf)
    draw_lines_batch(canvas, segs, color, width, alpha, glow)

def project_pin(scale=1.0):
    tw, th = 300, 126
    card = Image.new("RGBA", (tw, th + 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([12, 14, tw - 4, th + 8], radius=22, fill=(0, 0, 0, 140))
    card.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d.rounded_rectangle([8, 6, tw - 8, th - 2], radius=20, fill=(42, 32, 18, 245), outline=GOLD + (255,), width=4)
    f1, f2 = font("Medium", 16), font("ExtraBold", 22)
    t1, t2 = "HAPPY HOME", "PHỐ HIẾN"
    b1, b2 = f1.getbbox(t1), f2.getbbox(t2)
    d.text(((tw - (b1[2] - b1[0])) / 2 - b1[0], 22 - b1[1]), t1, font=f1, fill=GOLD2 + (255,))
    d.text(((tw - (b2[2] - b2[0])) / 2 - b2[0], 48 - b2[1]), t2, font=f2, fill=CREAM + (255,))
    cx, cy, r = tw // 2, th + 14, 13
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD + (255,))
    d.polygon([(cx - r + 2, cy + 2), (cx + r - 2, cy + 2), (cx, cy + 28)], fill=GOLD + (255,))
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(40, 30, 16, 255))
    if scale != 1.0:
        card = card.resize((max(1, int(card.width * scale)), max(1, int(card.height * scale))), Image.Resampling.LANCZOS)
    return card

def pill(text, sub=None, bg=(20, 20, 20), fg=GOLD, tsize=24, ssize=18):
    ft = font("ExtraBold", tsize)
    fs = font("Medium", ssize) if sub else None
    pad_x, pad_y = 16, 10
    bb = ft.getbbox(text)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    if sub:
        sb = fs.getbbox(sub)
        tw, th = max(tw, sb[2] - sb[0]), th + 6 + (sb[3] - sb[1])
    img = Image.new("RGBA", (tw + 2 * pad_x, th + 2 * pad_y), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, img.width - 1, img.height - 1], radius=12, fill=bg + (235,))
    d.text((pad_x - bb[0], pad_y - bb[1]), text, font=ft, fill=fg + (255,))
    if sub:
        d.text((pad_x - sb[0], pad_y + (bb[3] - bb[1]) + 6 - sb[1]), sub, font=fs, fill=fg + (230,))
    shad = Image.new("RGBA", (img.width + 16, img.height + 16), (0, 0, 0, 0))
    s2 = Image.new("RGBA", img.size, (0, 0, 0, 160))
    s2.putalpha(img.split()[-1].point(lambda v: int(v * 0.55)))
    s2 = s2.filter(ImageFilter.GaussianBlur(4))
    shad.paste(s2, (8, 8), s2)
    shad.alpha_composite(img, (4, 3))
    return shad

def paste_center(canvas, sprite, xy, anchor="center"):
    x, y = xy
    w, h = sprite.size
    if anchor == "pin":
        px, py = int(x - w / 2), int(y - h + 8)
    else:
        px, py = int(x - w / 2), int(y - h / 2)
    canvas.alpha_composite(sprite, (px, py))

PIN = project_pin()
P_RING = pill("BÁN KÍNH khoảng 1 km", None, (20, 20, 20), GOLD, 22)
P_HN = pill("HÀ NỘI", "khoảng 30 phút", YELLOW, (20, 20, 10), 24, 18)

def frame(t):
    cam = cam_at(t)
    arr = np.asarray(pick_base(cam))
    if 1.15 <= t <= 2.25:
        u = (t - 1.15) / (2.25 - 1.15)
        zb = 0.08 * math.sin(math.pi * u)
        if zb > 0:
            arr = zoom_blur(arr, zb, steps=7)
    arr = vignette(arr, 0.40)
    canvas = Image.fromarray(arr).convert("RGBA")
    # 1 km ring
    fr = smoother((t - 2.35) / 0.70)
    if fr > 0:
        rp = ring_pts(SITE, 1000 * (fr if fr < 1 else 1), n=160)
        pts = [to_px(p[0], p[1], cam) for p in rp]
        draw_dash_line(canvas, pts, GOLD, 3, dash=16, gap=10, alpha=int(220 * fr), glow=5)
        if fr > 0.7:
            paste_center(canvas, P_RING, (W * 0.72, H * 0.72), "center")
    # pin
    fp = back_out((t - 2.55) / 0.40)
    if fp > 0:
        xy = to_px(*SITE, cam)
        sp = PIN if abs(fp - 1) < 0.01 else project_pin(scale=0.15 + 0.85 * fp)
        paste_center(canvas, sp, (xy[0], xy[1] - 8), "pin")
    # Hà Nội direction pill (NW) — label only, no fake route
    if t >= 0.35 and t < 2.15:
        a = smoother((t - 0.35) / 0.35) * (1 - smoother((t - 1.85) / 0.30))
        if a > 0.02:
            sp = P_HN.copy()
            if a < 1:
                sp.putalpha(sp.split()[-1].point(lambda v: int(v * a)))
            paste_center(canvas, sp, (W * 0.50, 280), "center")
    # opening title
    ft = smoother((t - 0.10) / 0.40) * (1 - smoother((t - 1.20) / 0.35))
    if ft > 0.02:
        f1, f2 = font("ExtraBold", 64), font("Medium", 28)
        t1, t2 = "PHỐ HIẾN · HƯNG YÊN", "HAPPY HOME  ·  Vinhomes"
        b1, b2 = f1.getbbox(t1), f2.getbbox(t2)
        im = Image.new("RGBA", (max(b1[2] - b1[0], b2[2] - b2[0]) + 16, (b1[3] - b1[1]) + 20 + (b2[3] - b2[1])), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text(((-b1[0]) + 2, -b1[1] + 2), t1, font=f1, fill=(0, 0, 0, 200))
        d.text(((-b1[0]), -b1[1]), t1, font=f1, fill=WHITE + (int(255 * ft),))
        d.text(((im.width - (b2[2] - b2[0])) / 2 - b2[0], (b1[3] - b1[1]) + 14 - b2[1]), t2, font=f2, fill=GOLD2 + (int(255 * ft),))
        paste_center(canvas, im, (W / 2, 280), "center")
    return canvas.convert("RGB")

def main():
    for i in range(NFR):
        t = i / FPS
        frame(t).save(OUT_DIR / f"m_{i:04d}.jpg", quality=92)
        if i % 30 == 0:
            print(f"  map frame {i}/{NFR}")
    print("map frames done", NFR)

if __name__ == "__main__":
    main()
