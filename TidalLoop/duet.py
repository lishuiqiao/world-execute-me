"""Two prints in one pass. The 3D, letter halftone and line plates are identical.
The sung layer and diegetic dialogue have separately typeset alternatives."""
from film import Score,plate,ornaments,action
from navigating import match,window,ARCS
from press import QUAD,setu
from score import ROOT
from collections import deque
DIALOGUE={'lens','contact','loss','alone','read','recover','eyes','horizon'}
def alternate(s,d):
    if not d.voiced and d.name not in DIALOGUE:
        return False
    d.voiced=False;d.exchange=False
    s.u.c.clear(0)
    ornaments(s.u,d);action(s.u,d)
    s.present(d,*s.last_relief)
    return True

def frames(s,t):
    """Consume each framebuffer BEFORE resuming the generator. If a single
    framebuffer is yielded it is shared by both prints. No cross-frame state."""
    d=Score(t)
    cut=match(t)
    if cut is None:
        index,p=window(d)
        if index>=0:
            a,mid,b,_=ARCS[index]
            # All three 160-degree shutter samples are fully within the model.
            begin=a+min(.98*(mid-a),1.14)
            end=b-min(.98*(b-mid),1.14)
            if begin+.0031<=t<=end-.0031:
                yield s.nav.finish(s.art,d)
                return
        plate(s,d,True)
        yield s.nav.finish(s.art,d) if index>=0 else s.end
        if alternate(s,d):
            yield s.nav.finish(s.art,d) if index>=0 else s.end
        return
    mid,pre,post,fx,sgn,p=cut
    a=pre/(pre+post)
    prev=Score(mid-pre*max(.00005,(1.-p)**(1/a)))
    nxt=Score(mid+post*max(.00005,p**(1/(1-a))))
    plate(s,prev,True)
    s.ctx.copy_framebuffer(s.nav.old_spoken,s.end)
    changed=alternate(s,prev)
    if changed:s.ctx.copy_framebuffer(s.nav.old,s.end)
    plate(s,nxt,True)
    yield s.nav.join(s.art,cut,d,True)
    if alternate(s,nxt) or changed:
        yield s.nav.join(s.art,cut,d,not changed)

class Planar:
    """BT.709 4:2:0 on the rendering GPU. Bound each FIFO to a few frames.
    The next frame can run before the host reads the previous one."""
    def __init__(s,stage,slots=5):
        c=s.c=stage.ctx;w,h=stage.size
        assert w%2==0 and h%4==0
        s.p=c.program(vertex_shader=QUAD,fragment_shader=(ROOT/'planes.frag').read_text('utf8'))
        s.quad=c.vertex_array(s.p,[])
        s.surface=c.framebuffer([c.renderbuffer((w,h*3//2),components=1)])
        size=w*h*3//2
        s.spare=[c.buffer(reserve=size,dynamic=True) for _ in range(slots)]
        s.order=deque()
    def put(s,fbo):
        s.c.enable_only(0)
        fbo.color_attachments[0].use(14)
        setu(s.p,image=14)
        s.surface.use();s.quad.render(vertices=3)
        p=s.spare.pop()
        s.surface.read_into(p,components=1,alignment=1)
        s.order.append(p)
    def pop(s):
        p=s.order.popleft()
        raw=p.read()
        s.spare.append(p)
        return raw
    def feed(s,stage,indices,outputs):
        count=deque()
        def write():
            n=count.popleft()
            pixels=s.pop()
            outputs[0].write(pixels)
            outputs[1].write(s.pop() if n==2 else pixels)
        for i in indices:
            n=0
            for fbo in frames(stage,i/60):
                if not s.spare:write()
                s.put(fbo);n+=1
            count.append(n)
        while count:write()
