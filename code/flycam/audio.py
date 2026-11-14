
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import numpy as np,subprocess,json,os,soundfile as sf
SR=48000; BEAT=0.58049; BEATS=[7,16,6,27,10,14,8]
cum=np.concatenate([[0],np.cumsum(BEATS)]); OFF=cum*BEAT; TOTAL=OFF[-1]
M=(str(MUSIC_DIR) + '/'); R=M+'royalty_free/'
def load(fn,dur=None,ss=0):
    cmd=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(dur)] if dur else [])+['-i',fn,'-ac','2','-ar',str(SR),'-f','f32le','-']
    a=np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).reshape(-1,2); return a
def synth_thud():
    t=np.arange(int(SR*0.9))/SR; f=58*np.exp(-t*3.5)+34
    s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*5.5)
    rng=np.random.RandomState(1); n=rng.randn(len(t)); 
    from scipy.signal import butter,lfilter
    b,a=butter(2,[60/(SR/2),700/(SR/2)],'band'); n=lfilter(b,a,n)*np.exp(-t*14)*0.5
    x=(s*0.9+n); x/=np.abs(x).max(); return np.stack([x,x],1).astype(np.float32)
def synth_boom():
    t=np.arange(int(SR*1.2))/SR; f=70*np.exp(-t*2.5)+38
    s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*3.2)
    rng=np.random.RandomState(2); from scipy.signal import butter,lfilter
    b,a=butter(2,[200/(SR/2),3000/(SR/2)],'band'); n=lfilter(b,a,rng.randn(len(t)))*np.exp(-t*9)*0.35
    x=s*0.8+n; x/=np.abs(x).max(); return np.stack([x,x],1).astype(np.float32)
SD=(str(SFX_DIR) + '/')
SF={'pop':(load(SD+'pop_7e9Is8L.mp3'),0.55),'whoosh':(load(SD+'transition-whoosh.mp3'),0.5),'ting':(load(SD+'quick-ting.mp3'),0.40),'ding':(load(SD+'ding-sound-effect_2.mp3'),0.40),'thud':(synth_thud(),0.85),'boom':(synth_boom(),0.75),'tick':(load(SD+'mouse-click-sound.mp3'),0.3)}
for k in SF: print(k,len(SF[k][0])/SR)
EV=[ # (segment index, time, name)
 (0,0.0,'boom'),(0,1.25,'pop'),(0,2.7,'ding'),
 (1,0.0,'whoosh'),(1,2.3,'ting'),(1,3.9,'thud'),(1,4.5,'thud'),(1,5.1,'thud'),
 (2,0.0,'whoosh'),(2,1.0,'ting'),
 (3,0.0,'whoosh'),(3,0.5,'pop'),(3,4.2,'ting'),(3,5.4,'ting'),(3,6.6,'pop'),(3,8.8,'whoosh'),(3,11.0,'ting'),(3,12.2,'ting'),(3,13.6,'ting'),
 (4,0.0,'whoosh'),(4,0.55,'pop'),(4,1.8,'ting'),(4,3.0,'pop'),(4,4.2,'ting'),(4,5.4,'pop'),
 (5,0.0,'whoosh'),(5,0.5,'pop'),(5,2.3,'pop'),(5,4.1,'pop'),(5,4.95,'pop'),(5,5.85,'pop'),(5,6.75,'ting'),
 (6,0.0,'whoosh'),(6,0.75,'pop'),(6,1.4,'ding')]
mus=load(M+'Elite Property Experience.mp3',dur=TOTAL+1,ss=0.627)
n=int(TOTAL*SR); music=mus[:n].copy()
fade=int(2.4*SR); music[-fade:]*=np.linspace(1,0,fade)[:,None]**1.5; music[:int(0.03*SR)]*=np.linspace(0,1,int(0.03*SR))[:,None]
music*=0.55
mix=np.zeros((n+SR*2,2),np.float32); mix[:n]+=music
# sidechain-lite: duck music 4 dB around sfx? keep simple
for si,tt,name in EV:
    s,g=SF[name]; st=int((OFF[si]+tt)*SR); L=int((0.9 if name=='whoosh' else 1.2)*SR); s=s[:L].copy(); fl=min(len(s),int(0.25*SR)); s[-fl:]*=np.linspace(1,0,fl)[:,None]; mix[st:st+len(s)]+=s*g
mix=mix[:n]
sf.write((str(GM_WORK) + '/mix_raw.wav'),mix,SR)
json.dump(dict(off=list(map(float,OFF)),total=float(TOTAL),nsfx=len(EV)),open((str(GM_WORK) + '/audio_info.json'),'w')); print('sfx',len(EV),'total',TOTAL,'per min',len(EV)/TOTAL*60)
