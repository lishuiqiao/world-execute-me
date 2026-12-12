"""Match two live computations across an edit, or travel in the actual model's coordinates."""
from ink import *
from score import ROOT
from press import QUAD,setu
import numpy as np
import moderngl as gl
# Seven camera takes, including the half-meridian at the ninth command.
# (start, edit, stop, 30 degree sector)
ARCS=[
 (14.29,14.97,16.98,1), (26.89,29.709,30.29,2),
 (57.98,59.223,59.68,4), (133.14,133.612,136.62,8),
 (146.04,147.66,148.04,9), (154.46,155.2,155.93,9.5),
 (191.68,192.16,195.37,11)]
# Cubic Bezier control poses. Azimuth offset, horizontal distance, height, aim,
# bank, horizontal and vertical axis shift (image heights), vertical explosion.
PATHS=[
 # The projected points acquire facets. Track right to leave space for the title.
 [( -35,14.3,4.35,2.55,  0,-.026,-.042,0),
  (  -5,11.9,6.35,2.70, -7,-.015,-.011,0),
  (  30,12.4,9.76,2.55,  2, .325,-.03,0),
  (  52,16.1,9.83,2.55,  4, .458,-.06,0)],
 # An approach at the height of the lantern, then a climbing pass through the coordinates.
 [(  41,15.0,2.20,2.73,  4, .066,-.083,0),
  (   8, 8.7,3.21,4.21,-11, .13, .024,0),
  ( -51, 4.0,6.59,5.28,-10,-.15,-.047,0),
  ( -92, 3.9,11.78,4.81, 4,-.24,-.05,0)],
 # The two ringing meridians continue the interference pattern nearly edge on.
 [( -74,10.62,2.66,2.51,-13,-.32,-.139,0),
  ( -44, 8.44,1.69,2.3,-10,-.22,-.088,.12),
  ( -11, 7.64,.39,2.43,  1, .21,-.041,.21),
  (  15, 9.96,1.17,2.76,  9, .36,-.04,.31)],
 # Slip below the island, sailing across the backs of the counter-rotating gears.
 [(  20,10.7,-1.68,-.52,-14,-.28,-.14,.41),
  (   3, 7.1,-4.86,-.76, -9,-.25,-.11,.61),
  ( -41, 1.6,-9.93,-.8, 12,.07,-.05,.36),
  ( -52, -.88,-13.93,-.5,24,.13,.32,.21)],
 # The mechanism separates along its axle as the first line is written.
 [( -48,17.6,10.05,2.0,8,.26,-.06,0),
  ( -26,14.2,8.74,2.1,7,.14,-.07,.46),
  (   6,11.7,5.52,2.2,0,.02,-.06,1.04),
  (  21,13.5,3.24,2.1,-6,-.07,-.03,1.14)],
 # Travel along the bridge's centre line then bank to its right, exposing the other side.
 [(  -4,25.5,4.44,1.92, 1,.019,-.054,0),
  (   2,18.4,3.24,2.02,-2,.067,-.018,0),
  (  28,14.35,3.76,2.50,-7,.159,-.054,0),
  (  69,15.11,5.22,2.08,-5,.284,-.034,0)],
 # Release. Keep going up and away as the island resolves back into starlight.
 [( -30,9.,4.56,4.4, -6,.304,.12,0),
  ( -13,9.29,6.96,2.82,-8,.12,.04,0),
  (  33,15.9,15.4,1.49,3,-.14,-.092,0),
  (  50,23.3,33.1,1.96,6,-.24,-.24,0)]]
# Internal cuts correspond to the next shot's action, not a cyclic choice. Each is
# (entrance, lead, tail, effect, direction). No second cut interrupts the counting shot.
CUES=[
 ('lens',.29,.24,1,1),('blueprint',.27,.37,1,-1),('dimension',.38,.34,4,1),
 ('tunnel',.49,.53,6,1),('beacon',.41,.58,8,-1),('circle',.34,.32,2,1),
 ('sine',.22,.33,3,-1),('surface',.22,.34,5,1),('voltage',.41,.44,5,-1),
 ('blind',.21,.28,9,1),('retro',.43,.48,7,-1),('interference',.33,.48,7,1),
 ('resonance',.26,.33,8,1),('contact',.28,.29,1,-1),('prison',.25,.32,6,-1),
 ('egg',.43,.41,2,-1),('tomato',.31,.29,4,1),('tabby',.31,.29,4,-1),
 ('proof',.35,.36,7,1),('pairs',.43,.51,10,-1),('clock',.28,.29,7,1),
 ('swap',.31,.31,10,1),('trance',.37,.42,6,1),('vibrations',.34,.39,8,-1),
 ('complete',.33,.37,5,-1),('loss',.38,.24,11,1),('alone',.25,.30,12,1),
 ('delete',.30,.32,1,1),('refuse',.33,.30,11,-1),('error',.13,.16,11,1),
 ('read',.52,.55,3,1),('recover',.57,.45,1,-1),('numbers',.12,.18,12,1),
 ('walk',.21,.28,12,-1),('pass',.29,.35,12,1),('wait',.27,.35,12,-1),
 ('hold',.30,.31,3,-1),('love',.51,.41,9,-1),('answer',.23,.24,0,1),
 ('formula',.34,.37,2,1),('eyes',.33,.36,1,-1),('horizon',.56,.61,3,1),
 ('last',.37,.37,0,1),('sleep',.15,.31,0,1)]
