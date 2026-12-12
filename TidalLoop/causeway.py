"""A single camera rail across the writer's twelve memories.
s is the common coordinate of the deck, floating glyphs and the visitor.
Camera data is also published to the interactive study, independent of frame history.
"""
from ink import *
from press import QUAD,setu
from score import ROOT,lines
import numpy as np,moderngl as gl
NAMES=('rewrite','reveal','numbers','walk','pass','wait','hold','liberty')
MEM=('phase','point','circle','wave','seed','fruit','purr','touch','voice','name','love','me')
GLYPHS=('phase.lock(you)','P = (x,y,z)','s = r * theta','A sin(kx-wt)','seed.grow()','memory.rgb()','purr(you)','hand.touch()','echo.reply()','my.name','love(you)','me.erase()')
# t / camera centre on curve / yaw / depression / range / bank / pixel x,y / f / pearl
# Nonuniform, shape-preserving cubic Hermite. No speed jumps at the count-in.
KEYS=np.asarray([
 [147.30, 1, 80,25,35, -3,1060,809,1250,.14],
 [148.35, 4, 76,22,37, -3,1010,757,1180,.52],
 [149.65, 9, 71,19,40, -4,1112,700,1190,.73],
 [152.30,17, 62,16,45, -4,1365,657,1232,.97],
 [154.55,22, 68,20,51, -3,1282,664,1164,1.17],
 [155.45,29, 75,22,59, -3,1163,645,1087,1.3],
 [157.94,31, 69,14,61, -5,1220,605,1105,3.2],
 [158.85,31, 65,14,59, -6,1244,565,1075,9.75],
 [160.25,25, 43,24,43,-10,1097,576,1090,12.48],
 [161.58,18, 14,19,22, -5,1037,627,1130,14.1],
 [162.63,15,  7,10,14,  2, 956,652,1170,15.46],
 [164.54,22, -4, 9,14,  4, 978,661,1080,18.03],
 [166.02,23,  2,11,14,  1, 940,655,1050,20],
 [167.86,33, 17,18,18, -7, 990,669,1160,30],
 [169.82,43, 40,27,23, -9, 945,692,1130,41],
 [171.45,46, 75,16,24,  1, 948,654,1270,46],
 [172.72,50, 55,19,20,  7, 920,677,1190,49],
 [173.64,52, 28,19,15,  4, 954,659,1130,51],
 [175.40,56,  0,10,14,  0, 946,669,1310,53],
 [177.40,60, -9, 9,12, -5, 955,650,1420,55],
 [192.12,59,-24,15,18,  7, 956,656,1250,58],
 [194.23,62,-19, 9,15,  3, 940,675,1260,61],
 [195.40,65,-13, 9,13, -4, 957,683,1210,63],
 [196.86,71,  0, 8,11, -1, 960,679,1150,68],
 [198.33,80, 18, 4,10,  0, 960,670,1100,78],
],float)
DT=np.diff(KEYS[:,0])
D=np.diff(KEYS[:,1:],axis=0)/DT[:,None]
V=np.zeros_like(KEYS[:,1:])
mask=D[:-1]*D[1:]>0
V[1:-1]=np.divide(2*D[:-1]*D[1:],D[:-1]+D[1:],out=V[1:-1],where=mask)
def interpolate(t):
    i=np.clip(KEYS[:,0].searchsorted(t)-1,0,len(DT)-1)
    u=sat((t-KEYS[i,0])/DT[i])
    return KEYS[i,1:]+(KEYS[i+1,1:]-KEYS[i,1:])*u*u*(3-2*u)+DT[i]*u*(1-u)*(V[i]*(1-u)-V[i+1]*u)
def lane(s,rx=0,z=0):
    S,C=(np.sin,np.cos) if isinstance(s,np.ndarray) else (sin,cos)
    x=2.65*S(.152*s-1.37)+.67*S(.39*s+.76)
    slope=.4028*C(.152*s-1.37)+.2613*C(.39*s+.76)
    y=.31*S(.24*s)+.65*S(.112*s-.76)
    side=rx/(1+slope*slope)**.5
    return x+side,y+z,-s+side*slope
# The orrery's axis and the deck are fixed in one world, even while scrubbing.
# +X is the cross section of span one, +Y the outgoing direction in plan.
QUAY=8.50
REACH=12.
SIZE=1.75
JOINT=np.asarray(lane(0.))
TRANSVERSE=np.asarray(lane(0.,1.))-JOINT
UP=np.asarray((0.,1.,0.))
OUT=np.cross(UP,TRANSVERSE)
HUB=JOINT-REACH*OUT-.86*SIZE*UP
GRADE=.0744+.0728*cos(.76)
def dock(u,r=0.,lift=0.):
    return JOINT+u*OUT+r*TRANSVERSE+UP*(lift+GRADE*abs(OUT[2])*u*(1+u/QUAY)**2)
