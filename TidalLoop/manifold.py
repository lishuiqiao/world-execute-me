"""Independent mathematical studies. A point, camera, and ribbon description
is shared by the typesetter, interactive probes and the depth pass."""
from ink import *
from press import setu
from score import ROOT
import moderngl as gl
import numpy as np
KIND={'blueprint':1,'point':2,'swap':3,'trance':4,'complete':5,
      'refuse':6,'error':6,'love':7,'answer':7,'formula':7,'eyes':7,
      'clock':8,'vibrations':9,'proof':10,'prison':11}
@lru_cache(32768)
def radius(x,y,z=0.):
    # Solve F=0 along a ray in scaled coordinates (X, Y, 3 Z/2).
    # F = (X²+Y²+9 Z²/4-1)³ - (X²+9 Z²/80) Y³
    k=(x*x+.05*z*z)**(1/3)*y
    lo=.4;hi=1.94
    for _ in range(16):
        m=(lo+hi)*.5
        if m*m-1<k*m**(5/3):lo=m
        else:hi=m
    return .5*(lo+hi)
@lru_cache(1)
def meridian():
    # Dense periodic sampling, with symmetry axes explicit at the two cusps.
    p=np.linspace(0,tau,32769)
    x,y=np.sin(p),np.cos(p)
    k=np.cbrt(x*x)*y
    lo=np.full_like(p,.4);hi=np.full_like(p,1.94)
    for i in range(24):
        m=.5*(lo+hi);lt=m*m-1 < k*m**(5/3)
        lo=np.where(lt,m,lo);hi=np.where(lt,hi,m)
    return (.5*(lo+hi)).tolist()
def heart_radius(a):
    f=(a%tau)*(32768/tau)
    idx=min(32767,int(f))
    if idx%16384 in (0,1,16382,16383):return radius(sin(a),cos(a))
    values=meridian()
    return mix(values[idx],values[idx+1],f-idx)
def cardiac(a,scale=1.):
    x,y=sin(a),cos(a)
    r=heart_radius(a)*scale
    return x*r,y*r-.145*scale,0.
def strip(a,v):
    r=.882+v*cos(.5*a)
    return r*cos(a),r*sin(a),v*sin(.5*a)
def xyz(k,s):
    if k=='complete':
        return .93*sin(3*s),.74*sin(2*s+.8),.51*cos(5*s)
    if k=='swap':return strip(s,.294)
    if k in ('love','formula','eyes','answer'):return cardiac(s)
    return cos(s),sin(s),0.
def camera(d):
    t=d.t;f=d.f;k=d.name;q=d.q;v=d.e;p=d.recoil
    if k=='blueprint':return (1302,457,332),(.72*t,-.53+.21*sin(q*1.86),.165+.19*sin(q)),(.14+v*.86,v,q,p)
    if k=='point':return (641,471,354),(q*.86,.4*sin(1.9*q)-.13,.13*cos(q*.91)),(v,.0,q,p)
    if k=='swap':return (1296,461,307),(.61*sin(1.22*q-.86),1.05+.28*cos(q*2.32),.26*q-.46),(.0,v,q,p)
    if k=='trance':return (960+115*sin(t*1.55),478,389),(sin(1.55*q)*.32,.62*(1.-v),-q*1.26),(.0,v,q,p)
    if k=='complete':return (624,464,348),(.85*(1-v)+.135*sin(3.*q),.18*cos(q*1.42),-.36+.58*v),(ease(.08,.83,f),v,q,p)
    if k in ('refuse','error'):
        dur=t-125.708
        return (961,502,372),(.32*sin(.8*dur),.91+.16*cos(2.17*dur),-.21+.09*dur),(
            ease(131.06,133.44,t),.087+.23*ease(131.3,132.78,t),dur,p)
    if k in ('love','answer','formula','eyes'):
        scale=1.+.061*p+.022*d.lo
        if k=='love':return (961,462,289*scale),(-1.23*(1.-v)+.15*sin(2.5*q),.36*cos(1.64*q),.053*sin(t)),(0.,0.,q,p)
        if k=='answer':return (960,388,256*scale),(.84*sin(q*1.05),.24*cos(q),-.2*sin(q)),(1.,.11+.89*v,q,p)
        if k=='formula':return (1282,460,307*scale),(.79*(1-ease(.22,2.77,q)),.156*cos(1.26*q)*(1-v),0.),(2.,1.-ease(1.48,3.72,q),q,p)
        return (1481,427,217*scale),(.16*sin(t*1.97),.135*sin(q*1.5),.14*cos(q)),(3.,v,q,p)
    if k=='clock':return (960,457,359),(.09*sin(1.16*q),.18*cos(q*1.65),-.042*sin(t)),(f,v,q,p)
    if k=='vibrations':
        from construction import modes
        return (960,479,326),(0.,-.47-.61*cos(1.72*q),-.65-.22*q),(modes(t),v,q,p)
    if k=='proof':return (966,465,277),(q*.56,-.41+.24*sin(q*1.38),.13*q),(v,f,q,p)
    return (960,462,303),(q*.8,.31+.23*sin(1.8*q),q*.19),(v,f,q,p)
