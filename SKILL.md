---
name: bds-video-skill
description: >-
  Dùng khi dựng hoặc sửa video bất động sản dọc 9:16 (1080×1920) cho anh Minh —
  từ link Google Drive / clip gốc tới bản xuất có hook, phụ đề, map/line/biểu đồ,
  lọc ồn giọng, nhạc không bản quyền, và bộ QA (cut list, sample frames, EDIT_REPORT).
---

# Dựng video BĐS 9:16

Skill này là quy trình end-to-end (không phải “cắt cho vui”). Đọc `styles/PREFERENCES_ANH_MINH.txt` trước mỗi job, rồi style Mê Riu / NQS / map tương ứng. Mã mẫu nằm trong `code/`.

## Khi nào dùng

- Anh Minh gửi link Drive, file quay (iPhone, flycam, vừa nói vừa lái…), hoặc bảo “edit video này / làm v2”.
- Video cần hook, sub tiếng Việt, map hoặc biểu đồ, nhạc nền, xuất TikTok/Reels 9:16.
- Không dùng cho skill khác (đặt phòng, slide, SEO WordPress…).

## Nguyên tắc cứng

1. Không bịa số liệu, tên dự án, khoảng cách, giá. Số chưa chắc phải ghi “khoảng” / “lời dẫn” / “quy hoạch”.
2. Không xoá footage gốc. Giữ v1 khi làm v2. Không cắt ý khi chưa được đồng ý; chỉ bỏ vấp tại pause.
3. Che SĐT / số tài khoản. CTA không hiện SĐT trừ khi nguồn nói rõ và được chốt.
4. Mọi đổi cảnh (cắt, graphic, map, punch-in) chỉ sau khi nói hết câu/mệnh đề.
5. Khi có map / line / animation / biểu đồ, footage người quay vẫn phải nhìn thấy (panel trên, cảnh sống dưới).
6. Nhạc chỉ không bản quyền, ghi SOURCES. Cấm “Cause I Love You”. Duck 6–8 dB dưới giọng.
7. Loudness −14…−16 LUFS. Xuất kèm báo cáo + sample + cut list.

## 0. Chuẩn bị

- FFmpeg, Python 3, `gdown`, `faster-whisper` (large-v3), OpenCV, Pillow, SciPy.
- DeepFilterNet3 trong venv riêng (`pip install deepfilternet`). RNNoise (`std.rnnn` + filter `arnndn`) là phương án dự phòng.
- Font: Phudu Black (`PhuduBK.ttf`) và Be Vietnam Pro (ExtraBold / Black / Medium) — tải từ Google Fonts (OFL), đặt vào `BDS_FONT_DIR` (mặc định `~/.fonts`). Không kèm font trong repo.
- Kho nhạc không bản quyền (Kevin MacLeod / CC BY hoặc tương đương, có file license). Kho SFX (whoosh, pop, ting).
- Export biến `BDS_JOB_DIR`, `BDS_SRC_DIR`, `BDS_WORK_DIR`, `BDS_OUT_DIR`, `BDS_FONT_DIR`, `BDS_MUSIC_DIR`, `BDS_SFX_DIR` (xem `code/README.md` và `code/bds_paths.py`).

Tạo job: `$BDS_JOB_DIR/{src,work,out}`.

## 1. Intake — tải nguồn

- Google Drive public, file thường >100 MB: dùng `gdown` với **file id**, không cậy `--fuzzy` nếu bản gdown không hỗ trợ. Nếu bị quota, thử `gdown --continue` hoặc confirm-token theo docs gdown.
- Không đăng nhập / không lấy cookie-token của người khác để “vượt” file quyền riêng. File riêng thì nhờ anh Minh bật sharing.
- Lưu vào `$BDS_SRC_DIR/`, giữ tên gốc. Không xoá, không ghi đè.
- Ghi nguồn vào `out/SOURCES.txt` (link Drive, thời gian tải).

## 2. Probe

```bash
ffprobe -show_streams -show_format -show_entries stream_side_data=rotation SRC
```

