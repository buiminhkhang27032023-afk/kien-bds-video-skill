# Skill dựng video BĐS 9:16

Bộ quy trình và mã nguồn để dựng video bất động sản dọc (1080×1920) theo cách làm đã chốt với anh Minh: hook mạnh, cắt đúng hết câu, lọc ồn giọng (DeepFilterNet3), phụ đề Phudu Black, map/biểu đồ không che footage, nhạc không bản quyền, số liệu thật.

Repo này **chỉ chứa skill + script + vài frame mẫu**. Không chứa video gốc, nhạc, font, tile vệ tinh, hay token.

Khi anh Minh tạo repo GitHub trống và gửi link, chỉ việc thêm remote rồi push (chưa làm bước đó).

## Cấu trúc

```
bds-video-skill/
  SKILL.md                 # Quy trình end-to-end (đọc cái này trước khi dựng)
  README.md                # File này
  requirements.txt         # Thư viện Python (ffmpeg cài riêng)
  styles/
    PREFERENCES_ANH_MINH.txt   # Luật cố định (cắt, sub, ồn, map, nhạc, số liệu)
    MERIU_STYLE.txt            # Phong cách Mê Riu (hook, nhịp, VFX)
    MAP_STYLE.txt              # Map zoom-out / tiện ích (ref sớm)
    NQS_STYLE.txt              # Phong cách @nqs.kinhte
    NQS_MAP_STYLE.txt          # Chi tiết vẽ map / line NQS
  code/
    bds_paths.py           # Đường dẫn qua biến môi trường BDS_*
    README.md              # Cách chạy từng cụm script
    pipeline/              # Video có thoại: denoise, cắt, sub, thẻ, map, composite
    nqs_map/               # Demo render map kiểu NQS
    flycam/                # Track line flycam (homography, parallax, nước, jitter)
  examples/                # Vài PNG nhỏ (thẻ, layout, kiểu sub, kiểu map) — không có footage gốc
```

## Dùng thế nào

1. Đọc `SKILL.md` và `styles/PREFERENCES_ANH_MINH.txt`.
2. Cài `ffmpeg`, Python 3, gói trong `requirements.txt`. DeepFilterNet3 nên để venv riêng (xem ghi chú trong `requirements.txt`).
3. Cài font (không kèm trong repo):
   - [Phudu](https://fonts.google.com/specimen/Phudu) — dùng bản Black / PhuduBK cho sub
   - [Be Vietnam Pro](https://fonts.google.com/specimen/Be+Vietnam+Pro)
   - (dự phòng) [Montserrat](https://fonts.google.com/specimen/Montserrat)
   Đặt file `.ttf` vào `~/.fonts` hoặc thư mục `BDS_FONT_DIR`.
4. Chuẩn bị kho nhạc **không bản quyền** (có license) và SFX. Không dùng “Cause I Love You”.
5. Mỗi job:

```bash
export BDS_JOB_DIR=/đường/job
export BDS_SRC_DIR=$BDS_JOB_DIR/src
export BDS_WORK_DIR=$BDS_JOB_DIR/work
export BDS_OUT_DIR=$BDS_JOB_DIR/out
export BDS_FONT_DIR=$HOME/.fonts
export BDS_MUSIC_DIR=/kho/nhac-khong-ban-quyen
export BDS_SFX_DIR=/kho/sfx
mkdir -p "$BDS_SRC_DIR" "$BDS_WORK_DIR" "$BDS_OUT_DIR"
```

6. Tải clip (Drive lớn: `gdown` theo file id) vào `src/`, rồi làm theo đúng thứ tự trong `SKILL.md`: probe → transcript → cắt ranh câu → lọc ồn → sub (xem still) → panel đồ họa/map → mix nhạc → loudnorm → QA.
7. Script mẫu (sửa list cắt / cụm sub cho từng job, đừng chạy mù):

```bash
python code/pipeline/denoise.py -i "$BDS_SRC_DIR/source.mov" -o "$BDS_WORK_DIR/voice_df_fx.wav"
# sau đó extract_clips.py, make_subs.py, make_gfx.py, render_map.py, composite.py
```

Chi tiết đối số và ý nghĩa từng file: `code/README.md`.

## Bản quyền / nguồn học style

- Mê Riu (`@meriu.me4real`) và NQS Kinh tế (`@nqs.kinhte`) là kênh tham chiếu phong cách, ghi trong file style. Không kèm video của họ.
- Ảnh vệ tinh khi dựng map: Esri World Imagery / OSM / CARTO — chỉ dùng lúc render, ghi trong SOURCES của từng video. Repo không phát hành mosaic.
- Font: OFL, tự tải.
- Nhạc: theo license từng file, ghi credit.

## Không có trong gói (cố ý)

Video/audio gốc, nhạc, SFX, font, tile/mosaic vệ tinh, model RNNoise/DeepFilter, file `.info.json` (cookie/token), và output mp4 của các job cũ. Giữ repo nhỏ, không lộ dữ liệu nhạy cảm.
