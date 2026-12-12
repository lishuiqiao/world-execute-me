"""Inspect the *encoded* chroma planes of every frame. The orange control must fail."""
from score import FF,ROOT,CACHE
from pathlib import Path
import numpy as np, subprocess, re, json, sys
# In BT.709 a saturated warm orange has a negative blue difference
# and a positive red difference. Test them at the SAME encoded chroma sample.
CHECK=r'extractplanes=u+v[cb][cr];[cb]lut=y=lt(val\,119)*255[a];[cr]lut=y=gt(val\,135)*255[b];[a][b]blend=all_mode=darken,bbox=min_val=127'
def audit(src):
    info=subprocess.run([FF,'-hide_banner','-nostdin','-nostats','-xerror',*src,'-an','-vf',CHECK,'-filter_threads','6','-f','null','-'],capture_output=True,check=True)
    bb=[s for s in info.stderr.decode('utf8','replace').splitlines() if s.startswith('[Parsed_bbox') and 'n:' in s]
    flags=[s.split('pts_time:')[-1].split()[0] for s in bb if 'crop=' in s]
    return dict(frames=len(bb),warm_frames=len(flags),first_matches=flags[:6])
def control(c):
    return audit(['-f','lavfi','-i','color=c='+c+':s=960x540:r=1:d=1'])
def review(names):
    result={'test':'U < 119 and V > 135 on the same 4:2:0 sample, all frames','orange':control('orange'),'cyan':control('0x04faff')}
    assert result['orange']['warm_frames']==1 and result['cyan']['warm_frames']==0
    for name in names:
        result[name]=audit(['-i',str(ROOT/name)])
        assert result[name]['frames']>0
        print(name,result[name],flush=True)
    return result
if __name__=='__main__':
    result=review(sys.argv[1:] or ['DeepSeek-ASCII.mp4','DeepSeek-Linework.mp4','ASCII-Seek.mp4','ASCII-Base.mp4','ASCII-Preview.mp4','NoReply.mp4','Crossing.mp4'])
    if len(sys.argv)==1:(ROOT/'chroma.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    assert not any(r['warm_frames'] for n,r in result.items() if n.endswith('.mp4'))
