"""A pose is a sampling function. Two kinds of light share the same sampled rig."""
import numpy as np
from whale import *
from html import escape
# Sparse phonemes become dense monograms in the highlights. Ordered by optical weight.
FAMILIES=['.:,','/|!','<>-','{}()','[]+/','frtz','0137','29x4','aksy','ICE5','PO6R','A8HK','MWH0','@%#&','@#WM']
RAMPS=['184197','2254bc','326edf','3182ff','439aff','39b5ff','2ccfff','31e1fb','46edfc','78f4ff','90f8ff','affaff','c6fcff','e4ffff','f5ffff']
glyphID=np.array(font('mono',16).textToGlyphs(''.join(chr(i) for i in range(32,127))))
@lru_cache(6)
def board(w,h):
    # Each character cell integrates a 4 x 5 light sample. The buffer is never composited.
    image=sk.Surface(w*4,h*5)
    return image,Ink(image.getCanvas())
def sample(p,dx,dy,W=1920,H=1080):
    w=math.ceil(W/dx);h=math.ceil(H/dy)
    image,u=board(w,h);u.c.clear(0)
    with u.at(0,0,4/dx,0,5/dy):girl(u,p)
    src=image.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType).astype(np.float32)*(1/255.)
    gray=src[:,:,0]*.30+src[:,:,1]*.56+src[:,:,2]*.14
    tile=gray.reshape(h,5,w,4)
    L=tile.mean(axis=(1,3))
    A=src[:,:,3].reshape(h,5,w,4).mean(axis=(1,3))
    gx=tile[:,:,:,3].mean(1)-tile[:,:,:,0].mean(1)
    gy=tile[:,4,:,:].mean(2)-tile[:,0,:,:].mean(2)
    sy,sx=np.nonzero(A>.115)
    r=np.mod(np.sin(sx*12.9898+sy*78.233)*43758.5453,1)
    g=L[sy,sx];a=A[sy,sx]
    x=(sx+.5)*dx;y=(sy+.5)*dy
    # Keep the negative spaces between eyelashes and the outline of the bow.
    contrast=tile.min(axis=(1,3))[sy,sx]
    v=np.clip(1.08*g-.045-.19*(g-contrast),0,1)
    tone=np.minimum(14,(v*14.3+r*.81).astype(int))
    ramp=np.array([[ord(c[i%len(c)]) for i in range(4)] for c in FAMILIES])
    codes=ramp[tone,(r*4).astype(int)]
    h0=gx[sy,sx];v0=gy[sy,sx]
    edge=np.hypot(h0,v0)>.32
    mark=np.where(abs(h0)>abs(v0)*2.25,124,np.where(abs(v0)>abs(h0)*2.25,61,np.where(h0*v0<0,92,47)))
    codes=np.where(edge,mark,codes)
    tone=np.where(edge,np.maximum(tone,6),tone)
    return x,y,codes,tone,r
