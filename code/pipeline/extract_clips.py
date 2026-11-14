#!/usr/bin/env python3
"""Extract portrait clips + denoised audio, then xfade-concat."""

import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import json, subprocess, os
from pathlib import Path

SRC = str(SRC_DIR / 'source.mov')
VOX = (str(WORK_DIR) + "/voice_df_fx.wav")
OUT = Path(str(WORK_DIR / 'clips'))
OUT.mkdir(parents=True, exist_ok=True)
XFADE = 0.10

# Cuts ONLY at pauses after sentence/clause ends. Times are SOURCE seconds.
CLIPS = [
    {"id": "A", "in": 0.88, "out": 12.92, "role": "hook+location",
     "text_end": "…xây thô xong rồi, các anh chị em ạ. / đang đứng ở Vinhomes Phố Hiến… 30 phút thôi.",
     "why": "Ends in pause 12.95–13.60 after 'thôi.' Sentence 2 complete. No cut between sentence 1 and 2."},
    {"id": "B", "in": 13.52, "out": 20.40, "role": "road",
     "text_end": "Trên đường cao tốc… con đường gần 80 mét.",
     "why": "Starts at onset 13.60 in the same pause after 'thôi.' Ends 20.40 in pause 20.35–21.30 after '80 mét' (clause end) before the 4.000/5.000 stumble."},
    {"id": "C", "in": 26.36, "out": 55.70, "role": "shophouse+price+amenities",
     "text_end": "4.000 toà kèm theo hơn 300 căn shophouse… Nên là… khoảng 8 tỷ trở lên… quá hợp lý luôn. Vì quanh khu này… Học viện Cảnh sát / An ninh… khu đại học… chậm đâu.",
     "why": "Starts 26.36 after 'ạ.' (end of stumble) in pause 25.9–26.36, new sentence. Continuous through 3 sentences so we never start a clip on 'Vì'. Ends 55.70 after 'đâu' in pause 55.80–56.30."},
    {"id": "E", "in": 56.30, "out": 75.30, "role": "4400+lienkẹ-invest",
     "text_end": "Mà đây còn có 4.400 căn… nhà ở xã hội. Dù là trong căn liền kề… nhu cầu đầu tư.",
     "why": "Starts 56.30 in pause after 'đâu', sentence start 'Mà đây còn có'. Keeps liền kề with 4400 (no mid-sentence cut at 'dù là'). Ends 75.30 after 'đầu tư' in the 75.30 dip, skipping unclear 75.32–76.16."},
    {"id": "F", "in": 76.16, "out": 87.22, "role": "compare+vinhomes",
     "text_end": "Với tầm hơn 8 thì chỉ mua được 2 phòng ngủ tại Hà Nội… 75 m²… vận hành bởi Vinhomes.",
     "why": "Starts 76.16 in pause 75.80–76.16 before 'Với tầm hơn 8' (new sentence). Ends 87.22 after 'Vinhomes' in pause 87.25–87.75."},
    {"id": "G", "in": 87.70, "out": 93.40, "role": "cta",
     "text_end": "Anh chị em đang nhu cầu thì cứ inbox em Cường sẽ gửi thông tin bảng giá… tham khảo nhé.",
     "why": "Starts 87.70 in the same pause after 'Vinhomes', sentence start. Ends after last word ~93.30."},
]

SKIPPED = [
    {"src": "20.40–26.36", "reason": "Stumble/correction 'với gần 4.000, gần 5.000 toà chứ không phải 4.000 anh ạ.' Cut at pauses on both sides after '80 mét' and before '4.000 toà kèm theo là hơn 300 căn shophouse'."},
    {"src": "75.30–76.16", "reason": "Unclear tail/false start after 'đầu tư' (low-confidence words). Both sides sit in pauses; next sentence starts cleanly at 'Với tầm hơn 8'."},
]

def run(cmd):
    print("+", " ".join(cmd)[:200])
    subprocess.check_call(cmd)

