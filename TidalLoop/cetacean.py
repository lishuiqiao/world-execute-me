"""The whale on the dial, swept into a body of revolution with separate fins.
The ring and YOU share a 3D plane with a single per-fragment depth test."""
from ink import *
from score import ROOT
import numpy as np,moderngl as gl
from press import setu,QUAD
OCEAN=('title','read','recover')
def scene(d):
    t=d.t;q=d.q;v=d.e;k=d.name
    if k=='title':
        z=ease(1.35,3.05,q)
        return (1398+32*cos(.71*q),527-44*z+19*sin(1.21*q),.89+.064*z),(
                .12+.067*sin(1.36*q),-.11+.30*sin(.84*q+.46),-.22+.3*sin(1.16*q)),(
                0.,1.-z,.0,q)
    if k=='read':
        return (1106+55*cos(q*.72),443+11*sin(t*1.76),1.029),(
                .075+.127*sin(q*1.59),.02+.52*cos(q*.96),-.41+.31*sin(1.05*q)),(
                1.,1.-ease(.03,1.89,q),0.,q)
    z=ease(.52,2.183,q)
    return (1392+23*cos(q*2.),412-42*sin(q),.862),(
            .022-.163*sin(q*1.34),.21*cos(q*1.18),.13+.22*sin(t)),(2.,0.,z,q)
# One tilted circle, seen orthographically in the plane of the dial. The y
# axis points down. Positive depth points toward the viewer, as in sounding.vert.
RING_SHOTS=('title','read')

class Orbit:
    def __init__(self,d):
        (self.x,self.y,self.scale),_,_=scene(d)
        self.tilt=-.511+.081*sin(d.t*.864)
        self.c=cos(self.tilt);self.s=sin(self.tilt)
        self.a=493.
        self.b=218.+24.*cos(d.q*1.35)
        self.depth=sqrt(self.a**2-self.b**2)
        self.omega=.62 if d.name=='title' else .91
        self.phase=.97+self.omega*d.q
    def at(self,p):
        x=self.a*cos(p);y=self.b*sin(p)
        return (self.x+self.scale*(x*self.c-y*self.s),
                self.y+self.scale*(x*self.s+y*self.c),
                self.depth*sin(p))
    def trail(self):
        # Reproject old phases in the current plane, even as the tide tips.
        return [self.at(self.phase-j*self.omega/60.)[:2]
                for j in range(min(22,1+int(max(0.,(self.phase-.97)*60./self.omega+.0001))))]
    def depth_plane(self):
        slope=self.depth/(self.b*self.scale)
        return -self.s*slope,self.c*slope

def orbit(d,q):
    return Orbit(d).at(q)

def bead(d):
    if d.name=='recover':
        v=ease(144.58,146.4,d.t)
        return 1096+69*v+32*sin(d.t*2.),343+253*v+19*cos(d.t*1.3)
    shape=Orbit(d)
    return shape.at(shape.phase)[:2]

def intensity(d):
    return ease(.05,.84,d.q)*(1-ease(.86,1.,d.f))*(.67 if d.name=='read' else 1.)

def meridian(u,d,shape):
    from notation import pearl
    level=intensity(d)
    # A closed conic, not two endpoints with overlapping line caps. Vary
    # radiance with signed depth to keep the rearward arc in the same family.
    if level>.001:
        a=shape.a;b=shape.b
        with u.at(shape.x,shape.y,shape.scale,degrees(shape.tilt)):
            for width,back,middle,front in (
                (11.,'164cff','0d75ff','088fff'),
                (4.4,'317cff','239dff','00d8ff'),
                (1.98,'6dbbff','8deaff','b6ffff')):
                ab,am,af=((.069,.086,.13) if width>5 else (.16,.24,.38) if width>3 else (.69,.85,.98))
                paint=vert(-b,b,fade(back,ab*level),fade(middle,am*level),fade(front,af*level))
                u.oval(0,0,a,b,None,paint,width)
            # Twelve hour marks and a pulse carried all the way round the path.
            for j in range(96):
                p=tau*j/96
                side=.5+.5*sin(p)
                pulse=.5+.5*cos(4*p-d.beat*pi/4)
                x=a*cos(p);y=b*sin(p)
                strength=level*(.66+.34*side)*(.79+.21*pulse)
                if j%8==0:
                    u.glow(x,y,14+3*pulse,'29b9ff',.52*strength)
                    u.dot(x,y,2.91+.92*side,fade('33f6ff',strength))
                    u.dot(x,y,1.62,fade('f1ffff',strength))
                    if j in (8,32,56,80):u.star(x,y,6+5.4*pulse,fade('d9ffff',strength),-degrees(shape.tilt))
                else:
                    u.dot(x,y,1.24+.63*side,fade('dcfbff',strength))
    pearl(u,d)