def faceplate(p,dx,dy,W=1920,H=1080):
    # The half-pitch patch follows the entire crown. Same two ellipses as halftone.vert.
    # Select whole cells at the parent grid level, so the two alphabets never overlap.
    def inside(x,y):
        x=((x//dx+.5)*dx-p.x)/p.scale;y=((y//dy+.5)*dy-p.y)/p.scale
        a=radians(p.roll)
        x,y=cos(a)*x+sin(a)*y,cos(a)*y-sin(a)*x+273-1.5*sin(3*p.time)
        a=radians(p.head)
        x,y=cos(a)*x+sin(a)*y-p.turn*6,cos(a)*y-sin(a)*x+232
        return ((x/115)**2+((y-151)/117)**2<1)|((x/70)**2+((y-195)/64)**2<1)
    for scale in (1,.5):
        x,y,c,n,r=sample(p,dx*scale,dy*scale,W,H)
        sl=(inside(x,y)==(scale<1))
        yield x[sl],y[sl],c[sl],n[sl],r[sl],scale
def draw(u,X,Y,code,tone,fs):
    f=font('mono',fs)
    posX=X-f.measureText('0')*.5;posY=Y+fs*.325
    ids=glyphID[code-32]
    for i,col in enumerate(RAMPS):
        sl=np.flatnonzero(tone==i)
        if not len(sl):continue
        b=sk.TextBlobBuilder()
        b.allocRunPos(f,ids[sl].tolist(),list(zip(posX[sl].tolist(),posY[sl].tolist())))
        blob=b.make()
        u.c.drawTextBlob(blob,0,0,pen(col))
        if i>=10:u.c.drawTextBlob(blob,0,0,pen(col,.32+fs*.013))
@lru_cache(1)
def body():
    # One frozen memory at the reveal. Each source character retains its ID along the road.
    p=Pose(402,437,.725,head=-7,left=42,right=78,wind=.78)
    a,b=faceplate(p,4.3,6.45,820,834)
    return tuple(np.concatenate((x,y)) for x,y in zip(a[:5],b[:5]))+(len(a[0]),)
def lacrima(u,d):
    # Right lower lid, then release a single blue pixel. Project through both joints.
    p=d.girl;t=d.t
    a=envelope(189.83,191.66,t,.59,.19)
    if a<=0:return
    X,Y=tearduct(p)
    q=sat((t-190.46)/1.06)
    X-=23*sin(q*pi);Y+=238*q*q
    u.glow(X,Y,32,'00e8ff',.71*a)
    for i in range(6):
        u.box(X-5-.5*i,Y-6-i*(4+q*9),11,11,fade('50eaff',a*(1-i/6)),.9)
    u.box(X-4,Y-8,9,13,fade('ffffff',a))
    u.star(X+3,Y-3,19,fade('cdffff',a),13)
def impression(u,d):
    t=d.t
    from causeway import road,writer
    x,y,c,n,r,split=body()
    launch=155.53+4.75*np.clip((809-y)/742,0,1)+.51*r+.14*np.sin(.033*x)
    p=np.clip((t-launch)/(1.14+.58*r),0,1)
    w=p*p*(3-2*p)
    # A letter lands on a definite memory cell. A later command cannot teleport it.
    left=np.clip((launch-147.6)*.09,.08,1.)
    end=2*np.minimum(left,.064+.874*((r*5.618+y*.0027)%1.))-1
    X,Y=road(d,end,1.72*r-.86)
    anchor,floor,size=writer(t)
    x=anchor+(x-402.0)*size
    y=floor+(y-796.58)*size
    arc=np.sin(np.pi*w)
    X=x+(X-x)*w+arc*((r-.5)*197+45*np.cos(2*np.pi*w+4*r))
    Y=y+(Y-y)*w-arc*(81+282*r+29*np.sin(x*.15+7*w))
    n=np.minimum(14,n+(arc*6).astype(int))
    n=n-(14*np.clip((t-160.87-r*.85)/.86,0,1)).astype(int)
    n-=np.rint(10*np.clip((p-.82)/.18,0,1)).astype(int)
    take=n>=0
    locked=take&(p<.002)
    for s,fs in ((slice(0,split),7.6),(slice(split,None),3.8)):
        active=locked[s]
        draw(u,X[s][active],Y[s][active],c[s][active],n[s][active],fs*size)
    flying=take&~locked
    draw(u,X[flying],Y[flying],c[flying],n[flying],13.0)
def rig_svg(root):
    # Both the editable vector and the ASCII prints take their paths from
    # the animated geometry. SVG export is self-contained and transparent.
    stream=sk.DynamicMemoryWStream()
    canvas=sk.SVGCanvas.Make(sk.Rect.MakeWH(560,1024),stream)
    brush=Ink(canvas)
    girl(brush,Pose(276,510,1,head=0,wind=0,left=8,right=8))
    del brush,canvas
    svg=stream.detachAsData().bytes().decode('utf8')
    svg=svg.replace('width="560" height="1024">',
        'width="560" height="1024" viewBox="0 0 560 1024" role="img">\n'
        '<title>Mingyue / DSH whale girl</title>\n'
        '<desc>Front pose. Bézier rig, cool silver trim, one bow and a single tail.</desc>',1)
    assert '<image' not in svg and '<path' in svg and '<radialGradient' in svg
    (root/'Whale-Rig.svg').write_text(svg,encoding='utf8',newline='\n')

def proof(root):
    rig_svg(root)
    # Two print sizes, one set of actual ASCII cells for both SVG and the PNG proof.
    paper=sk.Surface(1920,1080);u=Ink(paper.getCanvas());u.c.clear(color('030f2d'))
    doc=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080"><title>DSH / Character study in printable ASCII</title><rect fill="#030f2d" width="1920" height="1080"/><g font-family="Consolas,monospace" text-anchor="middle">']
    for p,dx,dy,fs,left,right in [
       (Pose(330,525,1.035,head=-2,left=9,right=9,time=.25),4.5,6.75,7.88,0,639),
       (Pose(1274,1686,3.48,head=3,look=.52,turn=.38,wind=.5,time=1),9,13.5,15.76,652,1920)]:
        for x,y,code,tone,_,scale in faceplate(p,dx,dy):
            if scale==1:sz=fs
            fs=sz*scale
            a=(x>left)&(x<right)
            draw(u,x[a],y[a],code[a],tone[a],fs)
            for i,col in enumerate(RAMPS):
                weight=f' stroke="#{col}" stroke-width="{.32+fs*.013:.3f}"' if i>=10 else ''
                doc.append(f'<g font-size="{fs}" fill="#{col}"{weight}>')
                sl=a&(tone==i)
                for line in np.unique(y[sl]):
                    j=sl&(y==line)
                    loc=' '.join(f'{v:.1f}' for v in x[j])
                    txt=escape(''.join(map(chr,code[j])),quote=False)
                    doc.append(f'<text x="{loc}" y="{line+.325*fs:.1f}">{txt}</text>')
                doc.append('</g>')
    (root/'Whale.svg').write_text('\n'.join(doc+['</g></svg>']),encoding='utf8')
    paper.makeImageSnapshot().save(str(root/'Character.png'),sk.kPNG)
