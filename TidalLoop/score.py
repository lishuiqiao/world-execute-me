"""Music is the only clock. Read only the independent audio and bilingual SRT."""
from pathlib import Path
import subprocess, os, json, re
import numpy as np
from functools import lru_cache
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parent
CACHE=Path(os.environ.get("TIDE_CACHE", ROOT/"cache"))
FF=imageio_ffmpeg.get_ffmpeg_exe()
AUDIO=next(ROOT.parent.glob("Mili*.m4a"))
SUB=next(ROOT.parent.glob("Mili*.srt"))
BPM=130.0
BEAT=60/BPM
def stamp(s):
    h,m,s=map(float,s.replace(',','.').split(':'))
    return round(h*3600+m*60+s,3)
def words():
    cues=[]
    for block in re.split(r'\n\s*\n',SUB.read_text(encoding='utf-8-sig').strip()):
        num,st,en,*cn=block.splitlines()
        a,b=map(stamp,st.split(' --> '))
        cues.append([a,b,en,(''.join(cn)).replace('带数','代数')])
    return cues
lines=words()
def analyse():
    CACHE.mkdir(exist_ok=True,parents=True)
    raw=subprocess.check_output([FF,'-v','error','-i',str(AUDIO),'-ar','24000','-ac','1','-f','f32le','-'])
    pcm=np.frombuffer(raw,np.float32)
    dur=len(pcm)/24000
    hop=200
    spec=np.lib.stride_tricks.sliding_window_view(np.pad(pcm,1024),2048)[::hop]
    w=np.hanning(2048).astype('f')
    amps=[]
    for start in range(0,len(spec),400):
        amps.append(abs(np.fft.rfft(spec[start:start+400]*w)))
    amp=np.concatenate(amps)
    onset=np.maximum(0,np.diff(np.log(1+amp),axis=0,prepend=0)).mean(axis=1)
    def norm(q):
        low,high=np.percentile(q,[3,98])
        return np.clip((q-low)/(high-low+1e-6),0,1)
    bands=[(30,155),(310,2700),(4100,10200)]+list(zip(np.geomspace(34,10500,33)[:-1],np.geomspace(34,10500,33)[1:]))
    power=[norm(np.sqrt((amp[:,int(a/11.71875):max(int(a/11.71875)+1,int(b/11.71875))]**2).mean(axis=1))) for a,b in bands]
    env=np.stack([*power[:3],norm(onset),*power[3:]],axis=-1)
    for i in range(1,len(env)):
        env[i]=env[i-1]+np.where(env[i]>env[i-1],.54,.17)*(env[i]-env[i-1])
    np.save(ROOT/'spectrum.npy',env.astype('f'))
    print('seconds',dur,'samples',env.shape,'beats',BEAT,'cues',len(lines))
    print('encoders',re.findall(r'.*nvenc.*',subprocess.check_output([FF,'-hide_banner','-encoders']).decode()))
if __name__=='__main__': analyse()
