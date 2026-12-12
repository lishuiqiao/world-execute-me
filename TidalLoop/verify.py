"""Decode all frames, check muxing and compare the original encoded AAC packets."""
from score import ROOT,CACHE,FF,AUDIO
import subprocess, re, json,hashlib,struct
from PIL import Image
def header(path):
    """A user should not have to fetch the movie before the player can seek."""
    boxes=[]
    with path.open('rb') as f:
        while len(boxes)<24:
            raw=f.read(8)
            if not raw:break
            n,kind=struct.unpack('>I4s',raw);extra=0
            if n==1:n=struct.unpack('>Q',f.read(8))[0];extra=8
            boxes.append(kind.decode('ascii'))
            if n<8 or kind==b'mdat':break
            f.seek(n-8-extra,1)
    assert 'moov' in boxes and boxes.index('moov')<boxes.index('mdat')
    return boxes
def strips():
    count=size=0
    for v in 'ab':
        for i in [*range(213),*range(500,527)]:
            path=ROOT/'strips'/f'{v}{i:03d}.webp'
            with Image.open(path) as im:
                assert im.format=='WEBP' and im.size==((768,432) if i>=500 else (1920,540))
                im.load()
            size+=path.stat().st_size;count+=1
    return dict(pages=count,bytes=size)
def seconds(s):
    h,m,s=map(float,s.split(':'));return h*3600+m*60+s
def audio(path):
    return subprocess.check_output([FF,'-v','error','-i',str(path),'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-']).decode().strip()
def verify():
    original=audio(AUDIO)
    result={}
    for name in ('DeepSeek-ASCII.mp4','DeepSeek-Linework.mp4','ASCII-Seek.mp4','ASCII-Base.mp4'):
        path=ROOT/name
        if not path.exists():raise FileNotFoundError(path)
        proc=subprocess.run([FF,'-nostdin','-hide_banner','-nostats','-xerror','-progress','pipe:1','-i',str(path),'-map','0:v:0','-map','0:a?','-fps_mode','passthrough','-f','null','-'],capture_output=True,check=True)
        meta=proc.stderr.decode('utf8','replace');progress=proc.stdout.decode()
        frame=int(re.findall(r'frame=(\d+)',progress)[-1])
        hdr=next(line for line in meta.splitlines() if 'Video: h264' in line).strip()
        duration=re.findall(r'Duration: (\S+),',meta)[0]
        has_sound=name in ('DeepSeek-ASCII.mp4','DeepSeek-Linework.mp4')
        if has_sound:
            assert audio(path)==original
            assert '1920x1080' in hdr and '60 fps' in hdr and frame==12739
        else:
            assert 'Audio:' not in meta and '960x540' in hdr and '30 fps' in hdr and frame in (6369,6370)
        assert abs(seconds(duration)-frame/(60 if has_sound else 30))<.045
        assert 'yuv420p' in hdr and 'bt709' in hdr
        with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
        result[name]=dict(bytes=path.stat().st_size,sha256=sha,initial_boxes=header(path),video=hdr,decoded_frames=frame,duration=duration,original_audio=original if has_sound else None)
        print(name,result[name],flush=True)
    result['scrub_atlas']=strips()
    print('Scrub pages',result['scrub_atlas'],flush=True)
    (ROOT/'verification.json').write_text(json.dumps(result,indent=2),encoding='utf8')
if __name__=='__main__':verify()
