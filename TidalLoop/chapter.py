"""Full-resolution excerpts of chapters VIII and X from the 60 fps print."""
from score import *
from PIL import Image
def extract():
    path=ROOT/'DeepSeek-ASCII.mp4'
    excerpts={ROOT/'NoReply.mp4':(110,9),ROOT/'Crossing.mp4':(147,19)}
    # Closed one-second GOPs allow exact cuts without recompressing video.
    for part,(start,duration) in excerpts.items():
        fades=f'afade=t=in:st=0:d=0.03,afade=t=out:st={duration-.065:.3f}:d=0.065'
        subprocess.run([FF,'-nostdin','-y','-loglevel','error','-ss',str(start),'-i',str(path),'-t',str(duration),
                     '-frames:v',str(duration*60),'-c:v','copy','-af',fades,
                     '-c:a','aac','-b:a','192k','-movflags','+faststart',str(part)],check=True)
    def frame(t):
        q=subprocess.check_output([FF,'-v','error','-ss',str(t),'-i',str(path),'-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'])
        return Image.frombytes('RGB',(1920,1080),q)
    frame(116.7167).save(ROOT/'NoReply.jpg',quality=96,subsampling=0)
    # Left/right pairs give a cause and its consequence without labels or extra artwork.
    sheet=Image.new('RGB',(1922,540*3+4),'#0b1b38')
    for j,t in enumerate([6.04,18.6,113.52,116.6833,163.63,190.39]):
        pic=frame(t).resize((960,540),Image.Resampling.LANCZOS)
        sheet.paste(pic,(962*(j%2),542*(j//2)))
    sheet.save(ROOT/'Echoes.jpg',quality=95,subsampling=0)
    # Two complete frames, then three equal detail windows. These are taken
    # from the 60 fps release after encoding, not from intermediate artwork.
    details=Image.new('RGB',(1924,1184),'#0c2859')
    for i,t in enumerate((5.98,18.48)):
        pic=frame(t).resize((960,540),Image.Resampling.LANCZOS)
        details.paste(pic,(i*964,0))
    for i,(t,x) in enumerate(((75.71,1284),(79.61,645),(83.18,1265))):
        pic=frame(t).crop((x-487,0,x+487,974)).resize((640,640),Image.Resampling.LANCZOS)
        details.paste(pic,(i*642,544))
    details.save(ROOT/'Details.jpg',quality=97,subsampling=0)
    for item in [*excerpts,ROOT/'ASCII-Preview.mp4']:
        res=subprocess.run([FF,'-nostdin','-hide_banner','-nostats','-xerror','-progress','pipe:1','-i',str(item),'-f','null','-'],capture_output=True,check=True)
        dur=re.findall(r'Duration: (\S+),',res.stderr.decode('utf-8','replace'))[0]
        count=int(re.findall(r'frame=(\d+)',res.stdout.decode())[-1])
        if item in excerpts:assert count==60*excerpts[item][1]
        print(item.name,dur,count,flush=True)
if __name__=='__main__':extract()
