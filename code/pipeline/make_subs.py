#!/usr/bin/env python3
"""Professional Phudu Black ASS subs, word-synced, phrase chunks, pop-in."""

import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import json
from pathlib import Path

TL = json.loads(Path((str(WORK_DIR) + "/timeline.json")).read_text())
CLIPS = TL["clips"]

def src_to_out(src):
    for c in CLIPS:
        if c["in"] - 0.05 <= src <= c["out"] + 0.05:
            return c["out_start"] + (src - c["in"])
    # try nearest clip
    best = None
    for c in CLIPS:
        if src < c["in"] and (best is None or c["in"] < best["in"]):
            # before this clip — skip
            continue
        if c["in"] <= src:
            best = c
    if best and src <= best["out"] + 0.2:
        return best["out_start"] + (src - best["in"])
    return None

# source-time chunks: (src_start, src_end, line1, line2 or None)
# {Y}...{/Y} = yellow keyword, slightly larger
# ALL CAPS applied at render. Keep original casing here, upper later.
CHUNKS = [
    # A sentence 1
    (1.46, 3.70, "rất nhiều toà đã {Y}xây thô{/Y}", "xong rồi"),
    (3.78, 4.34, "các anh chị em ạ", None),
    # A sentence 2
    (4.58, 8.12, "đang đứng ở", "{Y}Vinhomes Phố Hiến{/Y}"),
    (8.24, 10.38, "một trong những", "{Y}nhà ở xã hội{/Y}"),
    (10.60, 11.62, "rất gần {Y}Hà Nội{/Y}", None),
    (11.72, 12.82, "cách khoảng {Y}30 phút{/Y} thôi", None),
    # B
    (13.60, 16.50, "trên {Y}đường cao tốc{/Y}", None),
    (17.18, 18.02, "con đường rất là đẹp", None),
    (18.48, 20.30, "con đường gần {Y}80 mét{/Y}", None),
    # C shophouse
    (26.40, 27.36, "4.000 toà kèm theo", None),
    (27.54, 32.46, "là hơn {Y}300 căn shophouse{/Y}", None),
    (32.46, 34.20, "ở phía dưới để làm dịch vụ", None),
    # C 8 tỷ
    (34.66, 37.62, "nên anh chị nào mà có tiền", "nhiều một tí"),
    (37.90, 39.32, "khoảng {Y}8 tỷ{/Y} trở lên", None),
    (39.90, 41.68, "thì làm một căn ở đây", "thì quá hợp lý luôn"),
    # C amenities
    (42.10, 44.60, "vì quanh khu này", "tiện ích chắc chắn"),
    (44.60, 47.40, "sau này có {Y}Học viện Cảnh sát{/Y}", "và {Y}Học viện An ninh{/Y}"),
    (47.40, 50.34, "xây lên thì rất sầm uất", "và nhộn nhịp"),
    (51.34, 53.46, "anh chị cứ biết", "xung quanh {Y}khu đại học{/Y}"),
    (53.46, 55.56, "thì có bao giờ chậm đâu", None),
    # E 4400
    (56.35, 58.28, "mà đây còn có {Y}4.400 căn{/Y}", None),
    (58.28, 60.40, "nghĩa là cần 20.000 khu dân", "{Y}nhà ở xã hội{/Y}"),
    # E liền kề
    (61.00, 64.90, "dù là trong căn {Y}liền kề{/Y}", None),
    (65.52, 68.58, "sẽ là nơi cung cấp dịch vụ", "và cho thuê"),
    (69.04, 70.56, "cũng như làm tiện ích cà phê", None),
    (70.56, 73.66, "đủ các thứ rất hợp lý", "cho anh chị nào"),
    (73.66, 75.10, "có nhu cầu {Y}đầu tư{/Y}", None),
    # F compare
    (76.20, 77.86, "với tầm hơn {Y}8 tỷ{/Y}", "thì chỉ mua được"),
    (77.86, 79.26, "{Y}2 phòng ngủ{/Y} tại Hà Nội thôi", None),
    (79.26, 81.10, "nhưng đây sẽ mua căn {Y}75 m²{/Y}", None),
    (81.10, 82.14, "mặt tiền ngang {Y}5 m{/Y}", None),
    (82.14, 84.32, "xây thô {Y}4 tầng{/Y}", "hoàn thiện mặt ngoài"),
    (84.84, 86.28, "lại còn chất lượng {Y}Vinhomes{/Y}", None),
    (86.28, 87.16, "vận hành bởi {Y}Vinhomes{/Y}", None),
    # G CTA
    (87.70, 89.24, "anh chị em đang nhu cầu", None),
    (89.86, 91.18, "thì cứ {Y}inbox em Cường{/Y}", None),
    (91.18, 93.30, "sẽ gửi thông tin {Y}bảng giá{/Y}", "để mình có thể tham khảo nhé"),
]

def ass_time(t):
    if t < 0:
        t = 0
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def to_upper_keep_tags(s):
    # upper outside tags; ² stays
    out = []
    i = 0
    while i < len(s):
        if s.startswith("{Y}", i):
            end = s.find("{/Y}", i)
            inner = s[i+3:end]
            out.append("{Y}" + inner.upper() + "{/Y}")
            i = end + 4
        else:
            nxt = s.find("{Y}", i)
            if nxt == -1:
                out.append(s[i:].upper())
                break
            out.append(s[i:nxt].upper())
            i = nxt
    return "".join(out)

YEL = r"{\c&H14E0FF&\fs72}"
WHT = r"{\c&H00FFFFFF&\fs64}"
POP = r"{\fscx78\fscy78\t(0,120,\fscx100\fscy100)}"

def stylize(line):
    line = to_upper_keep_tags(line)
    line = line.replace("{Y}", YEL).replace("{/Y}", WHT)
    return line

header = f"""[Script Info]
Title: happyhome_phohien_v2
ScriptType: v4.00+
WrapStyle: 2
ScaledBorderAndShadow: yes
PlayResX: 1080
PlayResY: 1920
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,PhuduBK,64,&H00FFFFFF,&H000000FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,3.6,2.4,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

events = []
mapped = []
for src_a, src_b, l1, l2 in CHUNKS:
    ta, tb = src_to_out(src_a), src_to_out(src_b)
    if ta is None or tb is None:
        print(f"WARN unmapped {src_a}-{src_b} {l1}")
        continue
    if tb <= ta:
        tb = ta + 0.25
    # slightly hold last frame of chunk to next if gap tiny? keep exact word times
    text = stylize(l1)
    if l2:
        text = text + r"\N" + stylize(l2)
    # pos at 68% height
    line = f"Dialogue: 0,{ass_time(ta)},{ass_time(tb)},Default,,0,0,0,,{POP}\\pos(540,1306)" + text
    events.append(line)
    mapped.append({
        "src": [src_a, src_b], "out": [round(ta, 3), round(tb, 3)],
        "text": (l1 + (" / " + l2 if l2 else "")),
    })

ass_path = Path((str(WORK_DIR) + "/subs.ass"))
ass_path.write_text(header + "\n".join(events) + "\n")
Path((str(WORK_DIR) + "/subs_map.json")).write_text(
    json.dumps(mapped, ensure_ascii=False, indent=2)
)
print("wrote", ass_path, "n=", len(events))
for m in mapped:
    print(f"  {m['out'][0]:6.2f}-{m['out'][1]:6.2f}  {m['text']}")
