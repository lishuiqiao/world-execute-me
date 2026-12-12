"""Every edit must have one route. Test timing, geometric constraints and adjacent luma."""
from score import *
from direction import EDITS,starts
from construction import ribbon,L,slope,sinePoint
from spatial import abscissa
from navigating import ARCS,timing,camera
import math,sys

def analyse_animation(video):
    # Compute average absolute changes for every pair of successive frames.
    # Measures discontinuities without the cost of reading full-resolution RGB into memory.
    cmd=[FF,'-v','error','-nostdin','-xerror','-i',str(video),'-an','-vf','scale=160:90:flags=area,format=gray','-fps_mode','passthrough','-f','rawvideo','-']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
        previous=None;history=[];prev_mean=[]
        while True:
            row=proc.stdout.read(160*90)
            if not row:break
            current=np.frombuffer(row,np.uint8).astype('f')
            history.append(float(abs(current-previous).mean()) if previous is not None else 0)
            prev_mean.append(float(current.mean()))
            previous=current
        assert proc.wait()==0 and len(history)==12739
    cuts=sorted([(t,t-a,t+b,('continuous' if fx==12 else 'drawing')) for t,a,b,fx,s in timing()]+[(t,a,b,'travel') for a,t,b,n in ARCS])
    assert [m for m,_,_,_ in cuts]==starts[1:-1]
    assert all(q[2]<p[1] for q,p in zip(cuts,cuts[1:]))
    summary=[]
    for mid,a,b,how in cuts:
        center=round(mid*60)
        l=history[round(a*60):round(b*60)+1]
        peak=max(l)
        summary.append(dict(section=EDITS[len(summary)+1][2],time=mid,kind=how,
             delta_at_edit=round(history[center],3),max_delta=round(peak,3),peak_time=round((round(a*60)+l.index(peak))/60,4)))
    # Verify the displayed analytical constructions independently by finite differences.
    errors=[]
    for k in range(41):
        ps=np.array([ribbon(k/40,r)[:2] for r in np.linspace(-.5,.5,2049)])
        length=np.linalg.norm(np.diff(ps,axis=0),axis=1).sum()
        errors.append(abs(1-length/L))
    diffs=[]
    for t in np.linspace(37.1,40.69,81):
        x=abscissa(t);x1,y1=sinePoint(t,x-1e-5);x2,y2=sinePoint(t,x+1e-5)
        diffs.append(abs(slope(t)-(y2-y1)/(x2-x1)))
    assert max(errors)<1e-6 and max(diffs)<1e-6
    for i in range(len(ARCS)):
        for u in np.linspace(0,1,121):
            eye,F,R,B=camera(i,u)[0]
            a=np.array([F,R,B])
            assert np.allclose(a@a.T,np.eye(3))
    info=dict(frames=len(history),edits=len(cuts),camera_paths=len(ARCS),short_transitions=sum(c[3]=='drawing' for c in cuts),continuous_scene_changes=sum(c[3]=='continuous' for c in cuts),
              relative_arc_length_error=max(errors),tangent_error=max(diffs),
              dark_frames_between_intro_and_outro=sum(q<2. for q in prev_mean[20:-23]),
              max_adjacent_luma_change=max(history),max_luma_time=history.index(max(history))/60,
              transitions=summary)
    assert info['dark_frames_between_intro_and_outro']==0
    print({k:v for k,v in info.items() if k!='transitions'})
    print(sorted(summary,key=lambda x:-x['max_delta'])[:6])
    return info
if __name__=='__main__':
    video=(CACHE/'engraved.mp4') if 'draft' in sys.argv else ROOT/'DeepSeek-ASCII.mp4'
    out=analyse_animation(video)
    (video.parent/'continuity.json').write_text(json.dumps(out,indent=2),encoding='utf8')
