
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import math,os,urllib.request,json,numpy as np,cv2
from PIL import Image,ImageEnhance
Z=17
def wpx(lat,lon,z=Z):
    n=256*2**z; return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
x0,y1=wpx(20.928,105.836); x1,y0=wpx(20.987,105.874)
tx0,tx1,ty0,ty1=int(x0//256),int(x1//256),int(y0//256),int(y1//256)
print(tx0,tx1,ty0,ty1,(tx1-tx0+1)*(ty1-ty0+1))
TD=(str(TILE_DIR) + '/')
def tile(z,x,y):
    fn=TD+f'esri_{z}_{x}_{y}.jpg'
    if not os.path.exists(fn):
        u=f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
        open(fn,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'GrokBot'}),timeout=30).read())
    return Image.open(fn).convert('RGB')
M=Image.new('RGB',((tx1-tx0+1)*256,(ty1-ty0+1)*256))
for i in range(tx0,tx1+1):
    for j in range(ty0,ty1+1): M.paste(tile(Z,i,j),((i-tx0)*256,(j-ty0)*256))
M=ImageEnhance.Color(M).enhance(0.55); M=ImageEnhance.Brightness(M).enhance(0.66); M=ImageEnhance.Contrast(M).enhance(1.06)
M.save((str(GM_WORK) + '/base17.png')); json.dump(dict(ox=tx0*256,oy=ty0*256,w=M.width,h=M.height),open((str(GM_WORK) + '/base17.json'),'w')); print(M.size)
