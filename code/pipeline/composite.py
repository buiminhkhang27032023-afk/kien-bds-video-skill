#!/usr/bin/env python3
"""Overlay map panel + graphic cards + subs on base. Footage always visible."""

import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import subprocess, json
from pathlib import Path
from PIL import Image

BASE = Path((str(WORK_DIR) + "/base.mp4"))
GFX = Path(str(WORK_DIR / 'gfx'))
CLIPS = Path(str(WORK_DIR / 'clips'))
MAP_SRC = Path((str(WORK_DIR / 'clips') + "/MAP.mp4"))
OUT_DIR = Path(str(WORK_DIR))
SUBS = OUT_DIR / "subs.ass"
MAP_PANEL = OUT_DIR / "map_panel.mov"

DUR = 83.5
MAP_IN, MAP_OUT = 3.70, 11.94
MAP_DUR = round(MAP_OUT - MAP_IN, 3)  # 8.24

# graphic cards: in/out already at sentence/clause pauses
# (path, t0, t1)
CARDS = [
    ("title.png",    0.00,  3.46),
    ("shop.png",    18.70, 26.54),
    ("price.png",   27.00, 34.02),
    ("amenity.png", 34.44, 47.88),
    ("c4400.png",   47.98, 52.03),
    ("invest.png",  52.63, 66.73),
    ("compare.png", 66.87, 77.78),
    ("cta.png",     77.82, 83.50),
]

def run(cmd):
    print("+", " ".join(str(x) for x in cmd)[:240])
    subprocess.check_call(cmd)

def build_map_panel():
    """8.24s rounded map with gold frame + caption, rgba qtrle."""
    # pad animation, scale, mask, frame, caption
    # output size 1088x1072 to include shadow? We'll overlay pieces in main.
    # Here: 1016x1000 rgba with frame + caption baked.
    fc = (
        f"[0:v]tpad=stop_mode=clone:stop_duration=2.80,trim=0:{MAP_DUR},setpts=PTS-STARTPTS,"
        "scale=1016:1000,format=rgba,setsar=1[map];"
        "[1:v]format=gray,scale=1016:1000[msk];"
        "[map][msk]alphamerge[ma];"
        "[2:v]format=rgba,scale=1016:1000[fr];"
        "[ma][fr]overlay=0:0[mf];"
        "[3:v]format=rgba[cap];"
        "[mf][cap]overlay=(W-w)/2:H-h-20,"
        f"fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st={MAP_DUR-0.25:.3f}:d=0.25:alpha=1[out]"
    )
    run([
        "ffmpeg", "-y",
        "-i", str(MAP_SRC),
        "-i", str(GFX / "map_mask.png"),
        "-i", str(GFX / "map_frame.png"),
        "-i", str(GFX / "map_caption.png"),
        "-filter_complex", fc, "-map", "[out]",
        "-c:v", "qtrle", "-an", "-t", f"{MAP_DUR}",
        str(MAP_PANEL),
        "-hide_banner", "-loglevel", "error",
    ])
    print("map_panel ready")

def composite():
    # inputs:
    # 0 base
    # 1 map_panel (itsoffset MAP_IN)
    # 2 map_shadow
    # 3.. cards
    inputs = ["-i", str(BASE),
              "-itsoffset", f"{MAP_IN}", "-i", str(MAP_PANEL),
              "-loop", "1", "-t", str(DUR), "-i", str(GFX / "map_shadow.png")]
    card_idx = []
    for name, t0, t1 in CARDS:
        inputs += ["-loop", "1", "-t", str(DUR), "-i", str(GFX / name)]
        card_idx.append((3 + len(card_idx), name, t0, t1))

    fade = 0.20
    parts = []
    # shadow under map, fade with map
    parts.append(
        f"[2:v]format=rgba,fade=t=in:st={MAP_IN}:d=0.25:alpha=1,fade=t=out:st={MAP_OUT-0.25:.3f}:d=0.25:alpha=1[sh]"
    )
    parts.append("[1:v]format=rgba,setsar=1[mp]")
    # cards
    for idx, name, t0, t1 in card_idx:
        tag = f"c{idx}"
        parts.append(
            f"[{idx}:v]format=rgba,fade=t=in:st={t0}:d={fade}:alpha=1,"
            f"fade=t=out:st={t1-fade:.3f}:d={fade}:alpha=1[{tag}]"
        )

    # overlay chain
    cur = "[0:v]"
    # shadow at x=-4,y=6 (shadow pad 36, map at 32,36 → shadow x=32-36=-4)
    nxt = "[s1]"
    parts.append(f"{cur}[sh]overlay=-4:6:enable='between(t,{MAP_IN},{MAP_OUT})'{nxt}")
    cur = nxt
    nxt = "[s2]"
    # map 1016x1000 at (32, 36)  — shadow was 1088x1072 with pad 36, so map on shadow at 36,36 relative → screen 32,36
    parts.append(f"{cur}[mp]overlay=32:36:enable='between(t,{MAP_IN},{MAP_OUT})'{nxt}")
    cur = nxt

    for i, (idx, name, t0, t1) in enumerate(card_idx):
        im = Image.open(GFX / name)
        x = (1080 - im.size[0]) // 2
        y = 36 if name == "compare.png" else 50
        tag_in = f"c{idx}"
        tag_out = f"[o{i}]" if i < len(card_idx) - 1 else "[vout]"
        parts.append(f"{cur}[{tag_in}]overlay={x}:{y}:enable='between(t,{t0},{t1})'{tag_out}")
        cur = tag_out

    # burn subs last
    parts.append(f"[vout]ass={SUBS}:fontsdir={str(FONT_DIR)}[v]")

    fc = ";".join(parts)
    outp = OUT_DIR / "cut_ov.mp4"
    cmd = [
        "ffmpeg", "-y", *inputs,
        "-filter_complex", fc,
        "-map", "[v]", "-map", "0:a",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        "-t", str(DUR),
        "-movflags", "+faststart", str(outp),
        "-hide_banner", "-loglevel", "error",
    ]
    run(cmd)
    print("wrote", outp)

if __name__ == "__main__":
    build_map_panel()
    composite()