- Ghi duration, codec, fps, kích thước, xoay (iPhone thường 1920×1080 + rotation −90 → dựng 1080×1920). Ưu tiên để FFmpeg auto-rotate; kiểm 1 frame (trời trên, đường dưới) trước khi cắt hàng loạt.
- Contact sheet 1 fps để hiểu cảnh. Trích GPS/metadata nếu có (vị trí dự án), nhưng ghim map không phải ranh pháp lý.
- Xác định: có thoại hay thuần flycam; có mặt người dẫn không; ồn gió/xe mức nào.

## 3. Transcript (word timestamps)

- `faster-whisper` large-v3, `language=vi`, `word_timestamps=True`. Nếu `av.open(..., metadata_errors=)` lỗi, đưa NumPy array 16 kHz vào model, đừng đưa path.
- Chạy cả có và không VAD. Đoạn ồn dễ ảo giác (“Hãy subscribe kênh…”): bỏ, transcribe cửa sổ ngắn 10–20 s, không nhét prompt tóm tắt (prompt ngắn làm model nuốt chữ).
- Sửa tay những chỗ chắc (tên dự án đối chiếu GPS + nguồn công khai). Chỗ không nghe được: ghi trong báo cáo, không đoán để đưa lên thẻ.
- Lưu JSON word-level trong `work/`. Đây là nguồn cho cắt và sub.

## 4. Cắt chỉ trên ranh câu

- Nghe / đo năng lượng trên **audio đã lọc** (pause hiện rõ hơn bản thô).
- Câu hoàn chỉnh + khoảng lặng ≥ ~0,2–1 s mới được cắt. Clip dài, giữ mạch “Vì…”, “Dù là…” liền với câu trước nếu tách ra sẽ thành cắt giữa câu.
- Bỏ vấp, lắp, chào lặp, đoạn không thêm thông tin — chỉ tại pause, acrossfade ~0,10 s.
- Punch-in / zoom chỉ bắt đầu ở đầu câu hoặc sau hết câu, easing mượt (không giật).
- Hook 0–3 s: cảnh + ý mạnh nhất, không câu chào.
- Thuần flycam không thoại: cắt theo nhịp hình + intro/map/line/outro (`code/flycam/`, `styles/NQS_MAP_STYLE.txt`).
- Lập `CUT_LIST.txt`: mỗi điểm cắt = giờ nguồn, giờ bản dựng, lời kết thúc, bằng chứng pause. Đối chiếu từng mốc với transcript trước khi xuất.

Script mẫu: `code/pipeline/extract_clips.py` (sửa list `CLIPS`).

## 5. Lọc ồn

Đừng chỉ `afftdn` — với gió/xe, SNR gần 0 dB, afftdn hầu như không sạch.

1. Thử DeepFilterNet3 (mặc định, **không** `--pf` trừ khi còn bẩn và tai vẫn ổn).
2. So với arnndn (`std.rnnn`, mix 0,85–1,0) và (nếu cần) noisereduce. Đo RMS lúc nghỉ vs lúc nói, xem spectrogram 0–8 kHz.
3. Chọn bản sạch nhất, không nghe đơ / mất phụ âm.
4. Post-FX: highpass 80–100 Hz, EQ bớt bùn (~250 Hz), hơi tăng rõ (~3,5–4 kHz), de-ess nhẹ, compress 2–2,5:1, limiter. Makeup vừa phải (cổng/gate mạnh sẽ nuốt đuôi từ).
5. Loudnorm để sau khi đã mix nhạc.

CLI: `python code/pipeline/denoise.py -i SRC -o work/voice_df_fx.wav`.

## 6. Phụ đề

