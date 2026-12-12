"""A cabinet of three memories. Analytic surfaces, swept strokes and ruled
leaves. The very same parameter-domain samples are used in the loss and recall."""
from ink import *
from press import setu
from score import ROOT
import moderngl as gl
import numpy as np

ITEMS=('egg','tomato','tabby')
def inscription(k,t):
    # The projected bounds of each object are different. Keep the full
    # legend outside its silhouette, even at maximum stem and tail travel.
    if k=='egg':return 1285.,474.,474.,426.,-.46+.155*cos(1.71*t)
    if k=='tomato':return 644.,465.,448.,423.,.23*cos(1.73*t)
    return 1264.,492.,475.,429.,.37*sin(t*1.7)
def legend(k,t,a,scale=1.):
    x,y,r,b,angle=inscription(k,t)
    u,v=r*cos(a)*scale,b*sin(a)*scale
    return (x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle),1.+.19*sin(a))
def normal(v):
    return v/np.maximum(1.e-8,np.linalg.norm(v,axis=-1,keepdims=True))
def vec(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),-1)
def rot(q,x=0,y=0,z=0):
    a,b,c=np.moveaxis(q,-1,0)
    if x:b,c=b*cos(x)-c*sin(x),b*sin(x)+c*cos(x)
    if y:a,c=a*cos(y)+c*sin(y),c*cos(y)-a*sin(y)
    if z:a,b=a*cos(z)-b*sin(z),a*sin(z)+b*cos(z)
    return vec(a,b,c)
def sphere(u,v):
    a=u*tau;e=pi*(v-.5)
    return vec(np.cos(e)*np.cos(a),np.sin(e),np.cos(e)*np.sin(a))
def cubic(p,t):
    a,b,c,d=np.asarray(p,float)
    f=t[...,None]
    return (1-f)**3*a+3*(1-f)**2*f*b+3*(1-f)*f*f*c+f**3*d