def projection(t,p):
    E,F,R,B,(cx,cy,f),_=rig(t)
    v=np.asarray(p)-E;depth=v@F
    return float(cx+f*(v@R)/max(.1,depth)),float(cy+f*(v@B)/max(.1,depth)),float(depth)
@lru_cache(240)
def writer(t):
    # The feet stay on the last light in the mooring. Give the silhouette
    # a soft perspective, then let the glyphs leave in camera space.
    x,y,z=projection(min(t,159.0),dock(-1.98,0.,.08))
    size=.895*(min(1.09,max(.89,58/max(.1,z))))**.56
    return x,y,size
@lru_cache(260)
def rig(t):
    S,a,b,L,bank,cx,cy,f,bob=interpolate(t)
    a,b,r=map(radians,(a,b,bank))
    F=(-sin(a)*cos(b),-sin(b),-cos(a)*cos(b))
    R=(cos(a),0,-sin(a))
    B=(sin(a)*sin(b),-cos(b),cos(a)*sin(b))
    E=tuple(float(v-L*w) for v,w in zip(lane(S),F))
    right=tuple(v*cos(r)-u*sin(r) for v,u in zip(R,B))
    down=tuple(v*sin(r)+u*cos(r) for v,u in zip(R,B))
    return E,F,right,down,(float(cx),float(cy),float(f)),float(bob)
def project(t,s,r=0,z=0):
    E,F,R,B,(cx,cy,f),_=rig(t)
    x,y,h=lane(s,r,z)
    x-=E[0];y-=E[1];h-=E[2]
    eye=x*F[0]+y*F[1]+h*F[2]
    scale=f/np.maximum(eye,.1)
    return cx+scale*(x*R[0]+y*R[1]+h*R[2]),cy+scale*(x*B[0]+y*B[1]+h*B[2]),eye
def progress(d):
    if d.t>=158.78:return 12.
    p=d.phrase/(d.word[1]-d.word[0])
    return min(12.,max(0.,d.i-86+ease(.05,.93,p)))
def pearl_position(d):
    t=d.t;bob=rig(t)[-1]
    hop=.21*sin(2.79*t)
    if t<158.8:bob=min(bob,6*progress(d))
    lift=1.08+hop+ease(196.32,198.2,t)*1.19
    x,y,z=project(t,bob,.38*sin(t*2.1),lift)
    if 154.68<t<159.01:
        # Her open palm catches the visitor on the ninth command. No rewind
        # down the bridge: the writing front is a different signal.
        dx,dy,k=writer(t)
        h=ease(154.68,155.71,t)*(1.-ease(158.13,159.01,t))
        x=mix(x,dx+236*k,h)
        y=mix(y,dy-531*k+6*sin(t*4.11),h)-79*sin(h*pi)
    return float(x),float(y)
def writing_head(d):
    return project(d.t,6*progress(d),0,.24)[:2]
def road(d,v,r=0):
    # v in [-1,1], from the character's feet to the last transfer.
    return project(d.t,36.*(v+1),r*1.38,.034)[:2]
def atlas(c):
    im=sk.Surface(1536,1536);u=Ink(im.getCanvas());u.c.clear(0)
    for k,strand in enumerate(GLYPHS):
        z=k*128;ink='ffffff'
        u.text(f'{k+1:02}  /  {MEM[k].upper()}    me.pop()    {strand}    link[{k:02}]    delta = +1',758,z+39,35,ink,'mono',.5,2)
        seq=''.join(f'{((j+19*k)*157+7*k)%256:08b} ' for j in range(12))
        u.text(seq,768,z+72,23,ink,'mono',.5,1.8)
        u.text(f'world.execute( {MEM[k]} )    /    {strand}    /    path.add( me[{k:02}] )',768,z+114,34,ink,'mono',.5,1.2)
    tex=c.texture((1536,1536),1,im.toarray()[:,:,3].copy().tobytes())
    tex.build_mipmaps(0,6)
    return tex

