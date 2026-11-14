
import sys as _bds_sys
from pathlib import Path as _BdsPath
_bds_sys.path.insert(0, str(_BdsPath(__file__).resolve().parents[1]))
from bds_paths import P, FONT_DIR, WORK_DIR, OUT_DIR, SRC_DIR, JOB_DIR, MUSIC_DIR, SFX_DIR, TILE_DIR, GM_WORK, GM_SEG, GM_FR, GM_B, GM_B2, GM_ROOT, WORKSPACE

import numpy as np,soundfile as sf,json,subprocess
from scipy.signal import butter,lfilter
SR=48000; rng=np.random.RandomState(7)
def env(n,a,r): 
    t=np.arange(n)/SR; e=np.minimum(t/a,1)*np.exp(-t/r); return e
def air(d=0.7,lo=500,hi=4200,peak=0.22):
    n=int(d*SR); x=rng.randn(n); b,a=butter(2,[lo/(SR/2),hi/(SR/2)],'band'); x=lfilter(b,a,x)
    t=np.arange(n)/SR; e=np.sin(np.pi*np.clip(t/d,0,1))**2.2
    # slow upward spectral tilt: crossfade of two bands
    b2,a2=butter(2,[2000/(SR/2),9000/(SR/2)],'band'); y=lfilter(b2,a2,rng.randn(n))
    x=x*(1-t/d)+y*(t/d); x*=e; x/=np.abs(x).max(); return x*peak
def bell(freqs,d=0.6,amps=None,peak=0.30,dec=0.18):
    n=int(d*SR); t=np.arange(n)/SR; amps=amps or [1,0.5,0.3,0.18][:len(freqs)]
    x=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/(dec/(1+0.5*i))) for i,(f,a) in enumerate(zip(freqs,amps)))
    x*=np.minimum(t/0.003,1); x/=np.abs(x).max(); return x*peak
def drop(d=0.22,f0=950,f1=430,peak=0.28):
    n=int(d*SR); t=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-t*18); ph=2*np.pi*np.cumsum(f)/SR
    x=np.sin(ph)*np.exp(-t/0.07)*np.minimum(t/0.002,1); return x/np.abs(x).max()*peak
def riser(d=1.0,peak=0.20):
    n=int(d*SR); t=np.arange(n)/SR; x=rng.randn(n); b,a=butter(2,[800/(SR/2),7000/(SR/2)],'band'); x=lfilter(b,a,x)*(t/d)**2.2*np.exp(-((t-d)/0.12)**2*0)*np.minimum((d-t)/0.15,1)
    x/=np.abs(x).max(); return x*peak
def chime3(): 
    out=np.zeros(int(1.5*SR)); 
    for k,f in enumerate((1046.5,1318.5,1568.0)):
        s=bell([f,f*2.0],1.0,[1,0.25],0.26,0.35); st=int(k*0.11*SR); out[st:st+len(s)]+=s
    return out
def tick(): 
    n=int(0.09*SR); t=np.arange(n)/SR; x=np.sin(2*np.pi*2200*t)*np.exp(-t/0.012); return x/np.abs(x).max()*0.18
BANK={'air':air(),'airs':air(0.45,peak=0.15),'glass':bell([1318.5,1976,2637],0.7),'glass2':bell([1568,2349,3136],0.6,peak=0.24),'drop':drop(),'rise':riser(),'chime':chime3(),'tick':tick()}
FR=[144,168,210,165,330,144,144,150]; OFF=np.concatenate([[0],np.cumsum(FR)])/30.0; TOTAL=OFF[-1]
MAPT=lambda tm: OFF[4]+(tm-1.0)
EV=[(0.0,'air'),(0.5,'glass'),(0.8,'glass2'),(1.0,'glass'),(1.7,'airs'),(2.5,'airs'),(2.9,'drop'),
 (OFF[1]+0.0,'air'),(OFF[1]+1.0,'airs'),(OFF[1]+2.2,'drop'),(OFF[1]+2.4,'drop'),(OFF[1]+3.4,'drop'),
 (OFF[2]+0.0,'air'),(OFF[2]+0.4,'drop'),(OFF[2]+1.0,'drop'),(OFF[2]+1.35,'drop'),(OFF[2]+2.3,'airs'),(OFF[2]+3.6,'drop'),(OFF[2]+5.4,'drop'),
 (OFF[3]+0.1,'air'),(OFF[3]+0.95,'drop'),(OFF[3]+2.05,'drop'),(OFF[3]+3.05,'drop'),(OFF[3]+4.5,'rise'),
 (MAPT(2.7),'drop'),(MAPT(3.1),'airs'),(MAPT(4.4),'drop'),(MAPT(4.8),'airs'),(MAPT(5.7),'drop'),(MAPT(7.0),'airs'),(MAPT(8.0),'drop'),(MAPT(7.8),'airs'),(MAPT(8.8),'drop'),(MAPT(9.9),'drop'),
 (OFF[5]+0.0,'air')]+[(OFF[5]+0.5+0.34*k+0.1,'glass2') for k in range(5)]+\
 [(OFF[6]+0.0,'air')]+[(OFF[6]+0.5+0.5*k,'tick') for k in range(7)]+[(OFF[6]+0.5+0.5*5,'glass'),(OFF[6]+0.5+0.5*6,'glass')]+\
 [(OFF[7]+0.0,'air'),(OFF[7]+0.5,'glass'),(OFF[7]+0.8,'glass2'),(OFF[7]+1.0,'airs'),(OFF[7]+1.7,'drop'),(OFF[7]+1.9,'chime')]
mix=np.zeros(int(TOTAL*SR)+SR*2)
for t0,name in EV:
    s=BANK[name].copy(); fl=min(len(s),int(0.15*SR)); s[-fl:]*=np.linspace(1,0,fl); st=int(t0*SR); mix[st:st+len(s)]+=s
mix=mix[:int(TOTAL*SR)]
# gentle fade out last 0.5s
fo=int(0.5*SR); mix[-fo:]*=np.linspace(1,0,fo)
st=np.stack([mix,mix],1).astype(np.float32); sf.write((str(GM_B) + '/mixB2_raw.wav'),st,SR)
print('events',len(EV),'total',TOTAL,'peak',np.abs(mix).max())
json.dump(dict(off=list(map(float,OFF)),total=float(TOTAL),events=[[round(float(a),2),b] for a,b in EV]),open((str(GM_B) + '/audioB2_info.json'),'w'))
