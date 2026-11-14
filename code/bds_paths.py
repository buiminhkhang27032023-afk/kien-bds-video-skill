"""
Đường dẫn cấu hình cho bộ skill dựng video BĐS.

Ghi đè bằng biến môi trường (không hard-code máy cụ thể):

  BDS_WORKSPACE   thư mục gốc làm việc (mặc định: /workspace nếu có, else cwd)
  BDS_JOB_DIR     job hiện tại (mặc định: $BDS_WORKSPACE/video-jobs/current-job)
  BDS_SRC_DIR     footage gốc
  BDS_WORK_DIR    thư mục work của job
  BDS_OUT_DIR     thư mục xuất
  BDS_FONT_DIR    thư mục font (mặc định: ~/.fonts)
  BDS_MUSIC_DIR   kho nhạc không bản quyền
  BDS_SFX_DIR     kho SFX
  BDS_TILE_DIR    cache tile vệ tinh Esri
  BDS_GM_ROOT     scratch flycam (tương đương /workspace/gm lúc học job Gamuda)

Xem code/README.md.
"""
from __future__ import annotations
import os
from pathlib import Path

def _p(env: str, default: Path) -> Path:
    v = os.environ.get(env)
    return Path(v).expanduser().resolve() if v else default.expanduser()

def _default_workspace() -> Path:
    if os.environ.get("BDS_WORKSPACE"):
        return Path(os.environ["BDS_WORKSPACE"]).expanduser().resolve()
    ws = Path("/workspace")
    if ws.is_dir():
        return ws
    return Path.cwd()

WORKSPACE = _default_workspace()
JOB_DIR = _p("BDS_JOB_DIR", WORKSPACE / "video-jobs" / "current-job")
SRC_DIR = _p("BDS_SRC_DIR", JOB_DIR / "src")
WORK_DIR = _p("BDS_WORK_DIR", JOB_DIR / "work")
OUT_DIR = _p("BDS_OUT_DIR", JOB_DIR / "out")
FONT_DIR = _p("BDS_FONT_DIR", Path.home() / ".fonts")
MUSIC_DIR = _p("BDS_MUSIC_DIR", WORKSPACE / "video-jobs" / "music")
SFX_DIR = _p("BDS_SFX_DIR", WORKSPACE / "video-jobs" / "edit_0311" / "sfx")
TILE_DIR = _p("BDS_TILE_DIR", WORK_DIR / "tiles")

# Scratch layout used by the Gamuda flycam scripts (historically /workspace/gm)
GM_ROOT = _p("BDS_GM_ROOT", WORKSPACE / "gm")
GM_WORK = GM_ROOT / "work"
GM_SEG = GM_ROOT / "seg"
GM_FR = GM_ROOT / "fr"
GM_B = GM_ROOT / "b"
GM_B2 = GM_ROOT / "b2"

# Backward-compatible aliases (string forms, always with trailing slash when used as prefixes)
class P:
    WORKSPACE = WORKSPACE
    JOB = JOB_DIR
    SRC = SRC_DIR
    WORK = WORK_DIR
    OUT = OUT_DIR
    FONT = FONT_DIR
    MUSIC = MUSIC_DIR
    SFX = SFX_DIR
    TILES = TILE_DIR
    GM = GM_ROOT
    GM_WORK = GM_WORK
    GM_SEG = GM_SEG
    GM_FR = GM_FR
    GM_B = GM_B
    GM_B2 = GM_B2

def ensure_dirs() -> None:
    for d in (SRC_DIR, WORK_DIR, OUT_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, TILE_DIR):
        d.mkdir(parents=True, exist_ok=True)