- Font: Phudu Black (`Fontname=PhuduBK` trong ASS, `fontsdir=$BDS_FONT_DIR`). Phương án: Be Vietnam Pro ExtraBold / Montserrat Black.
- Trắng + bóng/viền tối mềm. **Không hộp nền nặng.**
- Từ khoá vàng tươi (ASS BGR ví dụ `{\c&H14E0FF&}`), `fs` lớn hơn một chút.
- Tối đa 2 dòng, 5–8 từ, ngắt theo cụm; all-caps với Phudu thường đẹp hơn, vẫn giữ dấu tiếng Việt.
- Pop/scale-in ~120 ms mỗi cụm: `{\fscx78\fscy78\t(0,120,\fscx100\fscy100)\pos(540,1306)}`.
- Neo hạ-trung 65–72% chiều cao (y ≈ 1306 / 1920). Tránh 120 px trên và ~200 px dưới (UI TikTok).
- Timing = word timestamps đã map sang giờ bản dựng. Có mặt người dẫn thì dò mặt (OpenCV / tương đương), đẩy sub khỏi mặt.
- **Render 1 still và xem trước khi encode bản cuối.** `\pos` phải nằm trong cùng khối override `{}`. Khi xuất frame xem sub, đặt `-ss` **sau** `-i` để đồng hồ ASS không bị lệch.

Mẫu: `code/pipeline/make_subs.py`.

## 7. Đồ họa — footage luôn còn

- Không stock footage. Chỉ thẻ / chart / map / line tự vẽ, palette trầm–vàng, mỗi thẻ một kiểu, có bóng và bo góc.
- Layout cố định: panel bo góc phía trên (~50–55% khung, mép ~32 px); nửa dưới là footage gốc. Sub nằm trong vùng footage (~68%).
- Graphic in/out cùng ranh câu (fade 0,2–0,25 s vẫn trong pause).
- CTA: theo lời (inbox / liên hệ). Không tự gắn SĐT, QR, handle bịa.
- Số trên thẻ: chỉ số chắc, có “khoảng” nếu là lời dẫn. Không đưa số đã bị nguồn khác bác.

Mẫu thẻ: `code/pipeline/make_gfx.py`. Ghép: `code/pipeline/composite.py`.

## 8. Map (kiểu NQS, bổ sung MAP_STYLE)

Đọc `styles/NQS_MAP_STYLE.txt` và `styles/NQS_STYLE.txt`; `styles/MAP_STYLE.txt` là biến thể zoom-out/cyan của ref Mê Riu.

- Nền: tile Esri World Imagery (hoặc Carto Dark khi cần “dark luxury”). Làm tối, desaturate, vignette. Ẩn nhãn nền, tự vẽ chữ.
- Vào map: smash zoom + motion blur ngắn, rồi đứng/Ken Burns chậm. Ghim vàng, vòng bán kính nét đứt **ghi số km đo được** (hoặc “khoảng” nếu GPS máy quay).
- Một tiện ích / một lớp một lần, nói tới đâu vẽ tới đó. Không ghép người lên map. Không ghim toạ độ bịa (học viện mới quy hoạch thì ghi “quy hoạch / sau này”, hoặc không ghim).
- Map là **panel trên footage**, không thay cả khung (trừ video thuần map/flycam không có người quay).
- Tile chỉ dùng để dựng, ghi nguồn Esri/OSM/Carto trong SOURCES. Không redistributed mosaic đầy đủ trong repo skill.

Mẫu: `code/pipeline/render_map.py`, `code/nqs_map/render_nqs_demo.py`.

## 9. Flycam — track line

Khi có flycam cần vẽ lô / mép hồ / trục đường bám cảnh thật:

- Homography ORB hoặc SIFT + RANSAC (`code/flycam/track.py` và bản 2/3).
- Homography **riêng** cho vật xa (parallax) — `t_far.py`.
- Làm mượt Savitzky–Golay / lọc H — `smoothH.py`.
- Tách mặt nước để line bám mép hồ — `water.py`, `bwater.py`.
- Kiểm jitter, trôi điểm, overlap chữ (`jitter.py`, `eval_*.py`, `qa_*.py`) trên frame mẫu trước khi ghép.
- Intro / outro / audio: `assemble*.py`, `audio*.py`.

Đường dẫn scratch qua `BDS_GM_ROOT`. Đây là mã job thật (nhiều phiên bản v2–v4), không phải API đóng gói hoàn chỉnh — đọc `code/README.md`.

## 10. Intro / outro