def project(d,P):
    (X,Y,s),(a,b,c),_=camera(d)
    x,y,z=P
    if d.name=='vibrations':
        x,y=x*cos(c)-y*sin(c),x*sin(c)+y*cos(c);c=0
    x,z=x*cos(a)-z*sin(a),z*cos(a)+x*sin(a)
    y,z=y*cos(b)-z*sin(b),z*cos(b)+y*sin(b)
    x,y=x*cos(c)-y*sin(c),y*cos(c)+x*sin(c)
    depth=1./max(.1,1-(.245 if d.name=='vibrations' else .195)*z)
    return X+s*x*depth,Y-s*y*depth,depth
def pearl(d):
    k=d.name;t=d.t;q=d.q
    if k=='swap':
        return project(d,strip(2*pi*d.e,.293))[:2]
    if k in ('love','formula','answer'):
        return project(d,cardiac(.4+q*1.81,1.012))[:2]
    if k=='complete':return project(d,xyz(k,2*pi*d.f))[:2]
    if k=='trance':
        a=3.63*q
        return 960+299*cos(a)*(1.-.78*d.e),466+248*sin(a)*(1.-.78*d.e)
    if k=='clock':return project(d,(1.07*sin(d.f*tau),1.07*cos(d.f*tau),.1))[:2]
    if k in ('refuse','error'):
        r=.83-.63*ease(126.77,131.32,t)
        a=t*2.38
        return project(d,(r*cos(a),r*sin(a),.28/r-.51))[:2]
    return None
def annotate(u,d):
    t=d.t;k=d.name;f=d.f;p=d.white;r=d.red;z=d.ice
    if k=='swap':
        for j in (1,-1):
            a=d.e*tau
            x,y,depth=project(d,strip(a,.29*j))
            angle=sin(a)*14
            with u.at(x,y-22,depth,angle):
                tx='S' if j>0 else 'M'
                u.glow(0,-31,109,'072b74',.92)
                u.text(tx,0,0,76,'032047','it',.5,0,5)
                u.text(tx,0,0,76,r if j>0 else p,'it')
        u.text('u(θ + 2π) = −u(θ)',1252,921,32,p,'it')
    elif k=='complete':
        g=ease(.08,.83,f)
        u.text('x = .93 sin(3s)     y = .74 sin(2s + φ)',614,899,30,p,'it')
        u.text('Δφ = '+f'{(1.-g)*.91:+.4f}',618,937,20,r,'mono',.5,2)
    elif k in ('refuse','error'):
        q=1-ease(126.,131.28,t)
        opacity=1.-ease(131.73,132.68,t)
        u.text('f(z) = 1 / z',138,132,49,fade(p,opacity),'it',0)
        u.text('z = '+f'{q:0.4f}',143,213,24,fade(r,opacity),'mono',0)
        u.text('undefined' if q<.001 else f'|f(z)| = {1/q:.3f}',1784,922,33,r,'mono',1)
    elif k=='answer':
        u.text('z = '+f'{.49*cos(d.q*1.59):+.3f}',1517,839,26,r,'mono')
    elif k=='formula':
        u.text('z = 0    /    SECTION',1288,919,23,r,'mono',.5,2)
    elif k=='blueprint':
        q=.14+d.e*.86
        u.text('PROJECT    /    '+f'{q:.3f}',1299,911,22,r,'mono',.5,2.8)
    elif k=='point':
        count=min(4096,max(0,math.ceil(4096*(d.e+.08)/.87)))
        u.text('N = '+f'{count:04d}',638,929,26,p,'mono',.5,2)
    elif k=='trance':
        u.text('w = log r + iθ',148,892,45,p,'it',0)
        u.text('θ ↦ θ + 2π'.replace('↦','→'),1775,888,27,r,'mono',1)
    elif k=='proof':
        u.text('V − E + F = 2',179,895,45,p,'it',0)
        u.text('8  −  12  +  6',176,934,22,r,'mono',0,3)

