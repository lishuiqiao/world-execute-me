"""Single-pose material conversion. A rig sample field is never composited directly."""
from ink import *
from whale import girl
from score import ROOT
import moderngl as gl
import numpy as np

def center(p):
    # Pixel coordinates of the face, transformed through neck then torso.
    a=radians(p.head);b=radians(p.roll)
    x=6*p.turn*cos(a)+49*sin(a)
    y=6*p.turn*sin(a)-49*cos(a)-273+1.5*sin(3*p.time)
    return p.x+p.scale*(x*cos(b)-y*sin(b)),p.y+p.scale*(x*sin(b)+y*cos(b)),cos(a+b)/p.scale,sin(a+b)/p.scale

class Letterpress:
    def __init__(s,c,size):
        from typecase import RAMPS,FAMILIES
        s.ctx=c;s.size=size
        s.pi=c.program(vertex_shader=(ROOT/'halftone.vert').read_text('utf8'),fragment_shader=(ROOT/'halftone.frag').read_text('utf8'))
        s.va=c.vertex_array(s.pi,[])
        s.silhouette=c.texture(size,4)
        s.silhouette.repeat_x=s.silhouette.repeat_y=False
        s.target=c.framebuffer([s.silhouette])
        # Make a monospace alphabet atlas once with real glyph outlines and gutters.
        board=sk.Surface(1024,384);im=Ink(board.getCanvas());im.c.clear(0)
        for i in range(95):
            im.text(chr(32+i),32+64*(i%16),48+64*(i//16),51,'ffffff','mono')
        a=board.toarray()[:,:,3]
        s.atlas=c.texture((1024,384),1,np.ascontiguousarray(a).tobytes())
        s.atlas.build_mipmaps(0,3)
        s.atlas.repeat_x=s.atlas.repeat_y=False
        palette=bytearray()
        for h,f in zip(RAMPS,FAMILIES):
            for i in range(4):
                palette.extend(bytes.fromhex(h));palette.append(ord(f[i%len(f)]))
        s.ramp=c.texture((4,15),4,bytes(palette))
        s.pi['rig']=7;s.pi['ramp']=8;s.pi['letters']=9
        s.pi['pointScale']=size[0]/1920.
        s.pixels=np.empty((1080,1920,4),np.uint8)
        s.desk=None
        s.mask=c.texture((1920,1080),4)
        s.mask.repeat_x=s.mask.repeat_y=False
    def grid(s,w,h,dim,center=None,eye=0):
        # Cull the half-resolution refinement outside the projected face.
        if center is None:
            x,y,n,m=0,0,math.ceil(1920/w),math.ceil(1080/h)
        else:
            X,Y,r=center
            x=max(0,int((X-r)/w));y=max(0,int((Y-r)/h))
            n=math.ceil(min(1920,X+r)/w)-x;m=math.ceil(min(1080,Y+r)/h)-y
        if n<1 or m<1:return
        s.pi['baseCell']=(x,y);s.pi['cols']=n;s.pi['fine']=eye
        s.pi['pitch']=w,h;s.pi['fontSize']=dim
        s.va.render(mode=gl.POINTS,vertices=n*m)
    def draw(s,d):
        c=s.ctx;p=d.girl
        mode=('lens','contact','alone','recover','eyes').index(d.name)
        dx,dy,fs={0:(9.,13.5,15.8),2:(2.4,3.6,4.3),4:(9.,13.5,15.8)}.get(mode,(5.4,8.1,9.48))
        field=center(p)
        if s.desk is None:
            from overprint import Press
            s.desk=Press(s.ctx)
        s.desk.write(s.pixels,girl,p)
        s.mask.write(s.pixels);s.mask.use(7);s.ramp.use(8);s.atlas.use(9)
        c.enable_only(gl.BLEND|gl.PROGRAM_POINT_SIZE)
        s.target.use();s.target.clear()
        c.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        s.pi['time']=d.t;s.pi['scene']=mode;s.pi['rate']=envelope(0,1,d.f,.13,.106)
        s.pi['eyeMask']=field if mode!=2 else (1.e5,1.e5,1.,0.)
        s.grid(dx,dy,fs,(p.x,p.y,353.*p.scale+90) if mode==2 else None)
        if mode!=2:s.grid(dx/2,dy/2,fs/2,(*field[:2],136*p.scale+16),1)
        c.enable_only(0);s.silhouette.build_mipmaps(0,4);s.silhouette.use(6)
