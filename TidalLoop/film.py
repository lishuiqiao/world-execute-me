"""Tidal Loop • a kinetic engraving. Main action is one evolving system of two signals."""
from direction import *
from motifs import seeds
import manifold
from cetacean import OCEAN,bead,RING_SHOTS,Orbit
from causeway import NAMES as PIER,pearl_position,progress
from spatial import marker,SURFACES
from construction import circlePearl,sinePoint,modes
def points(s,d):
    M=s.mesh;t=d.t;k=d.name;f=d.f;u=d.e;b=d.hit;h=d.q
    red=d.red;p=d.white;ice=d.ice
    x,y=960,444;C=None
    # Phase vector, angular sweep and pigment width respond to independent signals.
    a=t*1.37;tick=.5-.5*cos(d.beat*pi)
    def shape(m,x,y,R,z,phi,n=54,k=1,r=1):
        M(m,x,y,R,n,328,0,.44,z,phi,k)
        M(m,x,y,R,8,432,1,.87,z,phi,k)
        if r:M(m,x,y,R,3,412,2,.98,z,phi+.039,k)
        M(m,x,y,R,32,94,1,.79,z,phi,k,True,2.8)
    def obj(src,x,y,scale,tw,sc=0,col=1,opacity=.49):
        M(17,x,y,scale,col=col,w=opacity,tw=tw,px=2.66,src=src,scatter=sc)
    if k in manifold.KIND and k not in ('eyes','vibrations'):
        C=manifold.pearl(d)
        if k=='point':C=manifold.project(d,(cos(1.71*h),sin(1.71*h),0.))[:2]
        if k=='blueprint':C=manifold.project(d,(.795*cos(1.41*h),.795*sin(1.41*h),.79*d.e))[:2]
    elif k in SURFACES:
        C=marker(k,t)
        if k=='horizon':obj('bow',960,449,214,.2*cos(t),1-u,2,.64*u)
    elif k=='lens':
        M(1,560,435,409,87,256,0,.44,.48*u,t)
        M(1,560,435,410,3,403,2,.93,.48*u,t)
        C=(565+210*sin(h*1.75),405+125*cos(h*1.75))
    elif k=='dimension':
        M(16,931,466,481,col=1,tw=1.45*u,w=.54,src='beacon',px=2.45)
        M(16,931,466,528,col=0,tw=1.45*u,w=.31,src='tiny',px=2.14)
        M(16,931,466,457,col=2,tw=1.45*u,w=.39,src='brass',px=2.4)
        C=(931+423*cos(a),466+217*sin(a))
    elif k in OCEAN:
        C=bead(d)
    elif k=='tunnel':
        M(14,960+210*cos(a),444,365,137,213,0,.48,.6,a*2.1)
        M(14,960+210*cos(a),444,365,29,171,1,.67,.6,a*2.1)
        M(14,960+210*cos(a),444,365,51,101,2,.89,.6,a*2.1,points=True,px=2.88)
        C=(960+210*cos(a),444)
    elif k=='beacon':
        M(16,964,438,564+83*u,col=0,w=.53,tw=1.265-.73*u,px=2.6,src='tiny',scatter=1-u)
        M(16,964,438,523+83*u,col=1,w=.58,tw=1.265-.73*u,px=2.5,src='beacon',scatter=ease(.69,1,f))
        M(16,964,438,501+90*u,col=2,w=.46,tw=1.265-.73*u,px=2.5,src='brass',scatter=ease(.69,1,f))
    elif k=='circle':C=circlePearl(t)
    elif k=='blind':
        shape(8,x,444,412+46*b,.76*sin(3*h),-t*4.2,53)
        M(1,x,444,501,19,327,2,.6,.62*cos(3*h),t*2.4)
    elif k=='retro':
        M(16,628,470,396,col=1,tw=.67*cos(h),w=.65,src='brass',px=2.2)
        M(16,628,470,313,col=0,tw=.67*cos(h),w=.55,src='brass',px=2.1,f=-t)
        M(20,628,470,222,17,285,2,.75,.5,t,k=12)
        C=(628+271*cos(-t*3),470+271*sin(-t*3))
    elif k=='vibrations':
        angle=.47+.61*cos(1.72*h)
        for tone,alpha,px,size in ((0,.54,2.74,326),(1,.86,2.01,326),(2,.68,2.95,330)):
            M(21,x,479,size,263,273,tone,alpha,angle,h,modes(t),points=True,px=px)
    elif k=='lobe':
        for n in range(2):
            M(18,1323,425,333*(1+n*.031),col=1+n,w=1.0-.22*n,tw=.26*cos(a)+n*.027,f=t*1.82+n*2.89)
        C=(1323+203.13*sin(2*t),423+153.18*cos(3*t))
    elif k=='resonance':shape(1,662,430,401,.52*sin(h*1.72),t*3,71)
    elif k=='contact':
        g=ease(66.81,68.27,t)
        X=580+38*g;R=289+44*g
        # Two focus points coincide with the emitted and received signal.
        for sign in (-1,1):
            M(23,X,442,R,54,376,0,.78,tw=sign,f=h)
        M(23,X,442,R,21,350,2,.93,tw=-1.,f=h)
        M(23,X,442,R,39,171,1,.91,tw=1.,f=h,points=True,px=2.32)
        tilt=-.13+.1*sin(h)
        C=(X+R*cos(tilt),442+R*sin(tilt))
    elif k in ['egg','tomato','tabby']:
        X=1245 if k!='tomato' else 658
        M(10,X,478,461,19,230,2,.55,.11*sin(t),t,points=True,px=2.38)
        from cabinet import legend
        C=legend(k,t,a,.938)[:2]
    elif k=='pairs':
        for sign in [-1,1]:
            X=960+384*sign*cos(u*pi)
            shape(4,X,444,318,sign*.45*cos(a),t+sign,29,r=sign==1)
    elif k=='loss':
        n=min(5,max(0,d.i-70))
        sag=ease(110.86,114.29,t)
        view=.83+.2*sag;light=1.-ease(113.42,114.99,t)
        M(22,960,396-247*sag,476,81,436,0,.99*light,view,h,sag)
        M(22,960,396-247*sag,476,63,341,0,.83*light,-view,h,sag)
        M(22,960,396-247*sag,476,17,360,2,.71*light,view,h,sag)
        M(22,960,396-247*sag,476,55,149,1,.92*light,-view,h,sag,True,2.1)
        M(19,960,441,459,27,385,1,.54*light,.3,t,k=.18*n)
        M(19,960,441,459,7,345,2,.68*light,.1,t+.5,k=.18*n)
        off=ease(113.65,115.55,t)
        C=(989+157*n+64*d.press+520*off,445+36*sin(a)-291*off)
    elif k=='alone':
        M(10,x,415,404,18,135,0,.31,.54,t,points=True,px=1.96,scatter=u)
    elif k=='delete':
        M(19,960,451,535,36,190,2,.5,.37,t,k=1-u,points=True,px=2.7)
    elif k in PIER:
        C=pearl_position(d)
        if k=='rewrite':
            n=d.i-86
            f0=sat(d.phrase/(d.word[1]-d.word[0]))
            birth=ease(-.02,.19,f0)
            fly=ease(.48,.99,f0)
            from causeway import writing_head
            head=writing_head(d)
            X=mix(1394,head[0],fly);Y=mix(325,head[1],fly)-98*sin(fly*pi)
            rad=(175+14*b)*(.23+.77*birth)*(1-fly)
            mem=[1,2,3,7,'egg','tomato','tabby',18][n]
            if type(mem)==int:
                if mem==18:M(18,X,Y,rad,col=1,w=1.36,tw=.21*sin(a),f=t*1.82)
                else:shape(mem,X,Y,rad,.4*sin(a),t,37)

    elif k=='eyes':
        C=(1223+771*ease(189.7,192.12,t),392-342*ease(189.7,192.12,t))
    elif k in ('last','sleep'):
        scatter=ease(209.86,210.65,t) if k=='sleep' else .15*(1-u)
        obj('bow',960,408,125,-.27,scatter,1,.23*(1-.76*scatter))
        if k=='sleep' and t>=210.06:
            v=ease(210.06,210.83,t)
            M(0,960,533,466,23,383,0,.12*v,.14,t,.28*v)
    if k=='sleep' and t>=211.01:
        s=ease(211.01,212.15,t)
        C=(1386-792*s,572-103*s)
    if C:d.cursor=C

