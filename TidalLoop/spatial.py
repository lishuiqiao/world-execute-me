"""Couple the typesetter to the GPU's world space. Lengths in local units, time in seconds."""
from ink import *
from score import ROOT,CACHE
import numpy as np,moderngl as gl
from PIL import Image
SURFACES={'current':6,'sine':1,'surface':2,'voltage':3,'interference':4,'deep':5,'horizon':6}
@lru_cache(512)
def params(name,t):
    k=SURFACES[name]
    if k==1:
        q=t-37.067
        grow=ease(.0,1.26,q);fall=ease(2.12,3.31,q)
        swing=grow*(1-.87*fall)
        return (960.,539.),(-.54*swing+.096*fall,.073+.57*swing,439.,.13),(q,.08+.96*swing,1.-.76*fall,1.)
    if k==2:
        q=t-40.706
        return (644.,493.),(.26*q,.68+.46*cos(q*1.48),353.,.16),(q,0.,0.,1.)
    if k==3:
        q=t-44.452
        return (960.,489.),(.27*cos(q*1.21),.38+.29*sin(q*1.72),433.,.10),(q,ease(45.88,46.33,t),ease(46.4,47.26,t),1.)
    if k==4:
        q=t-55.083
        return (960.,485.),(.39-.31*q,.77+.39*cos(q*1.45),476.,.125),(q,.81-.81*ease(.21,3.15,q),0.,1.)
    if k==5:
        q=t-133.612
        return (960.,510.),(-.45+.21*q,.88+.31*cos(1.1*q),499.,.122),(q,0.,0.,1.)
    if name=='current':
        q=t;size=.035+.965*ease(.04,1.42,q)
        return (960.,437.),(-.32+.24*q,.49,456.,.123),(q,size,-1.82+q*.939,1.)
    q=t-198.21;size=1-.989*ease(.1,6.7,q)
    return (960.,448.),(.42-.38*ease(0,6,q),.57,456.,.123),(-q,size,1.82-q*.52,.98-.86*ease(3.,7.,q))
def screen(name,t,x,y,z):
    (cx,cy),(a,b,r,p),_=params(name,t)
    h=x*cos(a)-y*sin(a);l=x*sin(a)+y*cos(a)
    s=r/(1-p*(l*cos(b)+z*sin(b)))
    return cx+s*h,cy+s*(l*sin(b)-z*cos(b))
def abscissa(t):
    q=t-37.067
    dest=(.5*pi+3.6*q-.84-4*pi)/4.8-.057*cos(q*4.)
    return mix(-1.53+.434*q+.182*sin(2.35*q),dest,ease(2.04,2.94,q))
def wave(x,t):return .4*sin(4.8*x-3.6*(t-37.067)+.84)
def gradX(x,t):return 1.92*cos(4.8*x-3.6*(t-37.067)+.84)
def sinePoint(t,x=None):
    if x is None:x=abscissa(t)
    return screen('sine',t,x,0.,wave(x,t))
def slope(t,x=None):
    # Project both point and derivative through the homogeneous camera and use
    # the quotient rule. Temporal motion of the camera must NOT affect this line.
    if x is None:x=abscissa(t)
    a,b,_,p=params('sine',t)[1]
    z=wave(x,t);m=gradX(x,t)
    H=x*cos(a);V=x*sin(a)*sin(b)-z*cos(b)
    D=1-p*(x*sin(a)*cos(b)+z*sin(b))
    dD=-p*(sin(a)*cos(b)+m*sin(b))
    return ((sin(a)*sin(b)-m*cos(b))*D-V*dD)/(cos(a)*D-H*dD)
def marker(name,t):
    _,_,(q,a,b,w)=params(name,t)
    if name=='sine':return sinePoint(t)
    if name=='surface':
        arg=26*ease(0,3.37,q)
        r=exp(-.116*arg)
        return screen(name,t,1.05*r*cos(arg+1.65*q),1.05*r*sin(arg+1.65*q),.89-1.69*r)
    if name=='voltage':
        x=-1.63+q
        i=sin(5.65*x-4.45*q)
        return screen(name,t,x,0,.49*mix(mix(i,abs(i),a),2/pi,b))
    if name=='interference':
        z=.192*(cos(30*a-7.4*q)/sqrt(1.+2*a)+cos(7.4*q))
        return screen(name,t,a,0.,z)
    if name=='current':
        ang=6.7*b-4*q
        return screen(name,t,b,.54*a*cos(ang),.54*a*sin(ang))
