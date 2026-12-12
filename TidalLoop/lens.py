"""Camera background and source transport for the loss.
M, G and c are 1. Only escaping geodesics see the distant sky. The Cycles
accretion images themselves are computed separately in umbra.py.
"""
import os,hashlib,json
import numpy as np
from functools import lru_cache
from score import ROOT,CACHE
from PIL import Image

def deflection(dx=.003,n=8192):
    # The unit below is the impact parameter divided by 3 sqrt(3). Resolve the
    # exterior critical curve logarithmically instead of interpolating across it.
    b=np.sqrt(27.)*(1.+np.exp(np.linspace(-10.,5.,n)))
    u=np.zeros(n);v=1/b
    theta=np.zeros_like(b)
    h=dx
    def a(x):return (3*x-1)*x
    for i in range(int(17/dx)):
        p=a(u)
        q=a(u+.5*h*v)
        r=a(u+.5*h*(v+.5*h*p))
        s=a(u+h*(v+.5*h*q))
        step=h*(v+h*(p+q+r)/6.)
        v=v+(h/6.)*(p+2*q+2*r+s)
        hit=(u+step<=0.)&(theta==0)&(v<0.)
        theta[hit]=h*(i-u[hit]/step[hit])
        u+=step
        u[theta>0]=0;v[theta>0]=0
        if theta.min()>0:break
    assert theta.min()>np.pi and np.all(np.diff(theta)<0)
    return theta-np.pi

@lru_cache(2)
def angles():
    p=ROOT/'geodesics.npy'
    return np.load(p) if p.exists() else deflection().astype('f')
def bake():
    table=deflection()
    hi=deflection(.0015,512)
    other=deflection(.003,512)
    err=np.max(abs(other-hi))
    assert err<1e-5
    np.save(ROOT/'geodesics.npy',table.astype('f'))
    print('escape angles',table.min(),table.max(),'rad ; step refinement drift',err,flush=True)

@lru_cache(1)
def sequence():
    src=CACHE/'bending'
    return tuple(src/f'ray-{i+1:04}.png' for i in range(301))
def fingerprint():
    h=hashlib.sha256(b'cycles:rgb8:1920x1080:301:v1')
    for f in sequence():
        st=f.stat()
        h.update(f'{st.st_size}/{st.st_mtime_ns}'.encode())
    return h.hexdigest()[:16]
def prepare():
    # A single sequential read of the Cycles plates. Both prints, all worker
    # processes, and the interactive offline preview share the read-only mapping.
    name=f'optics-{fingerprint()}.rgb'
    out=CACHE/name;tmp=out.with_suffix('.part')
    size=301*1920*1080*3
    if not out.exists() or out.stat().st_size!=size:
        with open(tmp,'wb') as f:
            for p in sequence():
                with Image.open(p) as im:
                    assert im.size==(1920,1080)
                    f.write(im.convert('RGB').tobytes())
        assert tmp.stat().st_size==size
        tmp.replace(out)
    print('loss plate cache',name,flush=True)
@lru_cache(1)
def plates():
    f=CACHE/f'optics-{fingerprint()}.rgb'
    return np.memmap(f,mode='r',dtype='u1',shape=(301,1080,1920,3)) if f.exists() else None

if __name__=='__main__':
    bake();prepare()