- Intro = hook + nhận diện dự án (thẻ tên), ≤ vài giây, khớp câu đầu.
- Outro = CTA theo lời. Không tự thêm logo đối tác, SĐT, hay nhạc khác.

## 11. Nhạc và SFX

- Chỉ file trong kho không bản quyền, license rõ (ưu tiên CC BY, ghi tác giả).
- **Không** dùng “Cause I Love You” / file DEFAULT Suno chưa rõ quyền.
- Duck 6–8 dB dưới giọng (`sidechaincompress`). Flycam không thoại: nhạc được nổi hơn, vẫn ghi nguồn.
- SFX vừa: whoosh lúc map/thẻ vào, pop/ting lúc số liệu. Trần ~40–50 lần/phút; thực tế thường ít hơn nhiều.
- Ghi từng cue vào SOURCES.

## 12. Loudness và xuất

- Mix: giọng đã lọc + nhạc duck + SFX → `loudnorm=I=-15:TP=-1.5:LRA=11` (hoặc I=-14…-16). Đo lại file mux (AAC) bằng loudnorm/ebur128.
- Video: 1080×1920, 30 fps, yuv420p, x264 crf ~17–18, `+faststart`, AAC 192–256 kbps 48 kHz.
- Tên: `<ten_du_an>_vN.mp4` trong `$BDS_OUT_DIR`. Giữ bản trước.

## 13. Số liệu và bảo mật

- Đối chiếu lời với nguồn công khai (trang chủ CĐT, báo, cổng tỉnh). Chỉ để kiểm, không đưa số ngoài lời trừ khi khớp và cần thiết.
- Che SĐT / STK trong khung (blur/mask). Không để số trong sub/CTA nếu không được chốt.
- Cảnh nhạy cảm khác (chứng từ, biển số nếu anh Minh yêu cầu) — hỏi trước khi để lộ.

## 14. QA — checklist trước khi báo xong

- [ ] File gốc còn, vN-1 không bị ghi đè.
- [ ] 1080×1920, 30 fps, xoay đúng (frame mẫu).
- [ ] −14…−16 LUFS, true peak an toàn.
- [ ] CUT_LIST: mọi cắt / graphic in-out / punch-in nằm trong pause sau hết câu; không cắt giữa từ.
- [ ] Sub: still đẹp, đúng dấu, vàng ở từ khoá, không tràn mép, không đè mặt, đồng bộ lời.
- [ ] Map/chart: footage gốc vẫn thấy ở nửa dưới; không ghim bịa; vòng bán kính có đơn vị km.
- [ ] Số trên thẻ là số thật; chỗ chưa chắc có “khoảng” / ghi trong EDIT_REPORT.
- [ ] Không SĐT/STK lộ; CTA đúng nguồn.
- [ ] Nhạc có license, không “Cause I Love You”; SFX không át lời.
- [ ] SOURCES.txt + EDIT_REPORT.txt + 3–4 sample (sub close-up, map còn footage, chart, hook/CTA).
- [ ] Chỗ chưa chắc liệt kê cho anh Minh chốt (giá, thời gian di chuyển, tên đường, quy hoạch…).

## Font và nhạc (không kèm file)

- **Phudu** (Black / PhuduBK): [Google Fonts — Phudu](https://fonts.google.com/specimen/Phudu) (OFL).
- **Be Vietnam Pro**: [Google Fonts — Be Vietnam Pro](https://fonts.google.com/specimen/Be+Vietnam+Pro) (OFL).
- **Montserrat** (Black): [Google Fonts — Montserrat](https://fonts.google.com/specimen/Montserrat) (OFL), phương án dự phòng.
- Nhạc: kho CC / royalty-free đã duyệt (ví dụ Kevin MacLeod, incompetech, CC BY 4.0). Tự lấy file, ghi credit.

## Khi nghi

Ghi rõ trong EDIT_REPORT, không im. Ví dụ: ASR nghe “phố Yến” nhưng GPS + 4.400 căn + NOXH → “Phố Hiến”; “80 m” vs mặt cắt 66,5 m; “20.000 khu dân” vs quy hoạch công khai. Chờ anh Minh chốt nếu ảnh hưởng thẻ/CTA.
