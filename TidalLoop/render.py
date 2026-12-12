"""Resumable two-print pipeline. A worker owns its own GL contexts, a bounded
readback ring and up to two NVENC sessions. Publish only closed, checked parts."""
import os,time,sys,subprocess,math,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from contextlib import ExitStack
from film import Plotter,Score,lines,render
from score import FF,AUDIO,ROOT,CACHE
from duet import Planar
from overprint import BACKEND
from lens import fingerprint
from functools import lru_cache
FPS=60
WID=1920
HEI=1080
COUNT=12739
LEN=144
stage=converter=None
PRINTS={'lyric':'engraved.mp4','bare':'stripped.mp4'}
SINGLE=os.environ.get('TIDE_VERSION','both')
VERSIONS=tuple(PRINTS) if SINGLE=='both' else ('lyric' if SINGLE=='lyric' else 'bare',)
@lru_cache(1)
def edition():
    from hashlib import sha256
    tag=sha256(b'tidal-1080-60-dual-v4')
    tag.update(BACKEND.encode())
    generators=('cabinet causeway cetacean construction dialogue direction duet film halftone '
                'ink lens libretto manifold mechanism motifs navigating notation press render '
                'rhythm score spatial typecase umbra portrait whale overprint').split()
    assets=['orrery.npz','paths.npz','spectrum.npy','geodesics.npy']
    files=[ROOT/(n+'.py') for n in generators]+[ROOT/n for n in assets]
    for ext in ('*.vert','*.frag'):files.extend(sorted(ROOT.glob(ext)))
    files.append(CACHE/'bending'/'camera.npy')
    for path in files:
        source=path.read_bytes()
        # Muxing has no effect on the cached elementary streams.
        if path.name=='render.py':source=source.split(b'\ndef combine(',1)[0]
        tag.update(path.name.encode());tag.update(source)
    tag.update(fingerprint().encode())
    tag.update(json.dumps(lines,ensure_ascii=False).encode())
    tag.update(os.environ.get('TIDE_FONTS','C:/Windows/Fonts').encode())
    return tag.hexdigest()[:16]
def directory(version):return CACHE/edition()/version
def destination(version,n):return directory(version)/f'{n:03}.h264'
def encoder(tmp):
    # Planar already wrote limited-range Rec.709. Mark the *input* as well:
    # tagging only the stream can rematrix an unlabelled pipe from BT.601.
    return [FF,'-nostdin','-y','-hide_banner','-loglevel','error','-f','rawvideo',
        '-pix_fmt','yuv420p','-s',f'{WID}x{HEI}','-r',str(FPS),
        '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv','-i','pipe:0',
        '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
        '-an','-c:v','h264_nvenc','-preset','p4','-rc','constqp','-qp','15',
        '-qp_cb_offset','-4','-qp_cr_offset','-4','-bf','0','-g','30','-f','h264',str(tmp)]
def renderpart(n):
    global stage,converter
    start=n*LEN;end=min(COUNT,start+LEN)
    targets={v:destination(v,n) for v in VERSIONS}
    pending={v:p for v,p in targets.items() if not p.is_file() or p.stat().st_size<1024}
    if not pending:return n,'cached'
    if stage is None:
        stage=Plotter(WID,HEI)
        converter=Planar(stage)
    ts=time.monotonic()
    with ExitStack() as contexts:
        pipes={}
        for v,dst in pending.items():
            proc=subprocess.Popen(encoder(dst.with_suffix('.render')),stdin=subprocess.PIPE)
            pipes[v]=contexts.enter_context(proc)
        if len(pending)==2:
            converter.feed(stage,range(start,end),[p.stdin for p in pipes.values()])
        else:
            from duet import frames
            v,proc=next(iter(pipes.items()))
            for i in range(start,end):
                seq=frames(stage,i/FPS)
                fbo=next(seq)
                if v=='bare':fbo=next(seq,fbo)
                converter.put(fbo)
                proc.stdin.write(converter.pop())
        for p in pipes.values():p.stdin.close()
        for p in pipes.values():
            if p.wait()!=0:raise RuntimeError('Video encoder stopped')
    for v,dst in pending.items():dst.with_suffix('.render').replace(dst)
    return n,round(time.monotonic()-ts,2)
def makeparts():
    for v in VERSIONS:directory(v).mkdir(exist_ok=True,parents=True)
def produce(workers=3):
    makeparts()
    st=time.monotonic()
    jobs=sorted(range(math.ceil(COUNT/LEN)),key=lambda n:-sum(int(bool(Score(i/FPS).girl)) for i in range(n*LEN,min((n+1)*LEN,COUNT),12)))
    print('Edition',edition(),VERSIONS,'workers',workers,flush=True)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i,f in enumerate(as_completed([pool.submit(renderpart,n) for n in jobs])):
            print(i+1,'/',len(jobs),'part / seconds',f.result(),'elapsed',round(time.monotonic()-st,1),flush=True)
def combine(version, target=None):
    """Read the ordered H.264 segments as one seekable virtual file.
    The concat protocol takes bare file names; no shell parsing or absolute
    paths are involved. A failed mux must not replace a previous good master.
    """
    root=directory(version).resolve()
    chunks=[destination(version,i) for i in range(math.ceil(COUNT/LEN))]
    for p in chunks:
        if not p.is_file() or p.stat().st_size<1024:
            raise ValueError('Missing or incomplete segment: '+str(p))
    stream='concat:'+'|'.join(p.name for p in chunks)
    final=(Path(target) if target is not None else CACHE/PRINTS[version]).resolve()
    temp=final.with_name(final.stem+'.mux'+final.suffix)
    subprocess.run([FF,'-nostdin','-y','-loglevel','error','-r',str(FPS),'-f','h264','-i',stream,'-i',str(AUDIO.resolve()),
        '-map','0:v','-map','1:a','-c','copy','-movflags','+faststart','-metadata','title=Tidal Loop | world.execute(me);','-metadata','artist=Mili',
        str(temp)],check=True,cwd=root)
    temp.replace(final)
if __name__=='__main__':
    if 'join' not in sys.argv:produce(int(sys.argv[1]) if len(sys.argv)>1 else 3)
    for version in VERSIONS:combine(version)
