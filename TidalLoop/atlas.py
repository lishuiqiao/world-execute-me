"""Indexed scrub plates. Build directly from each final print. No ffmpeg needed at playback.
a/b 000..212    8 frames per second 480x270  1 second per page
a/b 500..526    2 frames per second 192x108  8 seconds per page
"""
from concurrent.futures import ThreadPoolExecutor
from collections import deque
from pathlib import Path
from PIL import Image
import subprocess, sys, time
from score import FF,ROOT

def encode(source,letter):
    out=ROOT/'strips'
    out.mkdir(exist_ok=True)
    w,h=480,270
    count=0
    fifo=deque()
    def save(img,key,q):
        path=out/f'{letter}{key:03}.webp'
        tmp=path.with_suffix('.part')
        img.save(tmp,'WEBP',quality=q,method=3)
        tmp.replace(path)
    def submit(img,i,q):
        fifo.append(pool.submit(save,img,i,q))
        if len(fifo)>=10:fifo.popleft().result()
    # Keep samples on multiples of 1/8s. The input is 60 fps, frame indices are
    # round(7.5*j). Use PTS on the 120 Hz clock so a half-frame tie rounds forward.
    vf=r"select='eq(mod(n,15),0)+eq(mod(n,15),8)',scale=480:270:flags=lanczos"
    cmd=[FF,'-hide_banner','-loglevel','error','-threads','4','-nostdin','-i',str(ROOT/source),
         '-an','-filter_threads','3','-vf',vf,'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
    with ThreadPoolExecutor(max_workers=5) as pool, subprocess.Popen(cmd,stdout=subprocess.PIPE) as stream:
        while True:
            raw=stream.stdout.read(w*h*3)
            if not raw:break
            if count%8==0:sheet=Image.new('RGB',(4*w,2*h),'#030d20')
            if count%64==0:fast=Image.new('RGB',(768,432),'#030d20')
            frame=Image.frombytes('RGB',(w,h),raw)
            sheet.paste(frame,((count%4)*w,(count%8//4)*h))
            if count%4==0:
                j=count//4%16
                fast.paste(frame.resize((192,108),Image.Resampling.LANCZOS),((j%4)*192,(j//4)*108))
            if count%8==7:submit(sheet,count//8,84)
            if count%64==63:submit(fast,500+count//64,81)
            count+=1
        if stream.wait():raise RuntimeError(source)
        assert count==1699,count
        if count%8:submit(sheet,count//8,84)
        if count%64:submit(fast,500+count//64,81)
        while fifo:fifo.popleft().result()
    print(letter,source,count,'frames',sum(i.stat().st_size for i in out.glob(letter+'*.webp')),'bytes',flush=True)

if __name__=='__main__':
    for src,key in [('DeepSeek-ASCII.mp4','a'),('DeepSeek-Linework.mp4','b')]:
        if len(sys.argv)==1 or key in sys.argv:encode(src,key)