class Shape:
    def __init__(s):s.arr=[];s.delta=0;s.faces=[]
    def grid(s,fun,material,nu=82,nv=48,part=0):
        v,u=np.mgrid[0:1:complex(nv+1),0:1:complex(nu+1)]
        xyz=fun(u,v)
        dy,dx=np.gradient(xyz,axis=(0,1))
        norm=normal(np.cross(dx,dy))
        if np.max(abs(xyz[:,0]-xyz[:,-1]))<.00001:
            norm[:,0]=norm[:,-1]=normal(norm[:,0]+norm[:,-1])
        # At a collapsed pole the meridians coincide. Use their incident
        # ring normal to avoid single-frame pinpricks in the highlights.
        for i,j in ((0,1),(-1,-2)):
            if np.max(abs(xyz[i]-xyz[i,0]))<1.e-6:
                pole=normal(norm[j,:-1].mean(axis=0))
                norm[i]=pole if np.linalg.norm(pole)>.9 else norm[j]
        attr=np.stack([u,v,np.full_like(u,material),np.full_like(u,part)],-1)
        s.arr.append(np.concatenate((xyz,norm,attr),-1).reshape(-1,10).astype('f'))
        q=np.arange(u.size,dtype='u4').reshape(u.shape)[:-1,:-1].ravel()+s.delta
        m=nu+1
        s.faces.append(np.stack([q,q+1,q+m,q+m,q+1,q+m+1],axis=1).ravel())
        s.delta+=u.size
    def ball(s,center,size,material,euler=(0,0,0),part=0,res=44):
        s.grid(lambda u,v:rot(sphere(u,v)*size,*euler)+center,material,res,res//2,part)
    def sweep(s,path,r,material,part=0,n=28,m=10,flutes=0,cap=None):
        # Parallel-transport a circular or fluted section down a 3D curve.
        # Compute each frame only once per axial row, including its end cap.
        v=np.linspace(0.,1.,n+1)
        spine=path(v)
        t=normal(np.gradient(spine,axis=0))
        axis=np.eye(3)[np.argmin(abs(t[0]))]
        w=normal(np.cross(t[0],axis))
        U=[w]
        for z in t[1:]:
            w=normal(w-z*np.dot(w,z));U.append(w)
        start=np.array(U)
        cross=np.cross(t,start)
        rad=np.asarray(r(v) if callable(r) else np.full(v.shape,r))
        def section(u,i):
            phase=u*tau
            size=rad[i]*(1+.09*np.cos(phase*flutes+i*.022)) if flutes>0 else rad[i]
            return size[...,None]*(np.cos(phase)[...,None]*start[i]+np.sin(phase)[...,None]*cross[i])
        def skin(u,v):
            k=np.rint(v*n).astype(int)
            return spine[k]+section(u,k)
        s.grid(skin,material,m,n,part)
        if cap is not None:
            # A mildly convex cut face, meeting the same lobed rim to the micron.
            def closing(u,v):
                return spine[-1]+v[...,None]*section(u,n)+.0045*(1-v*v)[...,None]*t[-1]
            s.grid(closing,cap,m,6,part)
    def tube(s,control,r,material,part=0,n=28,m=10,**kwargs):
        s.sweep(lambda v:cubic(control,v),r,material,part,n,m,**kwargs)
    def data(s):
        return np.concatenate(s.arr),np.concatenate(s.faces).astype('u4')

# The calyx and the dew are grown on the surface, not placed in screen space.
def marrow(q):
    return .072+.169*q-.183*q*q, .054*np.sin(2.6*q-.28)
def berry(u,v):
    a=u*tau;b=pi*(v-.5);q=np.sin(b)
    X,Z=marrow(q)
    w=.439-.164*q+.051*np.exp(-((q+.43)/.41)**2)-.033*np.exp(-((q-.52)/.32)**2)
    r=np.maximum(0.,np.cos(b))**.83*w
    r*=1.+.013*np.sin(5*a+.38+.51*q)+.014*np.sin(2*a-.79)*q
    return vec(X+r*np.cos(a),-.12+.968*q+.013*(1-q*q)*np.cos(a),Z+.958*r*np.sin(a))
def lobes(u,v):
    # Broad asymmetrical shoulders and a deeply recessed stem scar. The
    # six varying lobes continue from the shoulders to the blossom end.
    a=u*tau;b=pi*(v-.5)
    d=np.maximum(np.cos(b),0.);q=np.sin(b)
    phase=6.*a+.36*np.sin(3*a+.3)+.32*q-.18*np.sin(a+2*b)
    swell=.46*np.cos(phase)+.08*np.cos(2*phase+.2)-.19
    groove=np.exp(-((np.cos(phase)+1.)/.34)**2)
    power=.42+.68*q*q
    r=.958*d**.832*(1.+.096*power*swell-.033*power*groove+.019*np.cos(3*a+.7)+.015*q*np.sin(a))
    y=.762*q-.284*np.exp(-11.3*d*d)*np.maximum(q,0)+.118*np.exp(-16*d*d)*np.maximum(-q,0)
    y+=q*d*(.101*swell-.039*groove+.020*np.cos(2*a-.1))
    return vec(r*np.cos(a),y,.964*r*np.sin(a))
def sepal(m,k,fruit):
    # A closed, gently folded cross-section. Both faces meet exactly along
    # the serrated outer edges even where the tip turns up past the camera.
    tomato=fruit==1
    a=tau*k/(7 if tomato else 6)+(.14 if tomato else .28)
    bend=(.109 if tomato else .049)*sin(2.4*k+1.23)
    if tomato:
        length=.657+.08*sin(k*2.19)
        width=.114+.014*cos(k*4.31)
        drop=.097*sin(3.96*k+.15)
    else:
        length=.226+.016*cos(k*3.4)
        width=.137+.016*cos(k*3.15)
        drop=.327+.075*sin(k*2.18+.65)
    def point(v,d,h):
        mid=np.clip(np.sin(pi*v),0,1)
        if tomato:
            R=.038+length*(.68*v+.32*np.sin(1.52*v))
            Y=.578+.372*np.sin(v*2.76)*(.95-.56*v)+(.024+drop)*v**4
            Y+=.035*np.sin(6.3*v+.65*k)*v
            X=Z=0.
        else:
            R=.038+length*np.sin(v*1.69)+.028*v*v
            Y=.871+.018*np.sin(v*3.45)-drop*v**1.45
            X,Z=marrow((Y+.12)/.968)
        # A folded blade, wound round the stem, tapering to a point.
        span=.18*(1-v)+mid**.81*(1.21-.45*v)
        vein=.006*np.cos(28.*v-4.*abs(d))*mid
        delta=d*width*span*(1.+.037*np.cos(39*v+.51*k))
        tip=bend*v**1.71
        cross=.012*span*h-.051*span*d*d+vein*abs(d)+.022*mid*d*np.sin(v*3.9+k)
        turn=.34+.51*v if tomato else .12+1.45*v
        return rot(vec(R+cross*np.sin(turn),Y+cross*np.cos(turn),delta+tip),y=a)+vec(X,0.,Z)
    def blade(u,v):return point(v,np.cos(u*tau),np.sin(u*tau))
    m.grid(blade,3,24,39)
    def vein(v):return point(.02+.934*v,0,1.)
    m.sweep(vein,lambda v:.0127*(1.-.91*v),12,n=31,m=7)
    # Side veins lie on the upper surface, with their tips buried in the leaf.
    for i in range(3):
        for j in (-1,1):
            def veinlet(v):
                d=j*.86*v**.88
                return point(.142+.14*i+.145*v,d,np.sqrt(1.-d*d))
            m.sweep(veinlet,lambda v:.0047*(1.-.87*v),12,n=8,m=5)
def dew(m,fn,drops):
    for s,t,r in drops:
        # Local tangent ellipse of a sessile droplet. The short axis follows
        # the true skin normal. No billboard or alpha-sorted transparent shell.
        a=normal(fn(s+.0001,t)-fn(s-.0001,t))
        b=normal(fn(s,t+.0001)-fn(s,t-.0001))
        n=normal(np.cross(b,a))
        b=np.cross(n,a)
        center=fn(s,t)-n*r*.094
        def dome(u,v):
            k=(.045+v*.455)*pi
            return center+r*(np.cos(k)[...,None]*(.88*np.cos(tau*u)[...,None]*a+np.sin(tau*u)[...,None]*b)+.669*np.sin(k)[...,None]*n)
        m.grid(dome,15,20,9)
def aubergine():
    m=Shape()
    m.grid(berry,1,145,122)
    x,z=marrow(.99)
    start=(x,.829,z)
    m.ball(start,(.173,.091,.158),13,res=52)
    m.tube([start,(x-.023,1.03,z-.034),(x+.212,1.066,z+.045),(x+.176,1.27,z-.024)],
            lambda v:.084-.036*v+.024*np.exp(-((v-.05)/.16)**2)+.006*v**12,13,n=48,m=40,flutes=6,cap=14)
    for k in range(6):sepal(m,k,0)
    dew(m,berry,[(.134,.37,.018),(.15,.402,.029),(.139,.431,.007),(.156,.34,.010),
                 (.354,.40,.017),(.37,.446,.010),(.31,.697,.015),(.319,.712,.023),
                 (.177,.516,.013),(.957,.28,.018),(.72,.566,.023)])
    return m
def tomato():
    m=Shape()
    m.grid(lobes,2,216,132)
    m.ball((0,.552,0),(.163,.112,.148),13,res=56)
    m.tube([(0,.594,0),(-.093,.857,.032),(-.037,1.09,-.011),(.242,1.168,.099)],
            lambda v:.066-.024*v+.031*(1-v)**6+.011*v**10,13,n=50,m=42,flutes=7,cap=14)
    for k in range(7):sepal(m,k,1)
    dew(m,lobes,[(.09,.434,.026),(.098,.489,.012),(.111,.432,.01),
                  (.186,.64,.033),(.192,.622,.011),(.235,.604,.012),
                  (.404,.715,.017),(.58,.455,.019),(.525,.66,.033),
                  (.368,.318,.017),(.754,.615,.027),(.737,.641,.011),
                  (.762,.546,.012),(.858,.469,.017),(.843,.447,.031),
                  (.828,.43,.012),(.985,.653,.017)])
    return m
def field(parts):
    """Smooth union of ellipsoids, in the undeformed kitten frame.
    The blend is in world units. Nose, brows and whiskers query this same
    function, so they sit on the fur at every angle."""
    def phi(p):
        a=None
        for c,r,k in parts:
            q=(p-c)/r
            b=(np.sqrt(np.sum(q*q,axis=-1))-1)*min(r)
            if a is None:a=b
            else:a=np.minimum(a,b)-np.maximum(0.,k-np.abs(a-b))**2/(4*k)
        return a
    def hit(origin,ray,far,iterations=18):
        lo=np.zeros(ray.shape[:-1])
        hi=np.full_like(lo,far)
        for _ in range(iterations):
            mid=.5*(lo+hi)
            inside=phi(origin+ray*mid[...,None])<0
            lo,hi=np.where(inside,mid,lo),np.where(inside,hi,mid)
        return origin+ray*(.5*(lo+hi))[...,None]
    return hit

def cat():
    m=Shape()
    # One continuous forehead/cheek/chin surface. The second implicit solid
    # blends the nape, chest, haunches and the two forelegs under the chin.
    cx=-.21
    skull=field([
        ((cx,.296,.086),(.610,.506,.522),.0),
        ((cx-.318,.166,.214),(.302,.273,.312),.114),
        ((cx+.318,.166,.214),(.302,.273,.312),.114),
        ((cx,-.017,.354),(.346,.196,.24),.116),
        ((cx-.119,.094,.557),(.196,.152,.142),.086),
        ((cx+.119,.094,.557),(.196,.152,.142),.086)])
    body=field([
        ((.218,-.23,-.187),(.701,.631,.536),.0),
        ((-.15,-.272,.083),(.474,.552,.405),.134),
        ((.478,-.487,-.087),(.442,.369,.436),.104),
        ((cx+.233,-.526,.264),(.184,.319,.205),.072),
        ((cx-.233,-.526,.264),(.184,.319,.205),.072)])
    def cranium(u,v):
        return skull(np.array([cx,.261,.18]),sphere(u,v),1.08)
    def torso(u,v):
        return body(np.array([.124,-.321,-.044]),sphere(u,v),1.42)
    m.grid(cranium,5,180,118,1)
    m.grid(torso,4,156,96,8)
    def onface(x,y,z=0.):
        origin=vec(cx+x,y,0.)
        axis=origin*0.+[0,0,1.]
        return skull(origin,axis,1.,16)+vec(0.,0.,z)
    def line(coords,r,mat=9,height=.006,n=29):
        def trace(v):
            x,y=cubic(coords,v).T
            return onface(x,y,height)
        m.sweep(trace,r,mat,1,n,9)
    for j in (-1,1):
        # The ear has a thick rolled helix, an inset auricle and free tufts.
        # Both use the same motion joint, distinct from the nod of the head.
        part=4 if j<0 else 5
        def ear(u,v):
            u=u*tau;rr=np.cos(u);ss=np.sin(u)
            dx=(.259+.043*np.sin(pi*v))*np.maximum(0,1-v**1.45)**.69
            x=cx+j*(.313+.227*v+.016*np.sin(pi*v))+dx*rr
            y=.396+.654*v+.058*j*rr*dx/.26
            front=np.maximum(ss,0.)
            z=.024+.142*np.sin(pi*(v+.16))+.189*(1-v)**.64*ss
            z-=.1*front**4*np.sin(pi*v)**.73
            return vec(x,y,z)
        m.grid(ear,7,65,58,part)
        for k in range(4):
            base=cx+(.395+.035*k)*j
            h=.523+.021*k
            m.tube([(base,h,.248),(base+.012*j,h+.077,.294),
                (base+.063*j,h+.083,.234),(base+(.029+.028*k)*j,h+.177-.021*k,.197)],
                   lambda v:(.022+.004*k)*(1-v)**1.5,18,part,14,7)
        # Lids touch the curved face, including the two pointed ends.
        line([(.135*j,.292),(.185*j,.388),(.32*j,.38),(.367*j,.282)],
             lambda v:.003+.0195*np.sin(v*pi)**.65,9,.007,39)
        line([(.330*j,.316),(.351*j,.317),(.367*j,.331),(.383*j,.326)],
             lambda v:.012*(1.-v),9,.003,12)
        line([(.143*j,.455),(.188*j,.49),(.255*j,.491),(.29*j,.456)],
             lambda v:.001+.013*np.sin(pi*v)**.77,18,.003,20)
        line([(0,.127),(.024*j,.045),(.088*j,.022),(.152*j,.092)],
             lambda v:.004+.0085*np.sin(v*pi)**.69,9,.006,28)
        for k in range(3):
            root=onface((.184+.018*(k%2))*j,.089+.031*k)
            m.ball(tuple(root),(.010,.008,.007),19,part=1,res=10)
        for k in range(3):
            x=(.212+.022*(k%2))*j;y=.074+.043*k
            start=onface(x,y)
            m.tube([start,(cx+.41*j,.094+.048*k,.714),
                    (cx+.617*j,.042+.114*k,.671),
                    (cx+(.813-.034*k)*j,-.066+.175*k,.511-.025*k)],
                   lambda v:.002+.0067*(1.-v)**.88,10,1,32,8)
        # A pair of narrow fur tufts turn away below the cheek.
        for k in range(2):
            y=.086+.069*k
            m.tube([(cx+.467*j,y,.292),(cx+.541*j,y+.021,.311),
                  (cx+.599*j,y-.007,.28),(cx+(.64+.037*k)*j,y+.03,.262)],
                 lambda v:.062*(1.-v)**.86,17,1,12,9)
    def nose(u,v):
        x,y,z=np.moveaxis(sphere(u,v),-1,0)
        return vec(cx+.075*x*(1+.54*y),.171+.049*y-.012*x*x,.689+.036*z)
    m.grid(nose,8,43,29,1)
    line([(0,.152),(0,.132),(0,.138),(0,.108)],.008,9,.012,12)
    for j in (-1,1):
        m.ball((cx+.038*j,.175,.718),(.0086,.0057,.006),9,part=1,res=12)
    m.ball((cx-.012,.196,.718),(.016,.005,.004),18,part=1,res=12)
    # Toes and the broad pad share one skin. A shallow crease separates
    # them in glancing light; there are no freestanding black cylinders.
    for j in (-1,1,2):
        x=cx+.228*j if j<2 else .501
        z=.402 if j<2 else .132
        w=.207 if j<2 else .256
        def paw(u,v):
            a,b,c=np.moveaxis(sphere(u,v),-1,0)
            notch=np.exp(-((abs(a)-.32)*16)**2)*np.clip(.09+1.31*c,0.,1.)**2
            return vec(x+w*a,-.752+.131*b-.009*notch+.015*(1-c),
                       z+.23*c-.011*notch-.034*j*a)
        m.grid(paw,6,76,41,8)
        # Use the same parameterization for the two impressed toe seams.
        for k in (-1,1):
            def seam(v):
                a=.31*k*(1.-.12*v)
                b=-.35+.80*v
                V=.5+np.arcsin(b)/pi
                U=np.arccos(a/np.sqrt(1.-b*b))/tau
                return paw(U,V)+vec(0,.001,.003)
            m.sweep(seam,lambda v:.0009+.0043*np.sin(v*pi)**.78,19,8,18,6)
    # A C-shaped tail with a rounded integrated tip. The traveling wave
    # in specimen.vert vanishes at the anchor, including its derivative.
    def hook(v):
        s=np.clip(v/.576,0,1)
        h=np.clip((v-.576)/.424,0,1)
        a=cubic([(.481,-.635,-.305),(1.018,-.851,-.228),
                 (1.202,-.538,-.193),(1.179,-.164,-.106)],s)
        b=cubic([(1.179,-.164,-.106),(1.16,.132,-.048),
                 (1.134,.452,.034),(.863,.537,.114)],h)
        return np.where((v<.576)[:,None],a,b)
    def tuft(v):
        return (.146-.043*v+.018*v**5)*np.sqrt(1.-np.clip((v-.932)/.068,0,1)**2)
    m.sweep(hook,tuft,11,2,112,39)
    return m

class Cabinet:
    def __init__(self,c,size):
        self.c=c
        self.out=c.texture(size,4)
        self.out.repeat_x=self.out.repeat_y=False
        self.page=c.framebuffer([self.out],c.depth_renderbuffer(size))
        self.prog=c.program(vertex_shader=(ROOT/'specimen.vert').read_text('utf8'),fragment_shader=(ROOT/'specimen.frag').read_text('utf8'))
        self.models={}
    def make(self,item):
        if item not in self.models:
            a,b=(aubergine,tomato,cat)[item]().data()
            buf=self.c.buffer(a.tobytes())
            self.models[item]=self.c.vertex_array(self.prog,[(buf,'3f 3f 4f','pos','nrm','props')],index_buffer=self.c.buffer(b.tobytes()))
        return self.models[item]
    def render(self,d):
        c=self.c;p=self.prog;t=d.t
        self.page.use();self.page.clear(depth=1.)
        c.enable_only(gl.DEPTH_TEST|gl.PROGRAM_POINT_SIZE)
        m=d.name
        if m=='delete':
            jobs=[(j,444+516*j,416,180,1.,ease(.081+.28*j,.321+.28*j,d.f),.87) for j in range(3)]
        elif m=='rewrite':
            from causeway import writing_head
            f=sat(d.phrase/(d.word[1]-d.word[0]))
            birth=ease(.0,.19,f);fly=ease(.48,.99,f)
            x,y=writing_head(d)
            jobs=[(d.i-90,mix(1394,x,fly),mix(325,y,fly)-98*sin(fly*pi),157*(.23+.77*birth)*(1-fly),birth,0.,.93)]
        else:
            item=ITEMS.index(m)
            x=(1255,643,1235)[item]
            r=(337,322,301)[item]
            jobs=[(item,x,493+14*sin(t*2.3),r*(1.+.015*d.hit),ease(.0,.22,d.f),.0,1.)]
        for j,x,y,r,w,lost,trans in jobs:
            if lost>.999 or r<1:continue
            turn=(.77*sin(.97*t),t*.72,.06+.27*sin(t*1.68))[j]
            pitch=(.08+.21*cos(t*1.8),.31+.28*sin(t*2.3),.075+.088*sin(4.7*t))[j]
            roll=(-.52+.11*cos(1.71*t),.104*cos(1.73*t),.069*cos(t*2.31))[j]
            setu(p,proj=(float(x),float(y),float(r)),pose=(turn,pitch,roll),loss=lost,growth=w,
                 item=j,hit=d.hit,t=t,trans=trans,mode=0,light=int(d.pal==2),pixel=self.out.width/1920.)
            mesh=self.make(j)
            mesh.render()
            if lost>.001 or w<.99:
                setu(p,mode=1);mesh.render(mode=gl.POINTS)
        c.enable_only(0)
        self.out.build_mipmaps(0,6);self.out.use(5)
        return 9,(0.,0.)