class Manifold:
    def __init__(s,c,size):
        s.c=c;s.size=size
        s.p=c.program(vertex_shader=(ROOT/'parametric.vert').read_text('utf8'),fragment_shader=(ROOT/'parametric.frag').read_text('utf8'))
        s.out=c.texture(size,4);s.out.repeat_x=s.out.repeat_y=False
        s.fbo=c.framebuffer([s.out],c.depth_renderbuffer(size))
        s.mesh={}
        s.cloud=c.vertex_array(s.p,[])
    def surface(s,n,m,count,layer):
        size=n,m
        if size not in s.mesh:
            v=np.arange((n+1)*(m+1),dtype='u4').reshape(m+1,n+1)[:-1,:-1].ravel()
            j=n+1
            # Two oppositely traversed sides of the shared grid edge.
            ids=np.stack([v,v+1,v+j,v+j,v+1,v+j+1],axis=1)
            s.mesh[size]=s.c.vertex_array(s.p,[],index_buffer=s.c.buffer(ids.tobytes()))
        setu(s.p,dims=size,layer=layer,cloud=0)
        s.mesh[size].render(instances=count)
    def points(s,n,k):
        setu(s.p,total=n,cloud=1,layer=k)
        s.cloud.render(mode=gl.POINTS,vertices=n)
    def render(s,d):
        c=s.c;k=KIND[d.name];t=d.t
        c.enable_only(gl.DEPTH_TEST|gl.PROGRAM_POINT_SIZE)
        c.depth_func='<='
        s.fbo.use();s.fbo.clear(depth=1)
        frame,spin,where=camera(d)
        setu(s.p,kind=k,layout0=frame,spin=spin,clock=where,t=t,hit=d.hit,beat=d.kick,voice=d.vocal,
             stroke=d.click,light=int(d.pal==2),px=s.size[0]/1920.)
        if k==1:
            s.surface(96,96,6,0);s.points(5500,1)
        if k==2:
            s.surface(184,105,1,0);s.points(4096,1);s.surface(160,5,3,2)
        if k==3:
            s.surface(372,58,1,0);s.surface(384,7,2,1);s.points(1734,2)
        if k==4:
            s.surface(510,88,2,0);s.points(17562,1)
        if k==5:
            s.surface(624,27,3,0);s.points(2351,1)
        if k==6:
            s.surface(246,159,1,0);s.points(10600,1)
        if k==7:
            s.surface(252,119,1,0);s.surface(344,9,1,1);s.points(11434,2)
        if k==8:
            s.surface(156,83,1,0);s.surface(178,12,6,1);s.surface(58,31,2,2);s.points(3596,3)
        if k==9:s.surface(232,212,1,0)
        if k==10:
            s.surface(84,84,6,0);s.surface(20,9,12,1);s.surface(29,17,8,2);s.points(3100,3)
        if k==11:
            s.surface(137,65,1,0);s.surface(86,6,17,1);s.points(3748,2)
        c.enable_only(0);s.out.build_mipmaps(0,6);s.out.use(5)
        return 10,(0.,0.)
