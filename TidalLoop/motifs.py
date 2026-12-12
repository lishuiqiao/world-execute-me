"""Drawn props and recurring themes. Run once to generate the standalone vector studies."""
from whale import *
from score import ROOT
from functools import lru_cache
import random
CORAL='589dd3';AQUA='81f6ff';MILK='f1f7fb';GOLD='c9e0f1';INK='101b42'
R=random.Random(806)
seeds=[tuple(R.random() for _ in range(6)) for _ in range(440)]

def aubergine(u):
    u.draw('M46 -121 C-5 -143 2 -46 -77 -27 C-193 -4 -157 143 -52 146 C81 148 188 -103 46 -121Z',
        radial(-45,2,181,'6fabd9','2c6c9e','1b4362','211749'),K,3.75)
    u.draw('M72 -84 C95 0 13 116 -84 129 C4 150 118 4 72 -84','1b4261')
    u.draw('M45 -110 Q21 -95 10 -61 L39 -77 45 -48 78 -77 105 -61 Q98 -113 78 -116 Q121 -138 100 -166 L84 -162 Q94 -129 56 -127 Q14 -130 2 -102Z',vert(-156,-66,'b5d4ec','43807c','125471'),I,3)
    u.draw('M-122 43 Q-101 2 -54 -4',None,'a2c9e7',13);u.oval(-130,64,4,6,W)
def tomato(u):
    u.draw('M1 -91 C88 -148 173 -50 144 38 C116 138 -58 153 -127 59 C-192 -45 -90 -153 1 -91Z',
        radial(-53,-48,212,'a2c9e7','4c97d0','2a6796','22537a'),'193f5c',4)
    u.draw('M-3 -106 Q-108 -106 -132 -15 M-28 104 Q31 113 75 67 Q113 32 110 -36',None,fade('accfe9',.55),3.4)
    u.draw('M-110 -47 Q-67 -89 -47 -73 Q-75 -54 -110 -47',fade('f1f7fb',.86))
    u.oval(-115,-31,8,4.4,'e6f1f9')
    u.draw('M-4 -100 Q-33 -115 -99 -92 Q-54 -94 -20 -81 L-44 -49 Q-7 -53 6 -81 Q31 -62 65 -63 L36 -91 Q66 -101 102 -83 Q65 -110 10 -103 Q9 -137 44 -142 L33 -158 Q-4 -151 -4 -100Z',vert(-148,-53,'9dc6e5','54936b','114b50'),I,3.3)
def cat(u):
    # Tabby, painted independently of the protagonist
    u.draw('M64 64 C240 126 174 5 227 -54',None,K,41)
    u.draw('M64 64 C240 126 174 5 227 -54',None,'62a4d6',35)
    for k in range(3):u.line(206-9*k,-38+31*k,234-10*k,-28+31*k,'2b6a9b',9)
    u.oval(22,31,123,98,vert(-71,129,'71acda','b3d3eb','e6f0f8'),I,4)
    for j in [-1,1]:
        with u.at(-19,0,j,0,1):
            u.draw('M41 -76 L113 -155 Q128 -163 114 -45Z','78b0dc',I,4)
            u.draw('M71 -76 L106 -134 L100 -57Z','3c8dcc')
            u.oval(57,107,37,23,'edf5fa',I,3.5)
    u.oval(-19,-27,115,99,radial(-51,-41,130,'b1d2eb','87b9df','4894cf'),K,4)
    u.oval(-19,12,85,55,'e9f2f9')
    u.draw('M-52 -120 L-36 -86 -35 -125 -19 -93 -3 -125 2 -83 16 -121',None,'2f74a9',7)
    for j in [-1,1]:
        with u.at(-19,0,j,0,1):
            u.draw('M0 11 Q17 37 30 13 M22 -9 Q39 -29 66 -14',None,K,5)
            for i in range(3):u.line(76,2+i*11,142,(-10+25*i),I,2.1)
            u.oval(55,6,13,6,'7ab1dc')
    u.draw('M-31 2 L-7 2 -19 13Z','3076ad',I,1.5)

def planet(u,x,y,r,a,t,fn):
    with u.at(x,y,r/300,a):
        u.glow(0,0,456,AQUA,.25)
        u.dot(0,0,275,radial(32,-22,324,fade('102762',.23),fade('273b7a',.58),fade('86fbff',.89)))
        u.dot(0,0,275,fade(W,.8),1.6)
        u.arc(0,0,266,201,40,W,6)
        for i in range(3):
            u.arc(0,0,303+9*i,-24+i*55+t*16,79,fade(GOLD,.75),1.3)
        with u.at(0,0,1.2,5*sin(t*3.4)):fn(u)
        with u.at(0,0,1,-24):
            u.arc(0,0,304,0,0,GOLD,1)
            u.c.drawArc(sk.Rect.MakeLTRB(-360,-78,360,78),-14,204,False,pen('d9e9f5',3))
            u.star(248,56,32,W);u.star(-193,67,13,AQUA)
            u.dot(360*cos(t*3.4),78*sin(t*3.4),6,W)