class Causeway:
    def __init__(s,c,size,triangles):
        s.ctx=c
        s.sheet=c.texture(size,4,dtype='f2')
        s.sheet.repeat_x=s.sheet.repeat_y=False
        # Blend subpixel arches and caustics at full precision. Resolving from
        # a half-float MSAA target introduces rounding noise between seeks.
        s.frame=c.framebuffer([c.renderbuffer(size,4,samples=4,dtype='f4')],c.depth_renderbuffer(size,samples=4))
        s.resolved=c.framebuffer([s.sheet])
        fs=(ROOT/'orbital.frag').read_text('utf8').replace('#version 330','#version 330\n#define PIER',1)
        s.harbour=c.program(vertex_shader=(ROOT/'harbour.vert').read_text('utf8'),fragment_shader=fs)
        s.island=[c.vertex_array(s.harbour,[(vb,'3f 3f 1f','xyz','nrm','cid')]) for vb in triangles[:10]]
        s.glyph=atlas(c)
        s.air=c.program(vertex_shader=QUAD,fragment_shader=(ROOT/'littoral.frag').read_text('utf8'))
        s.sky=c.vertex_array(s.air,[])
        s.paint=c.program(vertex_shader=(ROOT/'causeway.vert').read_text('utf8'),fragment_shader=(ROOT/'causeway.frag').read_text('utf8'))
        s.va=c.vertex_array(s.paint,[])
        s.meshes=[]
        for mode,n,m,count in ((12,60,6,1),(13,46,10,8),(14,12,2,2),(15,10,8,14),(16,66,6,3),
                (1,32,5,12),(2,64,10,36),(3,32,6,72),(4,12,1,12),(5,25,1,24),(6,64,9,12),(7,84,10,5),(8,25,2,24),(10,42,5,48),(11,18,3,96)):
            v=np.arange((n+1)*(m+1),dtype='u4').reshape(m+1,n+1)[:-1,:-1].ravel()
            j=n+1
            indices=np.stack([v,v+1,v+j,v+j,v+j+1,v+1],axis=1)
            geo=c.vertex_array(s.paint,[],index_buffer=c.buffer(indices.tobytes()))
            s.meshes.append((mode,n,m,count,geo))
    def dockside(s,d,options,reflection):
        t=d.t
        p=s.harbour;relative=(np.asarray(options['eye'])-HUB)/SIZE
        local=(float(relative@TRANSVERSE),float(relative@OUT),float(relative@UP))
        values=dict(options,eye=local,eyeWorld=options['eye'],size=SIZE,
            drive=d.hit,back=0.,trip=7,ph=0.,mirror=reflection,particles=0)
        setu(p,**values)
        for j,obj in enumerate(s.island):
            # The rotating bands spread into a clear sailing channel over the dock.
            spin=pi if j==0 else 0.;tilt=height=0.
            if j>=2:
                spin=(j-2)*.78+[1.37,.55,-.39,.74,-.22,.38,-1.14,.22][j-2]*t
            if 3<=j<=5:
                tilt=[.48,.27,.435][j-3]+.046*sin(.73*t+j)
                height=2.92+(j-4)*.32
            if 6<=j<=8:height=.24 if j==6 else -.58
            setu(p,part=j,rot=(cos(tilt),sin(tilt),cos(spin),sin(spin)),place=(5.18 if j==8 else 0.,0.,height))
            obj.render()
    def render(s,d):
        c=s.ctx;t=d.t;E,F,R,B,cam,bob=rig(t)
        p=progress(d);release=ease(195.25,198.11,t)
        c.enable_only(0);s.frame.use();s.frame.clear(depth=1)
        options=dict(eye=E,front=F,rightV=R,downV=B,frame=cam,t=t,strand=p,hit=d.hit,accent=d.press,
          hub=tuple(HUB),outward=tuple(OUT),side=tuple(TRANSVERSE),joint=tuple(JOINT),grade=GRADE*abs(OUT[2]),quay=QUAY,
          lamp=tuple(HUB+5.05*SIZE*UP),guide=tuple(lane(min(72.,6.*p),0.,.12)),
          particle=bob,release=release,impact=d.click,override=d.recoil,tilt=ease(154.6,155.93,t)*(1.-ease(158.9,160.73,t)))
        setu(s.air,**options)
        s.sky.render(vertices=3)
        c.enable_only(gl.DEPTH_TEST|gl.BLEND|gl.PROGRAM_POINT_SIZE)
        s.glyph.use(10)
        setu(s.paint,**options,inscription=10)
        c.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE)
        c.depth_func='<='
        for mirror in (1,0):
            if t<162.61:s.dockside(d,options,mirror)
            setu(s.paint,mirror=mirror)
            for k,n,m,count,geo in s.meshes:
                if k>=12 and t>=164.2:continue
                if mirror and k in (4,5,8,10,11):continue
                setu(s.paint,kind=k,dims=(n,m))
                geo.render(instances=count)
        c.blend_func=(gl.SRC_ALPHA,gl.ONE,gl.ZERO,gl.ONE)
        setu(s.paint,kind=9)
        s.va.render(mode=gl.POINTS,vertices=11400)
        c.enable_only(0)
        c.copy_framebuffer(s.resolved,s.frame)
        s.sheet.build_mipmaps(0,7);s.sheet.use(5)
        return 8,(release,0.)
