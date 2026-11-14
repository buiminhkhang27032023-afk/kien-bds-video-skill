
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import math,os,json,numpy as np,cv2,urllib.request
from PIL import Image,ImageEnhance
from concurrent.futures import ThreadPoolExecutor
TD=(str(TILE_DIR) + '/')
def wpx(lat,lon,z):
    n=256*2**z; return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def tile(z,x,y):
    fn=TD+f'esri_{z}_{x}_{y}.jpg'
    if not os.path.exists(fn):
        u=f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
        open(fn,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'GrokBot'}),timeout=30).read())
    return Image.open(fn).convert('RGB')
def build(z,lat0,lat1,lon0,lon1,name):
    x0,y1=wpx(lat0,lon0,z); x1,y0=wpx(lat1,lon1,z)
    tx0,tx1,ty0,ty1=int(x0//256),int(x1//256),int(y0//256),int(y1//256)
    coords=[(i,j) for i in range(tx0,tx1+1) for j in range(ty0,ty1+1)]
    with ThreadPoolExecutor(8) as ex: tiles=list(ex.map(lambda c:tile(z,*c),coords))
    M=Image.new('RGB',((tx1-tx0+1)*256,(ty1-ty0+1)*256))
    for (i,j),t in zip(coords,tiles): M.paste(t,((i-tx0)*256,(j-ty0)*256))
    M=ImageEnhance.Color(M).enhance(1.03); M=ImageEnhance.Brightness(M).enhance(1.32); M=ImageEnhance.Contrast(M).enhance(0.93)
    a=np.array(M).astype(np.float32); a=a*0.90+255*0.10; M=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
    M.save(f'{str(GM_B)}/{name}.png'); json.dump(dict(z=z,ox=tx0*256,oy=ty0*256,w=M.width,h=M.height),open(f'{str(GM_B)}/{name}.json','w')); print(name,M.size,len(coords))
build(17,20.928,20.987,105.836,105.874,'base17L')
build(18,20.951,20.9675,105.851,105.869,'base18L')