def dial(u,x,y,r,angle,hue=GOLD,weight=.69,ticks=72,numbers=False):
    with u.at(x,y,r/400,angle):
        for rr,w in ((337,1.4),(345,1.3),(383,2.6),(401,.85)):
            u.dot(0,0,rr,fade(hue,weight),w)
        for i in range(ticks):
            a=i*tau/ticks;l=347 if i%6==0 else 358 if i%3==0 else 368
            u.line(l*cos(a),l*sin(a),378*cos(a),378*sin(a),fade(hue,weight),4 if i%6==0 else 1.3)
        for i in range(12):
            ang=tau*i/12-pi/2
            u.dot(392*cos(ang),392*sin(ang),3.3,hue)
            if numbers:
                with u.at(308*cos(ang),308*sin(ang),1,i*30):
                    u.text(['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI'][i],0,10,34,MILK,'rom')
        for i in range(4):
            a=pi*i*.5
            u.star(399*cos(a),399*sin(a),17,MILK)
def formulas(u,d):
    t=d.t;k=d.shot;n=k-8;j=1 if n%2==0 else -1
    x=960-366*j;y=431
    a=2.29*t
    u.glow(x,y,543,'155592',.5)
    dial(u,x,y,365,t*9,GOLD,.48)
    if n==0:
        v=[]
        for i in range(8):
            X,Y,Z=[1 if i&h else -1 for h in (1,2,4)]
            A=X*cos(t)-Y*sin(t);B=X*sin(t)+Y*cos(t)
            xx=x+171*A;yy=y+140*(Z*cos(.81*t)+B*sin(.81*t));v.append((xx,yy))
            for l in (1,2,4):
                if i&l:
                    u.line(xx,yy,*v[i-l],AQUA,2)
                    for m in range(1,7):
                        u.dot(mix(xx,v[i-l][0],m/7),mix(yy,v[i-l][1],m/7),3,fade(W,.83))
            u.dot(xx,yy,8,GOLD);u.glow(xx,yy,32,GOLD,.8)
        for i in range(112):
            b=i*.056+t
            u.dot(x+232*cos(b),y+165*sin(2*b),2.3+(i%3),fade('ffffff',.48))
    if n==1:
        u.dot(x,y,274,fade(INK,.58));u.dot(x,y,274,W,3)
        u.arc(x,y,274,0,degrees(a)%360,GOLD,10)
        u.line(x,y,*d.cursor,W,3);u.dot(x,y,7,W)
        u.line(x-274,y,x+274,y,AQUA,1.5)
        u.text('2πr',x,y-21,87,MILK,'it')
    if n==2:
        for i in range(17):
            pts=[(x+n0,y+124*sin(n0*.011+a-.073*i)+5.4*i) for n0 in range(-430,431,5)]
            u.draw(poly(pts),None,W if i==0 else fade(AQUA,.69-i*.035),3 if i==0 else 1.5)
        X,Y=d.cursor;v=1.364*cos((X-x)*.011+a)
        u.line(X-173,Y-173*v,X+173,Y+173*v,GOLD,4)
        u.dot(X,Y,12,CORAL)
    if n==3:
        for i in range(12):
            pts=[(x+(315-i*8)*cos(r*.02618),y+(134+i*6)*sin(2*r*.02618+i*.041*sin(t*2))) for r in range(241)]
            u.draw(poly(pts),None,MILK if i==0 else fade('8bf6ff',.64-i*.037),3.5 if i==0 else 1.51)
        for i in range(6):
            v=a+i*pi/3
            u.star(x+315*cos(v),y+134*sin(2*v),12+i*4,GOLD)
    line=['( x , y , z )','C = 2πr','y = sin(x)','lim   x → ∞'][n]
    u.text(line,x,856,43,MILK,'it')
def study():
    s=sk.FILEWStream(str(ROOT/'Keepsakes.svg'))
    c=sk.SVGCanvas.Make(sk.Rect.MakeWH(2100,750),s);u=Ink(c)
    u.box(0,0,2100,750,vert(0,750,'071634','144678'))
    for j,f in enumerate([aubergine,tomato,cat]):planet(u,350+j*700,370,268,0,.1,f)
    del u,c;s.flush()
if __name__=='__main__':study()
