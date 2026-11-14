
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import subprocess,glob
S=(str(GM_SEG) + '/')
order=['O','S1b','S2','S3','MAP','S4','S5','G']
files=[]
for n in order: files+=sorted(glob.glob(S+f'B_{n}_*.mp4'))
open((str(GM_B) + '/concat2.txt'),'w').write(''.join(f"file '{f}'\n" for f in files))
out=(str(OUT_DIR) + '/gamuda_flycam_B_v2.mp4')
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',(str(GM_B) + '/concat2.txt'),'-i',(str(GM_B) + '/mixB2_final2.wav'),'-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],check=True)
print(out)
