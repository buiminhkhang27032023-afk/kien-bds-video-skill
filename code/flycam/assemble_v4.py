
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import subprocess
FR=[129,165,270,105,222,120,168,135]
names=['s1v4_hook','v4_fca','v4_fcb','v4_fcc','s4v2_map','s5v2_stats','s6v2_timeline','s7_outro']
cmd=['ffmpeg','-v','error','-y']; fc=[]
for i,n in enumerate(names):
    cmd+=['-i',f'{str(GM_SEG)}/{n}.mp4']
    fc.append(f'[{i}:v]tpad=stop=60:stop_mode=clone,trim=end_frame={FR[i]},setpts=PTS-STARTPTS,fps=30,format=yuv420p[v{i}]')
fc.append(''.join(f'[v{i}]' for i in range(len(names)))+f'concat=n={len(names)}:v=1:a=0[vout]')
cmd+=['-i',(str(GM_WORK) + '/mix2_final.wav'),'-filter_complex',';'.join(fc),'-map','[vout]','-map',f'{len(names)}:a','-c:v','libx264','-crf','16','-preset','medium','-c:a','aac','-b:a','192k','-movflags','+faststart',(str(OUT_DIR) + '/gamuda_flycam_v4.mp4')]
subprocess.run(cmd,check=True)