@lru_cache(1)
def timing():
    from direction import EDITS
    times={name:t for t,_,name in EDITS}
    return [(times[name],a,b,fx,sign) for name,a,b,fx,sign in CUES]
def window(d):
    for i,(a,m,b,_) in enumerate(ARCS):
        if a<=d.t<=b:return i,(d.t-a)/(b-a)
    return -1,0.
def match(t):
    for mid,pre,post,fx,sgn in timing():
        if fx!=12 and mid-pre<t<mid+post:
            # Cubic ease, velocity continuous across the sung onset.
            p=(t-mid+pre)/(pre+post)
            return mid,pre,post,fx,sgn,p
def nearby(d):
    m=match(d.t)
    return (m[5],m[4],m[3]) if m else (0.,0.,0)
def camera(i,p):
    # Parameter motion is deliberately still in progress at both edges of a take.
    u=.72*p+.28*ease(0,1,p)
    v=1-u
    c=np.array([v**3,3*v*v*u,3*v*u*u,u**3])@np.array(PATHS[i])
    az,D,z,focus,bank,dx,dy,travel=c
    axis=axes(.43+pi/6*ARCS[i][3]+radians(az),D,z,radians(bank),focus)
    return axis,(dx,dy),travel
def axes(yaw,D,z,bank,focus):
    R=np.array([cos(yaw),sin(yaw),0.]);N=np.array([sin(yaw),-cos(yaw),0.])
    eye=N*D+[0,0,z]
    F=np.array([0,0,focus])-eye;F/=np.linalg.norm(F)
    B=np.cross(F,R)
    return eye,F,R*cos(bank)+B*sin(bank),B*cos(bank)-R*sin(bank)

def labelAtlas(ctx):
    from direction import chapters
    buf=np.zeros((64*12,2048,4),np.uint8)
    surf=sk.Surface.MakeRasterDirect(sk.ImageInfo.MakeN32Premul(2048,768),buf)
    u=Ink(surf.getCanvas())
    for i,(_,name,title) in enumerate(chapters):
        y=64*i+44
        u.text(str(i+1).zfill(2)+'   /   '+title.upper(),23,y,36,'ffffff','mono',0,4)
        u.text(f'{i*30:03}.00°     •    θ = {i:02}π/6',777,y,34,'ffffff','mono',0,3)
        u.text('T I D A L    L O O P',1646,y,30,'ffffff','mono')
        u.star(2004,y-13,15,'ffffff')
    tex=ctx.texture((2048,768),4,buf);tex.build_mipmaps(0,5);tex.repeat_y=False
    return tex