def section(u,d):
    t=d.t;red=d.red;p=d.white;blue=d.ice
    x=abscissa(t);X,Y=sinePoint(t)
    normal=gradX(x,t);th=slope(t)
    reveal=ease(37.73,39.13,t)
    for w,a in [(19,.08),(9,.13),(3.4,.91)]:
        u.draw(poly([sinePoint(t,i*.0091) for i in range(-200,201)]),None,fade(red,a),w)
    # Tangent plane at y=0. dz/dy=0 there. The central ruling carries the word.
    def P(s,v):
        return screen('sine',t,x+s,v,wave(x,t)+normal*s)
    length=(.32+1.08*ease(38.47,40.01,t))/sqrt(1+normal**2)
    depth=.44*reveal
    if depth>.002:
        u.draw(poly([P(length*j,depth*i) for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]],True),fade('4ffeff',.092*reveal))
        for j in range(-12,13):
            u.line(*P(-length,depth*j/12),*P(length,depth*j/12),fade(p,.29*reveal),1.13)
            u.line(*P(j/12*length,-depth),*P(j/12*length,depth),fade(red,.37*reveal),1.2)
    u.line(*P(-length,0),*P(length,0),p,2.46)
    u.text('z = A sin(kx − ωt) cos(ly)',130,883,44,p,'it',0)
    u.text('y = 0     /     x = '+f'{x:+.3f}',135,935,25,red,'mono',0)
    u.text('dz/dx = Ak cos(kx − ωt)',1775,880,37,p,'it',1)
    u.text(f'{normal:+.4f}',1772,936,31,red,'mono',1,2)
    if not d.voiced:u.text('ω² = c²(k² + l²)',950,189,77,p,'it')
@lru_cache(1)
def camera_log():
    return np.load(CACHE/'bending'/'camera.npy')
def bh_index(t):return int(min(300,max(0,round((t-113.4)*60))))
class Relief:
    def __init__(self,c,size):
        self.c=c
        self.tex=c.texture(size,4);self.tex.repeat_x=self.tex.repeat_y=False
        self.disk=c.texture((1920,1080),3);self.disk.repeat_x=self.disk.repeat_y=False
        self.fbo=c.framebuffer([self.tex],c.depth_renderbuffer(size))
        self.prog=c.program(vertex_shader=(ROOT/'relief.vert').read_text('utf8'),fragment_shader=(ROOT/'relief.frag').read_text('utf8'))
        self.dims=(365,161)
        i=np.arange(self.dims[0]*self.dims[1],dtype='u4').reshape(*self.dims[::-1])[:-1,:-1].ravel()
        w=self.dims[0]
        ids=np.stack((i,i+1,i+w,i+1,i+w+1,i+w),axis=1)
        self.va=c.vertex_array(self.prog,[],index_buffer=c.buffer(ids.tobytes()))
    def render(self,d):
        c=self.c;k=SURFACES.get(d.name,0)
        if 113.4<=d.t<=118.4 and d.name in ('loss','alone'):
            n=bh_index(d.t)
            from lens import plates
            src=plates()
            if src is None:
                with Image.open(CACHE/'bending'/f'ray-{n+1:04}.png') as im:self.disk.write(im.convert('RGB').tobytes())
            else:self.disk.write(src[n])
            self.disk.build_mipmaps(0,7);self.disk.use(5)
            return 7,tuple(camera_log()[n])
        if k:
            c.enable_only(gl.DEPTH_TEST)
            self.fbo.use();self.fbo.clear(depth=1)
            pivot,cam,state=params(d.name,d.t)
            for key,val in dict(pivot=pivot,cam=cam,state=state,kind=k,dims=self.dims).items():self.prog[key].value=val
            self.va.render(mode=gl.TRIANGLES)
            c.enable_only(0)
            self.tex.build_mipmaps(0,6)
        self.tex.use(5)
        return k,(0.,0.)
