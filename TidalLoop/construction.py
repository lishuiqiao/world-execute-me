"""Geometry performed in the same coordinates as the voice and pearl."""
from ink import *

R=245.
L=tau*R
def unfolding(t):
    return ease(35.87,36.86,t)
def ribbon(q,s,off=0):
    """s = arclength / circumference, about a fixed midpoint. |dP/ds| = 2*pi*R."""
    k=1-q
    a=tau*k*s
    x=mix(1287,960,q)
    y=mix(672,811,q)
    if k<1.e-6:return x+L*s,y+off,0.
    return x+sin(a)*(R/k+off),y-R/k+cos(a)*(R/k+off),-a
def circlePearl(t):
    q=unfolding(t)
    turn=(t-33.412)*.768
    s=(turn+.5)%1.-.5
    if t>35.87:
        start=((35.87-33.412)*.768+.5)%1-.5
        s=mix(start,.5,q)
    return ribbon(q,s)[:2]
from spatial import sinePoint,slope,section as sinusoid

def circle(u,d):
    t=d.t;q=unfolding(t);a=1-q
    x=1287;y=427;r=R
    p=d.white;c=d.red;b=d.ice
    h=d.hit
    X,Y=circlePearl(t);angle=(t-33.412)*.768*tau
    # Pencil of chords. Its envelope is the cardioid of a circle rolling on a circle.
    a*=1-ease(.12,.52,q)
    if a>.008:
        for i in range(108):
            phi=tau*i/108;psi=2*phi+angle*.39
            u.line(x+r*sin(phi),y+r*cos(phi),x+r*sin(psi),y+r*cos(psi),fade(b,a*(.17+.13*cos(phi-angle)**2)),1.03)
        for radius in (76,151,208,279,326):
            u.dot(x,y,radius,fade(b,a*.53),1)
        for i in range(24):
            A=i*pi/12
            u.line(x+72*cos(A),y+72*sin(A),x+324*cos(A),y+324*sin(A),fade(b,a*.41),1.)
            tx,ty=x+345*cos(A),y+345*sin(A)
            if i%3==0:
                u.text(str((-i*15)%360)+'°',tx,ty+7,20,fade(p,a*.89),'mono')
            else:u.dot(tx,ty,2,fade(c,a))
        for i in range(12):
            A=i*30+t*31
            u.arc(x,y,297,A,18+9*sin(i*8+t*2)**2,fade(c,a*.67),2.7 if i%4==0 else 1.12)
        u.line(x-415,y,x+411,y,fade(p,a*.75),1.28)
        u.line(x,y-314,x,y+384,fade(p,a*.75),1.28)
        u.dot(x,y,5.5,fade(p,a))
        u.line(x,y,X,Y,fade(c,a),3.6)
        u.line(X,Y,X,y,fade(c,a),1.75)
        u.line(X,y,x,y,fade(c,a),3.05)
        u.dot(X,y,4.4,fade(p,a))
        u.dot(x,Y,4.4,fade(p,a))
        for j in range(22):
            u.line(x+(X-x)*j/22,Y,x+(X-x)*(j+.57)/22,Y,fade(p,a*.58),1.3)
        u.arc(x,y,65,0,-((degrees(angle)-90)%360),fade(c,a),2)
        u.text('r',.5*(X+x)+21,.5*(y+Y)-13,48,fade(p,a),'it')
        u.text('O',x-20,y+29,26,fade(p,a),'it')
        from libretto import perimeter
        perimeter(u,d,x,y,268,'cos θ    /    sin θ    /    ( x , y )    /    x² + y² = r²    /    2πr    /    ',20,-.074*t,1,.87*a,c)
        # Measured coordinates of the exact moving point, expressed in units of r.
        u.text(f'P / r   ( {sin(angle):+.3f} , {-cos(angle):+.3f} )',x,848,28,fade(p,a),'mono')
    for offset,w,col in [(-10,1.15,b),(0,4.3,c),(9,1.36,p),(25,1.04,b)]:
        path=poly([ribbon(q,i/288-.5,offset)[:2] for i in range(289)])
        u.draw(path,None,col,w)
    for i in range(121):
        s=i/120.-.5
        x1,y1,_=ribbon(q,s,9)
        x2,y2,ang=ribbon(q,s,(46 if i%10==0 else 21 if i%2==0 else 17))
        u.line(x1,y1,x2,y2,p if i%10==0 else b,2.5 if i%10==0 else 1.24)
        if i%10==0:
            u.dot(x1,y1,4.3,c)
            if q>.49:
                with u.at(x2,y2,1,degrees(ang)):
                    u.text(f'{i//10:02}',0,28,18,fade(p,ease(.49,1,q)),'mono')
    if q>0:
        # A constant arclength is maintained through every intermediate shape.
        A=ease(.39,.77,q)
        u.text('C = 2πr',962,371,132,fade(p,A),'it')
        u.text('L / r   =   6.283185307179586',965,439,24,fade(c,A),'mono',.5,3)
        if d.voiced and d.i==17:
            from libretto import glyph
            msg=d.word[2];f=sat(d.phrase/(d.word[1]-d.word[0]))
            for i,ch in enumerate(msg):
                v=i/(len(msg)-1)
                s=.858*(v-.5)
                amp=exp(-89*(v-1.34*f+.14)**2)
                xx,yy,ang=ribbon(q,s,-38-33*amp)
                glyph(u,d,ch,xx,yy,103,blend(p,c,amp),degrees(ang),.92+amp*.14,'serif',True,envelope(.10*v,1,f,.12,.085))

def modes(t):
    # Integer standing modes exchange at two vocal attacks, with a brief superposition.
    return ease(104.11,104.52,t)+ease(106.08,106.57,t)
def plate(u,d):
    k=modes(d.t);c=d.red;b=d.ice;p=d.white
    mode=['( 2, 3 )','( 3, 5 )','( 4, 7 )'][round(k)]
    u.text('ψ(x,y) = 0',122,244,61,p,'it',0)
    u.text('m , n   =   '+mode,128,306,24,c,'mono',0)
    u.text('sin(mπx) sin(nπy)',1770,824,26,p,'mono',1)
    u.text('− sin(nπx) sin(mπy)',1770,863,26,c,'mono',1)
    for i in range(12):
        a=pi*i/6+d.t*.26
        u.arc(960,479,439,30*i+d.t*15,19,fade(b,.68),1.3)
        u.dot(960+439*cos(a),479+439*sin(a),3.4,c)