def extract():
    for c in CLIPS:
        dur = round(c["out"] - c["in"], 4)
        c["dur"] = dur
        vp = OUT / f"{c['id']}.mp4"
        ap = OUT / f"{c['id']}.wav"
        vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30"
        if c["id"] == "A":
            # gentle punch-in 1.00→1.06 over first 3.5s (covers sentence 1, starts at sentence begin), then hold
            vf = (
                "scale=1166:2074,setsar=1,"
                "zoompan=z='if(lte(on,105),1+0.06*on/105,1.06)':"
                "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setsar=1"
            )
        run([
            "ffmpeg", "-y", "-ss", f"{c['in']:.3f}", "-i", SRC, "-t", f"{dur:.3f}",
            "-vf", vf, "-an",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-video_track_timescale", "15360", str(vp),
            "-hide_banner", "-loglevel", "error",
        ])
        run([
            "ffmpeg", "-y", "-ss", f"{c['in']:.3f}", "-i", VOX, "-t", f"{dur:.3f}",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(ap),
            "-hide_banner", "-loglevel", "error",
        ])
        # pad audio exactly to video duration if off by a few ms
        import json as _j
        meta = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=nw=1:nk=1", str(vp)
        ], text=True).strip()
        vdur = float(meta)
        run([
            "ffmpeg", "-y", "-i", str(ap), "-af", f"apad,atrim=0:{vdur:.6f},asetpts=PTS-STARTPTS",
            "-ar", "48000", "-ac", "2", str(OUT / f"{c['id']}_p.wav"),
            "-hide_banner", "-loglevel", "error",
        ])
        (OUT / f"{c['id']}_p.wav").replace(ap)
        c["vdur"] = vdur
        print(f"  {c['id']}: requested {dur:.3f}s  video {vdur:.3f}s")

def concat():
    # compute output times
    t = 0.0
    for i, c in enumerate(CLIPS):
        if i == 0:
            c["out_start"] = 0.0
            c["out_end"] = c["vdur"]
        else:
            c["out_start"] = t - XFADE
            c["out_end"] = c["out_start"] + c["vdur"]
        t = c["out_end"]
        print(f"OUT {c['id']}: {c['out_start']:.3f}–{c['out_end']:.3f}  (src {c['in']:.2f}–{c['out']:.2f})")

    n = len(CLIPS)
    ins = []
    for c in CLIPS:
        ins += ["-i", str(OUT / f"{c['id']}.mp4"), "-i", str(OUT / f"{c['id']}.wav")]
    # filter
    parts = []
    # label streams
    # inputs: 0v 1a 2v 3a ...
    vprev = "[0:v]"
    aprev = "[1:a]"
    acc = CLIPS[0]["vdur"]
    for i in range(1, n):
        v_in = f"[{2*i}:v]"
        a_in = f"[{2*i+1}:a]"
        offset = acc - XFADE
        vout = f"[v{i}]" if i < n - 1 else "[vout]"
        aout = f"[a{i}]" if i < n - 1 else "[aout]"
        parts.append(f"{vprev}{v_in}xfade=transition=fade:duration={XFADE}:offset={offset:.6f}{vout}")
        parts.append(f"{aprev}{a_in}acrossfade=d={XFADE}:c1=tri:c2=tri{aout}")
        vprev, aprev = vout, aout
        acc = offset + CLIPS[i]["vdur"]

    fc = ";".join(parts)
    outp = Path((str(WORK_DIR) + "/base.mp4"))
    cmd = ["ffmpeg", "-y", *ins, "-filter_complex", fc,
           "-map", "[vout]", "-map", "[aout]",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", str(outp),
           "-hide_banner", "-loglevel", "error"]
    run(cmd)
    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(outp)
    ], text=True).strip())
    print("base duration", dur)
    Path((str(WORK_DIR) + "/timeline.json")).write_text(
        json.dumps({"xfade": XFADE, "base_dur": dur, "clips": CLIPS, "skipped": SKIPPED},
                   ensure_ascii=False, indent=2)
    )
    return dur

if __name__ == "__main__":
    extract()
    concat()
