"""Parity suite for the production renderer. No network, no external video."""
from duet import frames,Planar
from film import Plotter,render,Score,starts,CACHE
from score import ROOT
from navigating import ARCS,timing
import sys,json,numpy as np, time
def yuv(raw,w,h):
    data=np.frombuffer(raw,dtype=np.uint8).reshape(h,w,4)[:,:,:3].astype('f')/255
    r,g,b=data.transpose(2,0,1)
    y=.2126*r+.7152*g+.0722*b
    def down(plane):
        return 128+224*plane.reshape(h//2,2,w//2,2).mean((1,3))
    return np.concatenate([v.ravel() for v in (16.+219.*y,down((b-y)/1.8556),down((r-y)/1.5748))]).round().astype(np.int16)
def test(width):
    h=width*9//16;stage=Plotter(width,h);x=Planar(stage)
    samples=[a*.515+b*.485 for a,b in zip(starts,starts[1:])]
    samples.extend(e[0] for e in timing() if e[3]!=12)
    samples.extend(a*.24+b*.76 for a,_,b,_ in ARCS)
    samples.extend([0.,4.58,17.47,29.15,35.67,68.47,110.91,115.67,116.45,125.32,140.66,142.94,145.12,154.71,161.48,190.17,191.25,192.03,202.5,212.30])
    worst=0;worstMean=0.;unique=0;bad=[]
    for j,t in enumerate(samples):
        # Compute a reference independently for each print and copy it off the GPU.
        truth=[bytes(render(stage,t,f)) for f in (True,False)]
        measured=[]
        for fbo in frames(stage,t):
            frame=bytes(stage.read(fbo));measured.append(frame)
            if j%4==0:
                x.put(fbo);raw=np.frombuffer(x.pop(),dtype='u1')
                delta=abs(raw-yuv(frame,width,h))
                worst=max(worst,int(delta.max()));worstMean=max(worstMean,float(delta.mean()))
        unique+=len(measured)
        if len(measured)==1:measured*=2
        for i,(a,b) in enumerate(zip(truth,measured)):
            if a!=b:
                delta=abs(np.frombuffer(a,dtype='u1').astype('i2')-np.frombuffer(b,dtype='u1'))
                bad.append([Score(t).name,round(t,5),i,int(delta.max()),round(float(delta.mean()),4)])
        if j%25==24:print('Parity',j+1,len(bad),flush=True)
    result=dict(size=[width,h],frames=2*len(samples),unique=unique,differences=bad,conversion_max=worst,conversion_mean_max=worstMean)
    (CACHE/f'comparison-{width}.json').write_text(json.dumps(result,indent=2))
    print(result,flush=True)
    assert not bad and worst<=1 and worstMean<.06
    if width==1920:(ROOT/'comparison-1920.json').write_text(json.dumps(result,indent=2),encoding='utf8')
if __name__=='__main__':test(1920 if 'full' in sys.argv else 640)