def inscriptions(u,d):
    # Type and the face of the clock remain separate from the tilted orbit.
    t=d.t;q=d.q;f=d.f
    if d.name=='recover':
        L=ease(.39,1.18,q)*(1-ease(1.89,2.71,q))
        if L>0:
            words=['me.memory[0]','your hand','synced φ','the first call','a way out','01111001','01101111','01110101']
            for j,w in enumerate(words):
                k=(j+.5)/len(words)
                X=1227+159*cos(k*tau+t*.51)+122*k
                Y=164+421*k+19*sin(t*3.41+j)
                opacity=L*(.86 if j%3==0 else .49)
                if j in (1,3,4):u.text(w,X,Y,27,fade(d.white,opacity),'it',0)
                else:u.text(w,X,Y,19,fade(d.red,opacity),'mono',0,2)
        return
    A=intensity(d)
    if A<=.001:return
    if d.name=='title':
        cx,cy,s=scene(d)[0]
        for rad,alpha in [(349,.16),(375,.42),(380,.3),(406,.19),(470,.11)]:
            R=s*rad
            u.oval(cx,cy,R,R,None,fade(d.ice,alpha*A),1.42 if rad==375 else 1.04)
        ticks=[]
        for i in range(120):
            ang=i*pi/60
            a=375*s;b=(384+(10 if i%5==0 else 0)+(8 if i%10==0 else 0))*s
            ticks.extend([(cx+a*cos(ang),cy+a*sin(ang)),(cx+b*cos(ang),cy+b*sin(ang))])
        u.c.drawPoints(sk.Canvas.kLines_PointMode,ticks,pen(fade(d.red,.59*A),1.31))
        for i in range(12):
            angle=-pi*.5+i*pi/6
            size=424*s
            X,Y=cx+size*cos(angle),cy+size*sin(angle)
            if X<985:continue
            u.text(['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI'][i],X,Y,19,fade(d.white,.76*A),'serif')
        u.text('12     /     RETURN',cx,966,18,fade(d.ice,A),'mono',.5,4.8)

class Cetacean:
    def __init__(s,c,size):
        s.c=c;s.size=size
        s.p=c.program(vertex_shader=(ROOT/'sounding.vert').read_text('utf8'),fragment_shader=(ROOT/'sounding.frag').read_text('utf8'))
        s.out=c.texture(size,4);s.out.repeat_x=s.out.repeat_y=False
        s.depth=c.depth_texture(size);s.depth.compare_func=''
        s.fbo=c.framebuffer([s.out],s.depth)
        s.arrays=[]
        for n,m in [(201,81),(96,24)]:
            # The torso closes on its longitudinal seam. Fins share no normals.
            v=np.arange((n+1)*(m+1),dtype='u4').reshape(m+1,n+1)[:-1,:-1].ravel()
            j=n+1;indices=np.stack([v,v+1,v+j,v+j,v+1,v+j+1],axis=1)
            a=c.vertex_array(s.p,[],index_buffer=c.buffer(indices.tobytes()))
            s.arrays.append((a,(n,m)))
        s.dust=c.vertex_array(s.p,[])
        s.track=None
    def ring_pass(s,d):
        # The ink layer is premultiplied BGRA. Test every fragment of the
        # trail, ring and pearl against the very same depth buffer as the fins.
        if s.track is None:
            c=s.c;w,h=s.size
            s.track=c.program(vertex_shader=QUAD,fragment_shader=(ROOT/'meridian.frag').read_text('utf8'))
            s.sheet=c.vertex_array(s.track,[])
            s.print=c.texture((w,h),4);s.print.repeat_x=s.print.repeat_y=False
            s.mixed=c.framebuffer([s.print])
            s.texture=c.texture((w,h),4)
            s.pix=np.zeros((h,w,4),np.uint8)
            s.canvas=sk.Surface.MakeRasterDirect(sk.ImageInfo.MakeN32Premul(w,h),s.pix)
            s.u=Ink(s.canvas.getCanvas());s.u.c.scale(w/1920,h/1080)
        shape=Orbit(d)
        s.u.c.clear(0)
        meridian(s.u,d,shape)
        s.texture.write(s.pix);s.texture.use(13)
        s.mixed.use();s.out.use(8);s.depth.use(9)
        setu(s.track,paint=13,whale=8,surfaceZ=9,axis=(shape.x,shape.y),slope=shape.depth_plane())
        s.c.enable_only(0)
        s.sheet.render(vertices=3)
        return s.print
    def render(s,d):
        c=s.c;c.enable_only(gl.DEPTH_TEST|gl.PROGRAM_POINT_SIZE)
        c.depth_func='<='
        s.fbo.use();s.fbo.clear(depth=1)
        pose,spin,state=scene(d)
        setu(s.p,pose=pose,spin=spin,state=state,t=d.t,breath=d.recoil,px=s.size[0]/1920.)
        if d.name in RING_SHOTS:
            # Sky grains have no solid surface and must never punch holes in the arc.
            c.enable_only(gl.PROGRAM_POINT_SIZE)
            setu(s.p,point=2,part=7)
            s.dust.render(mode=gl.POINTS,vertices=10240)
            c.enable_only(gl.DEPTH_TEST|gl.PROGRAM_POINT_SIZE)
        for layer in range(7):
            a,dims=s.arrays[int(layer>0)]
            setu(s.p,dims=dims,part=layer,point=0)
            a.render()
        setu(s.p,point=1,part=0)
        if d.name in RING_SHOTS:
            # The scattering layer has no solid surface. Test against the skin
            # while keeping the depth AND optical density of the solids intact.
            # Otherwise each animated mote punches a moving hole in the far rim.
            s.fbo.depth_mask=False
            s.fbo.use()
            c.enable_only(gl.DEPTH_TEST|gl.PROGRAM_POINT_SIZE|gl.BLEND)
            c.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE
            s.dust.render(mode=gl.POINTS,vertices=52160)
            c.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
            s.fbo.depth_mask=True
            s.fbo.use()
            plate=s.ring_pass(d)
        else:
            s.dust.render(mode=gl.POINTS,vertices=52160)
            plate=s.out
            setu(s.p,point=2,part=7)
            s.dust.render(mode=gl.POINTS,vertices=10240)
        c.enable_only(0);plate.build_mipmaps(0,6);plate.use(5)
        return 11,(0.,0.)
