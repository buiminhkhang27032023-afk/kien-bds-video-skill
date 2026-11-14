# Mã nguồn kèm skill

Tất cả script dùng đường dẫn qua `bds_paths.py` (biến môi trường `BDS_*`). Không còn hard-code `/workspace/video-jobs/...` hay `/home/box/.fonts`.

```bash
export BDS_JOB_DIR=/đường/dẫn/job
export BDS_SRC_DIR=$BDS_JOB_DIR/src
export BDS_WORK_DIR=$BDS_JOB_DIR/work
export BDS_OUT_DIR=$BDS_JOB_DIR/out
export BDS_FONT_DIR=$HOME/.fonts          # Phudu Black, Be Vietnam Pro
export BDS_MUSIC_DIR=/kho/nhạc-không-bản-quyền
export BDS_SFX_DIR=/kho/sfx
export BDS_TILE_DIR=$BDS_WORK_DIR/tiles
export BDS_GM_ROOT=/tmp/gm-scratch        # scratch flycam
```

## pipeline/ — video nói chuyện (talking-head / quay từ xe)

Quy trình đã chốt ở job Happy Home Phố Hiến v2.

| File | Việc |
|---|---|
| `denoise.py` | DeepFilterNet3 + highpass/EQ/de-ess/compress. CLI `--input` `--output`. |
| `extract_clips.py` | Cắt clip 1080×1920 30 fps, chỉ tại ranh câu; xfade 0,10 s; punch-in nhẹ clip hook. Sửa list `CLIPS` theo transcript. |
| `make_subs.py` | ASS Phudu Black, từ khoá vàng, pop-in, `\pos(540,1306)` (~68% cao). Sửa `CHUNKS`. |
| `make_gfx.py` | Thẻ PNG bo góc (title, số liệu, so sánh, CTA — không SĐT). |
| `render_map.py` | Map kiểu NQS: mosaic Esri làm tối, smash zoom, ghim vàng, vòng bán kính nét đứt. |
| `composite.py` | Overlay map/thẻ dạng panel trên, footage gốc vẫn thấy ở dưới; đốt sub ASS. |

Sau đó mix nhạc (sidechain duck 6–8 dB dưới giọng), SFX vừa, `loudnorm=I=-15:TP=-1.5:LRA=11`. Đo lại LUFS.

## nqs_map/ — demo map phong cách NQS

- `render_nqs_demo.py`, `demo_map.py`: học từ kênh @nqs.kinhte. Cần mosaic tile (tự tải khi chạy, không kèm trong gói). Trỏ `BDS_TILE_DIR` và `BDS_JOB_DIR`.

## flycam/ — track line trên footage flycam

Học từ job Gamuda / map_line_1111. Đây là mã làm việc thật (nhiều bản v2/v3/v4), giữ nguyên thuật toán:

- Homography ORB/SIFT + RANSAC (`track.py`, `track2.py`, `track3.py`, `b_track.py`)
- Homography riêng cho vật xa (parallax) — `t_far.py`
- Làm mượt Savitzky–Golay / lọc H — `smoothH.py`
- Tách mặt nước để vẽ mép hồ — `water.py`, `bwater.py`
- Kiểm jitter / trôi — `jitter.py`, `eval_*.py`, `qa_*.py`
- Dựng line/map lên footage — `gl.py`, `seg*.py`, `bl.py`, `bmap.py`, `bscenes*.py`, `v2.py`–`v4.py`
- Intro/outro, audio — `assemble*.py`, `audio*.py`

Chạy từ thư mục `code/` (để import `bds_paths`). Tạo scratch: `export BDS_GM_ROOT=...` rồi `python flycam/prep_base.py` v.v. Đọc `styles/NQS_MAP_STYLE.txt` và `styles/MAP_STYLE.txt` trước khi vẽ.

Các file `t372.py`, `sign380.py`, `cs.py` là script một-shot của job mẫu; giữ để tham chiếu, không phải API ổn định.

## Font

Không kèm file font. Cần Phudu Black (chữ display) và Be Vietnam Pro (ExtraBold / Black / Medium) — Google Fonts, OFL. Đặt vào `BDS_FONT_DIR`. Tên font trong ASS: `PhuduBK`.