class TrackOnly:
    # Measure the same closed-form flight path. Never read a previous video frame.
    def mesh(self,*args,**kwargs):pass
@lru_cache(350)
def position(t):
    d=Score(t)
    points(TrackOnly(),d)
    return d.name,d.cursor
def tail(d):
    line=[d.cursor]
    for j in range(1,22):
        t=round(d.t-j/60,5)
        if t<0:break
        k,p=position(t)
        if p is None or (k!=d.name and not (k in PIER and d.name in PIER)) or math.dist(p,line[-1])>88:break
        line.append(p)
    return line

from notation import ornaments,action
def plate(s,d,perform):
    t=d.t
    d.exchange=perform
    d.voiced=perform and d.i>=0 and d.i!=11 and d.word[0]<=t<d.word[1]
    s.start(d)
    points(s,d)
    if d.cursor:d.path=Orbit(d).trail() if d.name in RING_SHOTS else tail(d)
    ornaments(s.u,d);action(s.u,d)
    s.compose(d)
def render(s,t,perform=True):
    from navigating import match
    d=Score(t)
    cut=match(t)
    if cut is None:
        plate(s,d,perform)
        return s.read(s.nav.finish(s.art,d))
    mid,pre,post,fx,sgn,p=cut
    # A continuously sampled outgoing exposure slows towards (but never crosses)
    # its endpoint. The next one accelerates out, with zero drift outside the cut.
    a=pre/(pre+post)
    u=1-p
    t0=mid-pre*max(.00005,u**(1/a))
    t1=mid+post*max(.00005,p**(1/(1-a)))
    plate(s,Score(t0),perform)
    s.ctx.copy_framebuffer(s.nav.old,s.end)
    plate(s,Score(t1),perform)
    return s.read(s.nav.join(s.art,cut,d))
def samples(times,w=480,cols=3,name='proof.jpg'):
    s=Plotter(w,w*9//16)
    sw,sh=s.size
    out=Image.new('RGB',(sw*cols,sh*((len(times)+cols-1)//cols)))
    for i,t in enumerate(times):
        out.paste(Image.frombytes('RGBA',s.size,render(s,t)),(i%cols*sw,i//cols*sh))
    out.save(CACHE/name,quality=94)
if __name__=='__main__':
    samples([a*.53+b*.47 for a,b in zip(starts,starts[1:])],320,4)
