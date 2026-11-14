#!/usr/bin/env python3
"""Lọc ồn giọng nói cho video BĐS (gió/xe/flycam).

Quy trình đã chọn sau khi so sánh (job Happy Home Phố Hiến v2):
  - DeepFilterNet3 (mặc định, không --pf) cho SNR pause tốt nhất mà không bị đơ.
  - Không dùng mỗi afftdn (gần như không ăn khi gió = giọng).
  - arnndn/RNNoise sạch vừa; noisereduce stationary dễ kéo formant.
  - Sau DF: highpass ~90 Hz, EQ bùn/presence, de-ess nhẹ, compress nhẹ, loudnorm ở bước mix.

Cần: ffmpeg, và CLI `deepFilter` (gói deepfilternet, thường trong venv riêng).

Ví dụ:
  export BDS_WORK_DIR=/path/to/job/work
  python denoise.py --input source.mov --output "$BDS_WORK_DIR/voice_df_fx.wav"
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

# paths
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import WORK_DIR

POST_FX = (
    "highpass=f=90,"
    "equalizer=f=250:t=q:w=1:g=-2,"
    "equalizer=f=3500:t=q:w=1.1:g=2.5,"
    "deesser=i=0.28:m=0.45:f=0.55,"
    "acompressor=threshold=-20dB:ratio=2.2:attack=8:release=160:knee=4:makeup=4dB,"
    "alimiter=limit=0.95:level=false"
)


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd)[:240])
    subprocess.check_call(cmd)


def extract_wav(src: Path, dst: Path, rate: int = 48000) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    run([
        "ffmpeg", "-y", "-i", str(src), "-vn", "-ac", "1", "-ar", str(rate),
        str(dst), "-hide_banner", "-loglevel", "error",
    ])


def deepfilter(src: Path, out_dir: Path) -> Path:
    exe = shutil.which("deepFilter")
    if not exe:
        # venv local cạnh job hoặc repo (không hard-code máy)
        for cand in (
            Path.cwd() / ".venv-df" / "bin" / "deepFilter",
            Path(__file__).resolve().parents[2] / ".venv-df" / "bin" / "deepFilter",
        ):
            if cand.is_file():
                exe = str(cand)
                break
    if not exe:
        raise SystemExit(
            "Không thấy CLI deepFilter. Cài: python -m venv .venv && "
            ".venv/bin/pip install deepfilternet  rồi chạy lại với PATH đó."
        )
    out_dir.mkdir(parents=True, exist_ok=True)
    run([exe, str(src), "-o", str(out_dir), "--log-level", "error"])
    # default suffix _DeepFilterNet3
    produced = out_dir / (src.stem + "_DeepFilterNet3" + src.suffix)
    if not produced.is_file():
        # fallback: newest wav in out_dir
        wavs = sorted(out_dir.glob("*.wav"), key=lambda p: p.stat().st_mtime)
        if not wavs:
            raise SystemExit(f"DeepFilter không ra file trong {out_dir}")
        produced = wavs[-1]
    return produced


def post_fx(src: Path, dst: Path) -> None:
    run([
        "ffmpeg", "-y", "-i", str(src), "-af", POST_FX,
        str(dst), "-hide_banner", "-loglevel", "error",
    ])


def main() -> None:
    ap = argparse.ArgumentParser(description="DeepFilterNet3 + EQ/de-ess/compress")
    ap.add_argument("--input", "-i", required=True, help="Video hoặc WAV nguồn")
    ap.add_argument("--output", "-o", default=str(WORK_DIR / "voice_df_fx.wav"))
    ap.add_argument("--work", default=str(WORK_DIR / "denoise"))
    ap.add_argument("--skip-fx", action="store_true", help="Chỉ chạy DeepFilterNet, không post-FX")
    args = ap.parse_args()
    src = Path(args.input)
    work = Path(args.work)
    work.mkdir(parents=True, exist_ok=True)
    raw = work / "raw_48k.wav"
    if src.suffix.lower() in {".wav", ".flac", ".aiff"}:
        extract_wav(src, raw)
    else:
        extract_wav(src, raw)
    df = deepfilter(raw, work)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    if args.skip_fx:
        shutil.copy(df, out)
    else:
        post_fx(df, out)
    print("wrote", out)


if __name__ == "__main__":
    main()