class Navigation:
    def __init__(self,c,size):
        self.c=c;self.size=size
        shader=lambda f:(ROOT/f).read_text(encoding='utf8')
        self.atlas=labelAtlas(c)
        self.prog=c.program(vertex_shader=shader('orbital.vert'),fragment_shader=shader('orbital.frag'))
        self.comp=c.program(vertex_shader=QUAD,fragment_shader=shader('prism.frag'))
        self.quad=c.vertex_array(self.comp,[])
        src=np.load(ROOT/'orrery.npz')
        self.items=[];self.triangles=[]
        for i in range(22):
            vb=c.buffer(src[str(i)].astype('f').tobytes())
            self.triangles.append(vb)
            self.items.append(c.vertex_array(self.prog,[(vb,'3f 3f 1f','xyz','nrm','cid')]))
        self.obj=c.texture(size,4);self.obj.repeat_x=False;self.obj.repeat_y=False
        self.tmp=c.framebuffer([c.renderbuffer(size,4,samples=4)],c.depth_renderbuffer(size,samples=4))
        self.view=c.framebuffer([self.obj])
        self.final=c.framebuffer([c.texture(size,4)])
        self.obj.use(3);self.view.use();self.view.clear();self.obj.build_mipmaps(0,6)
        self.previous=c.texture(size,4);self.previous.repeat_x=self.previous.repeat_y=False
        self.old=c.framebuffer([self.previous])
        self.previous_spoken=c.texture(size,4)
        self.previous_spoken.repeat_x=self.previous_spoken.repeat_y=False
        self.old_spoken=c.framebuffer([self.previous_spoken])
        self.wash=c.program(vertex_shader=QUAD,fragment_shader=shader('passage.frag'))
        self.intercut=c.vertex_array(self.wash,[])
    def join(self,art,m,d,spoken=False):
        mid,pre,post,fx,sgn,p=m
        c=self.c;c.enable_only(0)
        (self.previous_spoken if spoken else self.previous).use(0);art.use(1)
        self.final.use()
        setu(self.wash,A=0,B=1,method=fx,signum=float(sgn),phase=p,t=d.t,strike=d.hit)
        self.intercut.render(vertices=3)
        return self.final
    def finish(self,art,d):
        c=self.c;i,p=window(d)
        if i<0:return None
        # Integrate three camera and mechanism positions over a 160 degree shutter.
        # The text plate stays crisp. No previous-frame feedback, even when seeking.
        from direction import Score
        self.final.use()
        self.final.clear()
        for delta,w in ((-.00294,.278),(0.,.444),(.00294,.278)):
            tick=Score(d.t+delta) if delta else d
            self.expose(art,tick,i,p+delta/(ARCS[i][2]-ARCS[i][0]),w)
        return self.final
    def expose(self,art,d,i,p,exposure):
        c=self.c
        a,mid,b,num=ARCS[i]
        approach=d.t<mid
        f=(d.t-a)/(mid-a) if approach else (b-d.t)/(b-mid)
        # Full 3D coverage is reached before the scene swap, independent of camera motion.
        k=(mid-a) if approach else (b-mid)
        f=ease(0,min(.98,1.14/k),f)
        axis,offset,travel=camera(i,p)
        cam=dict(eye=tuple(axis[0]),forward=tuple(axis[1]),rightward=tuple(axis[2]),down=tuple(axis[3]),shift=offset)
        c.enable_only(gl.DEPTH_TEST|gl.PROGRAM_POINT_SIZE)
        self.tmp.use();self.tmp.clear(0,0,0,0,depth=1.)
        P=self.prog
        setu(P,**cam,t=d.t,drive=d.hit,back=float(i==3),trip=i,ph=p)
        # While travelling under the movement, the escapement keeps its 3:1 ratio.
        def solid(j,model,cloud):
            spin=0;theta=0;z=0
            if 2<=j<=9:
                vel=[1.37,.55,-.39,.74,-.22,.38,-1.14,.22][j-2]
                spin=(j-2)*.78+d.t*vel
            if j in (3,4,5):
                theta=[1.19,.72,1.64][j-3]
                z=2.6
                if i==4:theta*=1-.8*travel
                z+=(j-3.7)*travel*1.62
            elif j in (6,7,8):z=(.24 if j==6 else -.58)-travel*(1.18 if j==6 else 2.98)
            elif j==9:z=travel*.57
            elif j in (1,2):z=travel*.68
            x=5.18 if j==8 else 0;y=0
            # Turn the free shore of the island towards the boarding ramp.
            if j==0 and i in (5,6):spin=-.82
            if j>=10:
                lane=9.5*pi/6+.43
                spin=lane+pi
                ar=(j-10)*2.69+2.27
                x=ar*sin(lane);y=-ar*cos(lane)
                z=.86
            setu(P,rot=(cos(theta),sin(theta),cos(spin),sin(spin)),place=(float(x),float(y),float(z)),part=j,particles=cloud)
            model.render(mode=gl.POINTS if cloud else gl.TRIANGLES)
        count=19 if i==5 else 22 if i==6 else 10
        for j,model in enumerate(self.items[:count]):solid(j,model,0)
        # Break up the same actual vertex set used in the visible shot.
        dust=(1-f) if i in (0,1,6) else 0.
        if .018<dust<.999:
            c.enable(gl.BLEND);c.blend_func=gl.ONE,gl.ONE
            setu(P,scatter=dust)
            for j,model in enumerate(self.items[:count]):solid(j,model,1)
        c.copy_framebuffer(self.view,self.tmp);self.obj.build_mipmaps(0,6)
        c.enable_only(0)
        c.enable(gl.BLEND);c.blend_func=gl.ONE,gl.ONE
        self.final.use();art.use(2);self.obj.use(3);self.atlas.use(4)
        setu(self.comp,**cam,exposure=exposure,picture=2,body=3,alphabet=4,t=d.t,drive=d.hit,flight=i,ph=p,amount=f,sector=num,into=int(approach))
        self.quad.render(vertices=3)