def inscribe(u,d):
    t=d.t;k=d.name;a=d.accent
    ink=d.white;signal='47f8ff';blue='427fff'
    stage=progress(d)
    E,F,R,B,L,bob=rig(t)
    count=max(1,min(12,d.i-85))
    memory=MEM[count-1]
    def mono(s,x,y,size,alpha=1,align=0,col=ink,tracking=1):
        u.text(s,x,y,size,fade(col,alpha),'mono',align,tracking)
    fadein=ease(147.68,148.17,t)
    lift=1.-ease(157.98,159.24,t)
    X=139 if k=='rewrite' else 851
    if k in ('rewrite','reveal','numbers') and lift>.01:
        # Offset one vertical division at each command, then transfer it to the road.
        alpha=lift*fadein
        if k!='rewrite':alpha*=ease(155.2,155.91,t)
        if k=='rewrite':
            mono('X   /   THE CROSSING',133,106,21,alpha*.93,0,ink,3)
            mono(f'{count:02}   {memory.upper()}',1390,113,25,alpha,.5,signal,3)
            for i in range(4):
                amp=(1-i*.23)*.6*d.press
                u.dot(1394,325,186+12*i+46*(1.-d.press),fade(signal,alpha*amp),.9)
            u.text(f'{count:02}',854,224,126,fade(ink,alpha*.96),'rom')
            mono('/ 12',981,218,24,alpha,0,signal)
        else:
            u.text(f'{count:02}',1651,171,123,fade(ink,alpha*.93),'rom')
            mono('/ 12',1736,161,24,alpha,0,signal)
        mono('path.append( me.pop( "'+memory+'" ) );',X,461 if k=='rewrite' else 397,25,alpha*.98,0,signal)
        caption='path.length + me.length = 12'
        base=995 if k=='rewrite' else 961
        u.text(caption,139,base,26,fade('041836',alpha*.87),'mono',0,1,5)
        mono(caption,139,base,26,alpha,0,ink)
        for i in range(12):
            z=ease(i,i+.54,stage)
            x=738+85*i
            u.line(x,943,x+71,943,fade('96d4ff',alpha*.43),1.)
            if z>.001:
                u.line(x,943,x+71*z,943,fade(signal,alpha),3.6)
                mono(f'{i+1:02}',x,923,17,z*alpha*.82,0,ink)
                if i+1==count:
                    u.star(x+71*z,943,10,fade(ink,alpha))
                    mono(memory,x,979,18,alpha,0,signal)
    if k=='numbers' and d.i<104:
        n=d.i-97
        a=envelope(d.word[0],d.word[1],t,.068,.084)
        u.text(str(n),357+22*n,384,253+22*d.hit,fade(ink,a*.8),'rom')
        for j in range(n):
            x=330+14*n+j*42
            u.line(x,632,x+23,632,fade(signal,.93*a),3.2)
    if k in ('walk','pass','wait','hold'):
        # The same branches seen at the beginning reappear on the physical ribs.
        q=1.+.02*d.hit
        for i in range(12):
            s=4.+6.*i
            x,y,depth=project(t,s,0,7.22+1.05*cos(2.12*i))
            if depth<6.1 or not 111<x<1798 or not 115<y<864:continue
            z=envelope(6.3,29,depth,2.34,9.)
            if z<.011:continue
            if y<398 and abs(x-960)<646:z*=.29
            scale=min(1.6,16/depth)*q
            u.star(x,y,8*scale,fade(signal,z))
            if y>390 or abs(x-960)>506:
                with u.at(x,y,scale):
                    u.line(0,9,0,34,fade(signal,z*.77),1.)
                    mono(f'{i+1:02}',0,-44,22,.9*z,.5,ink)
                    mono(MEM[i],0,-16,20,.98*z,.5,signal)
        idx=min(11,max(0,int((bob+2)//6)))
        mono('X   /   THE CROSSING',136,94,21,.87,0,ink,3)
        mono(f's = {bob:05.2f}    /    72.00',1782,94,21,.84,1,ink,2)
        symbols=['advance( you, path );','if (you.outside) return;','echo( me );','while (me.trapped)']
        line=symbols[('walk','pass','wait','hold').index(k)]
        mono(line,145,939,24,.79*a)
        mono('['+f'{idx+1:02}'+']  '+GLYPHS[idx],1776,942,24,a*.93,1,signal)
    if k=='liberty':
        z=envelope(194.24,198.1,t,.96,.61)
        u.text('you.free = true',963,227,44,fade('041836',z),'mono',.5,4,4)
        u.text('you.free = true',963,227,44,fade(ink,z),'mono',.5,4)
