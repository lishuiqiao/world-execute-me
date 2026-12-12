"""Small vector vocabulary. Coordinates follow the SVG convention (down is positive)."""
import skia as sk, re, math, os
from math import sin,cos,sqrt,atan2,exp,pi,tau,radians,degrees
from functools import lru_cache
from pathlib import Path
from contextlib import contextmanager

def sat(a):return min(1,max(0,a))
def mix(a,b,f):return a+(b-a)*f
def ease(a,b,t):
    u=sat((t-a)/(b-a));return u*u*(3-2*u)
def envelope(a,b,t,inT=.35,outT=.35):return ease(a,a+inT,t)*ease(b,b-outT,t)
def spring(t,k=7):return 1-exp(-k*max(0,t))*cos(10*max(0,t))
@lru_cache(4096)
def color(h):
    if type(h)==int:return h
    c=(0xff000000 if len(h)==6 else 0)|int(h,16)
    r,g,b=(c>>16)&255,(c>>8)&255,c&255
    # All export paths (including SVG gradients) obey the same cold palette.
    if r>b or (r>g and r>65):
        y=.2126*r+.7152*g+.0722*b
        r=round(max(0,y-.56*min(y,255-y)))
        g=round(y+.09*min(y,255-y))
        b=round(min(255,y+.59*min(y,255-y)))
        return (c&0xff000000)|(r<<16)|(g<<8)|b
    return c
def fade(h,a):return (color(h)&0xffffff)|(int(sat(a)*(color(h)>>24))<<24)
def blend(a,b,u):
    a=color(a);b=color(b)
    return sum(int(mix(a>>s&255,b>>s&255,sat(u)))<<s for s in (0,8,16,24))
@lru_cache(384)
def grad(a,b,*cs):
    return sk.GradientShader.MakeLinear([a,b],[color(x) for x in cs])
def vert(y0,y1,*cs):return grad((0,y0),(0,y1),*cs)
def radial(x,y,r,*cs):return sk.GradientShader.MakeRadial((x,y),r,[color(z) for z in cs])
@lru_cache(5000)
def pen(c,w=0):
    p=sk.Paint(AntiAlias=True)
    if isinstance(c,sk.Shader):p.setShader(c)
    else:p.setColor(color(c))
    if w:
        p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(w)
        p.setStrokeCap(sk.Paint.kRound_Cap);p.setStrokeJoin(sk.Paint.kRound_Join)
    return p
@lru_cache(1200)
def svg(d):
    tokens=re.findall(r'[A-Za-z]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?',d)
    p=sk.Path();i=0
    while i<len(tokens):
        if tokens[i].isalpha():
            cmd=tokens[i].upper();i+=1
        n={'M':2,'L':2,'C':6,'Q':4,'Z':0}[cmd]
        args=list(map(float,tokens[i:i+n]));i+=n
        if cmd=='M':p.moveTo(*args);cmd='L'
        elif cmd=='L':p.lineTo(*args)
        elif cmd=='Q':p.quadTo(*args)
        elif cmd=='C':p.cubicTo(*args)
        else:p.close()
    return p
def poly(pts,closed=False):
    p=sk.Path();p.addPoly(pts,closed);return p
def face(f):
    base=Path(os.environ.get('TIDE_FONTS','C:/Windows/Fonts'))
    for key in (f,'georgia.ttf','arial.ttf'):
        if (base/key).is_file():return sk.Typeface.MakeFromFile(str(base/key))
    return sk.Typeface.MakeDefault()
fonts={k:face(f) for k,f in dict(it='georgiai.ttf',serif='georgia.ttf',bold='georgiab.ttf',display='BOD_R.TTF',
          mono='consola.ttf',sans='segoeuib.ttf',cn='msyh.ttc',cnB='msyhbd.ttc',rom='GARA.TTF').items()}
@lru_cache(400)
def font(name='serif',size=32):
    f=sk.Font(fonts[name],size)
    f.setSubpixel(True);f.setHinting(sk.FontHinting.kNone);f.setLinearMetrics(True)
    return f
@lru_cache(1300)
def letters(txt,name,size):
    f=font(name,size)
    return [(ch,f.measureText(ch)) for ch in txt]
class Ink:
    def __init__(s,c):s.c=c
    @contextmanager
    def at(s,x=0,y=0,z=1,ang=0,sy=None):
        c=s.c;c.save();c.translate(x,y)
        if ang:c.rotate(ang)
        if sy is not None or z!=1:c.scale(z,sy if sy is not None else z)
        yield s
        c.restore()
    @contextmanager
    def clip(s,p):
        s.c.save();s.c.clipPath(svg(p) if isinstance(p,str) else p,True);yield s;s.c.restore()
    def draw(s,d,fill=None,edge=None,w=2):
        p=svg(d) if isinstance(d,str) else d
        if fill!=None:s.c.drawPath(p,pen(fill))
        if edge!=None:s.c.drawPath(p,pen(edge,w))
        return p
    def oval(s,x,y,rx,ry,fill=None,edge=None,w=2):
        r=sk.Rect.MakeLTRB(x-rx,y-ry,x+rx,y+ry)
        if fill!=None:s.c.drawOval(r,pen(fill))
        if edge!=None:s.c.drawOval(r,pen(edge,w))
    def dot(s,x,y,r,fill,sw=0):s.c.drawCircle(x,y,r,pen(fill,sw))
    def box(s,x,y,w,h,fill,r=0,sw=0):
        rect=sk.Rect.MakeXYWH(x,y,w,h)
        if r:s.c.drawRoundRect(rect,r,r,pen(fill,sw))
        else:s.c.drawRect(rect,pen(fill,sw))
    def line(s,x,y,a,b,c,w=2):s.c.drawLine(x,y,a,b,pen(c,w))
    def arc(s,x,y,r,start,d,c,w=2):
        s.c.drawArc(sk.Rect.MakeLTRB(x-r,y-r,x+r,y+r),start,d,False,pen(c,w))
    def glow(s,x,y,r,c,a=.65):
        s.dot(x,y,r,radial(x,y,r,fade(c,a),fade(c,a*.26),fade(c,0)))
    def star(s,x,y,r,c,ang=0,width=1):
        with s.at(x,y,r*width,ang,r):
            s.draw('M0 -1 Q.04 -.09 .82 0 Q.05 .1 0 1 Q-.06 .1 -.82 0 Q-.04 -.1 0 -1Z',c)
    def text(s,txt,x,y,size,c,name='serif',align=.5,spacing=0,sw=0):
        f=font(name,size);p=pen(c,sw)
        if spacing:
            cs=letters(txt,name,size)
            x-=(sum(v for _,v in cs)+spacing*(len(cs)-1))*align
            for ch,w in cs:
                s.c.drawSimpleText(ch,x,y,f,p);x+=w+spacing
        else:s.c.drawSimpleText(txt,x-align*f.measureText(txt),y,f,p)
