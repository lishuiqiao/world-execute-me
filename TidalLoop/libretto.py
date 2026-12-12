"""Glyph choreography. A line of song supplies both the geometry and its moving type.
All per-letter paths are deterministic at any time, including backwards playback."""
from direction import *
from construction import slope,sinePoint
import re
@lru_cache(160)
def accents(i):
    # Text positions are aligned to local attack peaks, with syllable lengths as a prior.
    a,b,msg,_=lines[i]
    words=list(re.finditer(r'\S+',msg))
    mass=np.array([.73+len(m.group())**.65 for m in words])
    z=np.r_[0.,np.cumsum(mass)]/mass.sum()
    flags=[]
    for u,v in zip(z[:-1],z[1:]):
        c=a+(b-a)*u
        reach=min(.115,(b-a)*(v-u)*.36)
        ids=np.arange(max(int(a*120),int((c-reach)*120)),max(1,int((c+reach)*120)+1))
        weight=spectrum[ids,3]+.24*spectrum[ids,1]-.37*((ids/120.-c)/max(.01,reach))**2
        flags.append(ids[weight.argmax()]/120.-a)
    return [flags[max(0,bisect_right([w.start() for w in words],k)-1)] for k in range(len(msg))]

@lru_cache(430)
def run(msg,face,size,tracking):
    pairs=letters(msg,face,size)
    tot=sum(w+tracking for _,w in pairs)-tracking
    x=-tot/2
    arr=[]
    for i,(ch,w) in enumerate(pairs):
        if not ch.isspace():
            arr.append((i,ch,x+.5*w,(x+.5*w)/max(1.,tot)))
        x+=w+tracking
    return tot,arr

def glyph(u,d,c,x,y,sz,p,angle=0,z=1,face='serif',cut=True,alpha=1):
    if not .02<z<12 or alpha<.015 or x<-230 or x>2150 or y<-150 or y>1230:return
    with u.at(x,y,z,angle):
        if cut:u.text(c,0,0,sz,fade(d.bg,.83*alpha),face,sw=max(2,sz*.09))
        u.text(c,0,0,sz,fade(p,alpha),face)

def stream(u,d,path,txt,sz=20,qty=65,spin=0,ink=None,face='mono',weight=.65,step=1,flow=1):
    """A periodic inscription on an arbitrary projected curve, including its back side."""
    if not txt:return
    txt=txt+'   /   '
    for i in range(0,qty,step):
        ch=txt[i%len(txt)]
        if ch.isspace():continue
        at=(i/qty+spin)%1
        X,Y,Z=path(at)
        A,B,_=path(at+.0006)
        z=max(.14,Z)
        glyph(u,d,ch,X,Y,sz,ink if ink else (d.red if ch in '=/+()' else d.white),degrees(atan2(B-Y,A-X))+(180 if flow<0 else 0),z,face,False,min(1,z*weight))
def perimeter(u,d,x,y,r,txt,sz=22,spin=0,ratio=1,wt=.68,ink=None,tilt=0):
    def arc(v):
        a=tau*v
        X=r*cos(a);Y=r*ratio*sin(a)
        return x+X*cos(tilt)-Y*sin(tilt),y+Y*cos(tilt)+X*sin(tilt),1+(1-ratio)*.39*sin(a)
    stream(u,d,arc,txt,sz,int(tau*r*(.57+.33*ratio)/(sz*.7)),spin,ink,weight=wt)

@lru_cache(120)
def pixels(message,face):
    # Treat the rasterised outline of our own glyph run as a particle emitter.
    f=font(face,116); w=math.ceil(f.measureText(message))+14
    im=sk.Surface(w,163)
    cv=im.getCanvas();cv.clear(0);cv.drawSimpleText(message,7,117,f,pen('ffffff'))
    a=im.toarray()[:,:,3]>82
    edge=a&~(np.roll(a,2,axis=0)&np.roll(a,-2,axis=0)&np.roll(a,2,axis=1)&np.roll(a,-2,axis=1))
    rng=np.random.default_rng(3001+sum(map(ord,message)))
    y,x=np.nonzero(edge|(a&(rng.random(a.shape)<.115)))
    ix=rng.choice(len(x),min(len(x),6200),replace=False)
    return (x[ix].astype('f')-w*.5)/116,(y[ix].astype('f')-117)/116,rng.random((5,len(ix)),dtype='f')
def dust(u,d,msg,x,y,sz,face='serif',style=0,phase=None):
    X,Y,R=pixels(msg,face)
    P,S,J,H,F=R
    if phase is None:phase=sat(d.phrase/(d.word[1]-d.word[0]))
    z=np.clip(phase*(2.25 if style!=3 else 1.9)-.67-.39*S+.18*np.sin(X*.73),0,1)
    z=z*z*(3-2*z)
    arrive=1-ease(.0,.26,phase)
    a=d.t*2+P*6.283
    px=X*sz+x;py=Y*sz+y
    if style==1:   # Ink fed through the mouth of the bridge
        az=H*tau
        v=-1+2*(min(12,d.i-85)-.91+.89*P)/12
        tx,ty=road(d,v,(J-.5)*1.84)
        z=np.clip((phase-.17-P*.39)*2.45,0,1)
        z=z*z*(3-2*z)
        px=px*(1-z)+z*tx+(H-.5)*194*np.sin(z*pi)
        py=py*(1-z)+z*ty-(110+J*198)*np.sin(z*pi)+14*np.sin(az)*z
    elif style==2:
        w=np.sign(X)
        px+=z*(w*380+154*np.sin(7*Y+2*a))+(F>.84)*91*np.sin(41*Y+d.t*7)
        py+=z*(325*np.cos(4*J+X)-122*np.sin(a))
    elif style==3:
        q=P*tau
        tx=960+635*np.sin(q)**3
        ty=464-36*(13*np.cos(q)-5*np.cos(2*q)-2*np.cos(3*q)-np.cos(4*q))
        px=px*(1-z)+tx*z+np.sin(pi*z)*178*np.sin(2*X+a)
        py=py*(1-z)+ty*z+np.sin(pi*z)*150*np.cos(X+a)
    else:
        px+=z*(95+231*J)*np.sin(a+3*S)
        py+=z*(130+260*H)*np.cos(a+S)+z*z*174
    px+=(P-.5)*485*arrive;py+=(J-.5)*308*arrive
    A=envelope(0,1,phase,.09,.19)
    if A<=.01:return
    for lo,hi,c,rad in [(0,.29,d.red,3.7),(.29,.55,d.ice,2.2),(.55,1,d.white,2.8)]:
        keep=(F>=lo)&(F<hi)
        uv=np.stack([px[keep],py[keep]],axis=-1).astype('f')
        if len(uv):u.c.drawPoints(sk.Canvas.kPoints_PointMode,[sk.Point(a,b) for a,b in uv.tolist()],pen(fade(c,A*.9),rad*(1+.24*d.hit)))

from causeway import road

def sing(u,d,x,y,width=1160,sz=102,kind='elastic',face='it',align=.5,txt=None,offset=0,ink=None,rot=0,track=None):
    """Local glyph motion on a curved baseline. Durations use note time, not frame number."""
    a,b,en,_=d.word
    msg=txt or en
    dur=b-a;f=sat(d.phrase/dur);t=d.t
    A=envelope(0,1,f,.058,.076)
    if not A:return
    if track is None:track=2 if face=='mono' else (5 if en.isupper() else -.7)
    sz=max(18,int(min(sz,sz*width/max(1,font(face,sz).measureText(msg)+(len(msg)-1)*track))))
    w,arr=run(msg,face,sz,track)
    cx=x+w*(.5-align)
    marks=accents(d.i)
    base=ink or d.white
    punct=d.red
    if kind=='code':
        # The sung operand is the argument of a function.
        with u.at(cx,y,1,rot):
            u.text('(', -w/2-26,3,sz*1.12,fade(punct,A),'mono')
            u.text(');',w/2+47,3,sz*1.12,fade(punct,A),'mono')
    if kind in ('shatter','collapse','bad','heart','build'):
        style={'build':1,'heart':3,'bad':2}.get(kind,0)
        dust(u,d,msg,cx,y,sz,face,style,f)
        if kind in ('shatter','bad','heart','build'):A*=1-.94*ease(.42,.88,f)
    # Optical motion layers. Staggered input and fragmentation use stable glyph indices.
    for i,ch,l,unit in arr:
        j=min(i+offset,len(en)-1);s=unit+.5
        onset=marks[j]
        rec=exp(-abs(d.phrase-onset-.028)*13)
        glint=exp(-76*(s-f*1.25+.11)**2)
        off=1-ease(.0+.092*s,.21+.083*s,f)
        end=ease(.77+.12*s,1.,f)
        alpha=A*(.94+.06*rec)
        z=1+.08*rec+.04*glint
        c=blend(base,punct,min(1,.67*rec+.82*glint))
        X=l;Y=0;ang=0
        fold=sin(unit*6.3+2.2*t)
        if kind in ('elastic','code','compact'):
            X*=1+.061*off-.055*end+.018*sin(d.beat*pi)
            Y=sz*((.22*off-.16*end)*fold-.067*glint-.097*rec)
            ang=fold*16*(off+end)
            if kind=='code' and (off>.31 or end>.65):
                ch='<>+?%(){}01[]='[(int(t*31)+i*7)%14];c=d.red
        elif kind in ('rise','wave','combine','live'):
            fr=5.1 if kind=='rise' else 8.5 if kind=='wave' else 4.1
            amp=28 if kind=='rise' else 59+24*d.lo if kind=='wave' else 82*(1-d.e) if kind=='combine' else 44*(1+.4*d.hi)
            arg=fr*unit-t*3.78
            Y=sin(arg)*amp
            ang=degrees(atan2(cos(arg)*amp*fr,w))
            if kind in ('combine','live'):
                y2=-Y*(1 if kind=='combine' else .71)
                glyph(u,d,ch,cx+X,y+y2,sz,d.red,-ang,.99,face,False,.59*A)
                u.line(cx+X,y+Y-8,cx+X,y+y2-8,fade(d.ice,.49*A),1.45)
        elif kind in ('arch','counter','wheel','well','echo'):
            radius=max(317,w*.44)
            omega=l/radius
            delta=.54*sin(t*1.64) if kind=='wheel' else .13*sin(4*t)
            if kind=='counter':delta=.94-.52*d.q
            if kind=='echo':delta=-.36+f*.41
            if kind=='well':radius*=1.16-.43*f;delta=2.72*f-1.58
            a=omega+delta
            X=sin(a)*radius;Y=radius*(1-cos(a));ang=degrees(a)
            if kind in ('well','counter','echo'):
                for layer in (1,2,3):
                    a1=a+(.046 if kind=='counter' else -.049)*layer
                    R=radius-13*layer
                    glyph(u,d,ch,cx+R*sin(a1),y+radius-R*cos(a1),sz,d.red,degrees(a1),z,face,False,A*(.47-layer*.12))
        elif kind=='tangent':
            m=slope(t)
            X=l/sqrt(1+m*m);Y=X*m;ang=degrees(atan2(m,1))
        elif kind=='surface':
            an=t*3.7+unit*5.07
            z*=1+.36*sin(an)
            Y=82*cos(an)
            ang=degrees(atan2(-sin(an)*82*5.07,w))
            glyph(u,d,ch,cx+X,y-Y,sz,d.ice,-ang,.79,face,False,.42*A)
        elif kind=='points':
            ang=(off*84+end*43)*sin(i*7.43)
            Y=off*164*cos(i*4.576+3)+end*199*cos(2*i)
            u.dot(cx+X,y+Y+17,3.2+glint*3.5,fade(d.red,A))
            u.line(cx+X,y+Y+17,cx+X,y+94+48*sin(i+t),fade(d.ice,.64*A),1.2)
        elif kind in ('shatter','collapse','heart','build','bad'):
            Y=(off+end)*sz*.32*sin(15*s+4*t)
            ang=37*(off+end)*sin(i)
            X*=1+.14*off+.13*end
            if kind=='collapse':
                X*=1-.91*ease(.45,1,f);ang+=190*end
                z*=1-.75*ease(.38,.96,f)
            if kind=='bad':
                z*=1+.16*sin(i+30*t);X+=d.damage*(117 if i%3==1 else -28)
                if (int(18*t)+i)%6==0:ch='[01!?]'[i%6]
            if kind=='build' and f>.15:
                n=d.i-85
                v=(n-1+s)/6-1
                xx,yy=road(d,v)
                xx2,yy2=road(d,v+.001)
                mix0=ease(.28+.21*s,.71+.28*s,f)
                X=mix(X,xx-cx,mix0)
                Y=mix(Y,yy-y,mix0)-sin(mix0*pi)*(117+50*sin(2*pi*s))
                ang+=degrees(atan2(yy2-yy,xx2-xx))*mix0
                z*=1-.73*mix0;alpha=max(alpha,mix0*.92*envelope(0,1,f,.1,.08))
        elif kind in ('loss','erode'):
            off0=ease(.27+.48*(1-s),.57+.41*(1-s),f)
            if kind=='loss':
                X+=291*off0*off0;Y+=(s-.5)*off0*188;ang+=96*off0
                alpha*=1-.96*off0
                glyph(u,d,'0',cx+l,y,sz,d.red,0,.7,'mono',False,A*off0*.71)
            else:
                Y+=off0**2*(120+294*sin(i*.7))
                ang=off0*(i%7-3)*53
                if off0>.18:ch='x01/'[i%4]
                alpha*=1-off0
        elif kind in ('diff','switch'):
            side=1 if unit>0 else -1
            an=pi*ease(.18,.8,f)
            if kind=='diff':
                X+=side*(61*off+141*end);Y=sin(t*4+unit*4)*26*side;ang=side*15*end
            else:
                X*=cos(an)
                Y=sin(an)*side*(104-117*abs(unit))
                ang=180*side*sin(an)*.6
                if cos(an)<-.25:c=d.red
        elif kind=='soft':
            X*=.89+.12*ease(.01,.92,f);Y=7*sin(2*t+unit*4)-18*glint
            z*=1-.66*off
        else:
            Y=off*61-26*end;z+=off*.22
        a=radians(rot)
        glyph(u,d,ch,cx+cos(a)*X-sin(a)*Y,y+cos(a)*Y+sin(a)*X,sz,c,ang+rot,z,face,True,alpha)

# Glyphs that form the machine are visible even on the caption-free print.
def machines(u,d):
    k=d.name;t=d.t;f=d.f
    if k in ('title','sleep','last','lens','deep','read','alone','contact','recover','current','horizon','eyes'):return
    if k=='point' or k=='blueprint':
        x=680 if k=='point' else 1279
        def cloud(v):
            a=tau*v
            h=2.53*t
            z=1/(1-.34*sin(a))
            return x+336*cos(a)*z,448+151*sin(a)*cos(h)*z+sin(h)*109*cos(a),z
        stream(u,d,cloud,'(x,y,z)   SET OF POINTS   dim = 3   P.map( rotate ) ',24,96,t*.085,weight=.94)
    if k in ('dimension','beacon'):
        for j in range(2):
            perimeter(u,d,954,482+j*59,689-j*54,'world[ t ]   +   NEW WORLD   /   simulation( delta )',24,(j*2-1)*t*.031,.23,.73,None,.18*sin(t*1.2))
    if k=='pairs':
        perimeter(u,d,961,444,527,'INDEX [F] := M    /    INDEX [M] := F   toggle()',21,t*.078,.57,.54,None,.22*cos(2*t))
    if k in ('blind','retro','clock','resonance','proof','prison'):
        x,rad,qty,spin,txt={
            'blind':(960,424,4,-.149,'DIZZY   ∂θ/∂t  '.replace('∂','d')),
            'retro':(628,423,1,-.107,'B.C.  <---  A.D.    travel( t )    t = -t'),
            'clock':(960,446,1,.074,'00:00  AM    06:00  AM    12:00 PM    06:00 PM '),
            'resonance':(662,383,1,.043,'you = f(me)   /   only( you )   SATISFACTION'),
            'proof':(960,445,1,-.053,'if (god) { return you; }  /   proof of existence  '),
            'prison':(960,447,2,.043,'while ( trapped )  { simulate(); }  /  while ( true )') }[k]
        for j in range(qty):
            perimeter(u,d,x,453,rad-j*68,txt,26 if k!='blind' else 32,t*spin*(1+.24*j)*(-1)**j,1,.91-j*.16,d.white if j%2==0 else d.red)
    if k in ('egg','tomato','tabby'):
        from cabinet import legend
        txt={'egg':'memory[0]  =  { eggplant : nutrients }','tomato':'memory[1]  =  { tomato : antioxidants }','tabby':'memory[2]  =  { tabby : purr(you) }'}[k]
        # The words sweep around the shoulders, leaving faces and paws clear.
        stream(u,d,lambda q:legend(k,t,tau*q),txt,22,4*(len(txt)+7),-.071*t,d.red,weight=.84)
    if k=='lobe':
        def eight(q):
            a=tau*q;rot=.4*sin(t*1.37)
            xx=422*cos(a);yy=227*sin(2*a)
            return 1323+xx*cos(rot)-yy*sin(rot),437+xx*sin(rot)+yy*cos(rot),1+.31*sin(a)
        stream(u,d,eight,'STIMULATIONS    /    chaos( I, you )',24,144,.073*t,weight=.78)
    if k in ('love','formula','eyes','answer'):
        from manifold import project,cardiac
        def heart(q):
            return project(d,cardiac(q*tau,1.13 if k!='eyes' else 1.11))
        if k=='answer':txt='QUESTION   /   f( you )    /    ANSWER'
        elif k=='eyes':txt='YOU ARE FREE    /    I AM TRAPPED'
        elif k=='formula':txt='z = 0    /    (x²+y²-1)³ = x²y³'
        else:txt='L O V E     /    F(x, y, z) = 0     /    solve( you )'
        stream(u,d,heart,txt,20 if k=='eyes' else 24,83 if k=='eyes' else 124,t*.053,d.white,weight=.89)
    if k=='swap':
        from manifold import project,strip
        def band(q):
            return project(d,strip(2*tau*q,.447))
        stream(u,d,band,'T( u, s ) = ( u + 2pi, -s )    /    switch( S, M )    /    T² = id',23,188,.052*t,d.white,weight=.89)
    if k=='trance':
        def stair(q):
            a=tau*q-.63*t
            size=343+114*sin(2.3*t)
            return 960+size*cos(a),455+size*sin(a),.83+.29*cos(a)
        stream(u,d,stair,'enter( you )    /    log( z ) ',23,94,.019*t,d.white,weight=.84)

def choreograph(u,d):
    logic(u,d)
    machines(u,d)
    if not d.voiced:return
    t=d.t;i=d.i;k=d.name;en=d.word[2];life=d.word[1]-d.word[0]
    f=sat(d.phrase/life);A=envelope(0,1,f,.074,.087)
    h=d.hit;R=d.red;P=d.white
    cap=en.isupper()
    def song(*args,**kw):sing(u,d,*args,**kw)
    def tag(msg,x,y,col=None,sz=28,al=.5):
        u.text(msg,x,y,sz,fade(col or R,A),'mono',al,2)
    def axis(x,y,width,msg,flip=False):
        reach=(.39+.61*ease(0,.5,f))*.96*width
        x=x+width if flip else x
        reach*=(-1 if flip else 1)
        u.line(x,y,x+reach,y,fade(R,A),1.55);u.star(x+reach,y,8+4*h,fade(R,A),t*95)
        tag(msg,x,y+48,P,26,1 if flip else 0)
    if k in ('current','voltage'):
        if i in (0,1):song(939,752,1460,104,'wave' if i==0 else 'code')
        if i==2:song(958,669,1282,135,'shatter','serif')
        if i==24:song(956,782,1270,134,'live')
        if i==25:
            song(457,698,617,151,'rise',txt='To AC')
            song(1449,698,614,151,'diff',txt='to DC',offset=6)
            tag('mean |I|  =  2 / π',960,765)
    elif k=='lens':
        song(492,464 if not cap else 458,726,100,'points' if i==3 else 'code' if i==4 else 'shatter','serif' if cap else 'it')
    elif k=='circle' and i==17:
        return  # already set in type on the changing arc
    elif k in ('blueprint','point','circle','surface','lobe','resonance','complete','egg','tomato','tabby','swap','formula'):
        x=155 if k in ('blueprint','circle','lobe','egg','tabby','swap','formula') else 1222
        x0=x-22 if x>990 else x
        K={'blueprint':'init( θ, Δt )','point':'P  =  { (x, y, z) }','circle':'C  =  2πr','surface':'r(θ) → 0    as θ → ∞','lobe':'dx/dt  =  σ(y - x)','resonance':'r  =  a + b cos(9θ)','complete':'φ  →  0.8    |    Δφ  →  0','egg':'store( seed, t )','tomato':'store( red, t )','tabby':'store( purr, t )','swap':'T² = I    /    (s, u) → (s, −u)','formula':'(x²+y²-1)³ = x²y³'}[k]
        if k in ('egg','tomato','tabby'):
            tag('memory [ '+str(['egg','tomato','tabby'].index(k))+' ]',x,229,R,25,0)
        elif k!='formula':
            tag('f( x ) = ' if k!='point' else 'P.map(   ',x,219,R,29,0)
        axis(x0,528,515,K)
        # Give the lyric the space normally occupied by the unknown of the equation.
        if i==15:
            song(x0,446,613,114,'rise','it',0)
        elif i==23:
            song(633,463,895,113,'surface','serif')
            tag('r → 0',x0+196,445,P,85)
        elif cap:
            song(x0+267,423,653,109,'shatter' if k!='formula' else 'heart','serif')
        elif i==122:
            song(x,279,784,106,'elastic','it',0,txt='I know the')
            song(x,414,733,77,'rise','it',0,txt='algebraic expression of',offset=11)
        else:
            split={6:10,12:9,13:11,16:11,21:13,22:9,33:14,36:14,44:9,45:11,47:9,48:11,50:9,51:11,60:9,65:9,68:13}
            if i in split and 0<split[i]<len(en):
                ix=min([m.start() for m in re.finditer(' ',en)],key=lambda q:abs(q-split[i]))
                song(x,320,582,65,'elastic','serif',0,txt=en[:ix])
                song(x0,449,621,116,'points' if k=='point' else 'rise' if k in ('surface','complete') else 'elastic','it',0,txt=en[ix+1:],offset=ix+1)
            else:song(x0+270,435,575,116,'switch' if i==61 else 'elastic')
    elif k=='dimension':
        song(959,174 if i==8 else 828,1390,106,'echo' if i==8 else 'shatter' if cap else 'elastic','serif' if cap else 'it')
    elif k=='sine':
        if i==20:
            sx,sy=sinePoint(t)
            song(sx,sy-17,926,139,'tangent','serif')
        else:
            song(1097,218,1315,113,'rise' if i==18 else 'elastic')
    elif k=='vibrations':
        if i==66:song(960,551,1303,149,'shatter','serif')
        elif i==64:song(1368,375,666,138,'elastic')
        else:song(794,862,1205,114,'combine')
    elif k=='interference':
        if cap:song(976,621,1421,137,'shatter','serif')
        else:song(960,569,1441,125,'combine')
    elif k=='blind':
        song(959,309 if i==26 else 270,1034,107,'arch' if i==26 else 'well')
    elif k=='retro':
        if i==28:song(634,281,909,90,'counter')
        else:
            song(622,255,840,109,'counter')
            tag('A.D.  <-  B.C.',1442,200)
    elif k=='contact':
        song(480,412,729,111,'rise' if not cap else 'collapse','serif' if cap else 'it')
    elif k in ('prison','proof','clock','pairs','trance'):
        if k=='prison':song(960,227,1103,102,'well' if cap else 'arch','serif' if cap else 'it')
        if k=='proof':song(959,704 if cap else 226,1171,108,'shatter' if cap else 'arch')
        if k=='clock':song(960,217,1198,103,'wheel')
        if k=='pairs':song(960,722 if i==56 else 322,1206,122,'diff' if i==56 else 'switch')
        if k=='trance':
            song(960,234,1036,99,'well')
            if i==63:perimeter(u,d,960,449,328,'THE TRANCE',47,-.25*t,.96,.8,R)
    elif k=='loss':
        n=i-70
        for j in range(n):
            tag('left' if j+1==n else '0',200+301*j,360+(-1)**j*175,d.ice,35)
        song(899+64*n,491,1404,118-6*n,'loss')
    elif k=='alone':
        if i==75:song(960,137,1097,73,'echo')
        else:song(960,872,1280,119,'collapse','rom',track=37)
    elif k=='delete':
        if i==79:
            song(960,522,1239,163,'shatter','serif')
        else:
            song(959,706,1550,115,'erode' if not cap else 'collapse','serif' if cap else 'it')
    elif k in ('refuse','error'):
        if i==85:
            for j in range(3):
                tag('throw( '+en+' );',952+166*sin(t*4+j),167+64*j,d.red,21+j*4)
            song(962,534,1466,139,'bad','mono')
        else:song(960,242,1354,109,'code' if i==84 else 'diff','it')
    elif k in ('rewrite','reveal'):
        n=i-85
        if n<=8:
            song(588+41*cos(n*1.6),367+33*sin(.96*n),882,118,'build','serif',track=6)
        else:
            song(1120+47*(n-9),316-14*(n-9),847,108,'build','serif',track=5)
    elif k=='numbers':
        if i<104:
            x=413+22*(i-98)
            song(x,545,534,137,'points','mono')
        else:song(959,354,1274,139,'shatter','serif')
    elif k in ('walk','pass','wait','hold'):
        if cap:song(954,468,1341,166,'shatter','serif')
        elif k=='walk':
            song(531,301+43*cos(d.phrase*2.),823,108,'elastic' if i==105 else 'rise')
        elif k=='pass':
            song(1011,287,1281,116,'combine')
        elif k=='wait':
            song(980,360,1360,105,'surface')
        else:
            song(975,316,1471,121,'arch' if i==114 else 'rise')
    elif k=='love':
        if i==118:song(960,520,1059,187,'heart','serif')
        else:song(966,474,1256,100,'rise' if i==116 else 'arch')
    elif k=='answer':
        if i==121:song(960,538,1264,194,'heart','serif')
        else:
            tag('f ( x ) = ?',315,269,R,51)
            song(953,796 if i==120 else 750,1411,117,'code' if i==119 else 'rise')
    elif k=='eyes':
        if i==124:song(1468,449,683,88,'soft')
        if i in (125,126):song(1463,483,625,104,'collapse' if i==126 else 'soft')
        if i==127:song(1473,479,684,121,'shatter','it')
    elif k=='last':
        u.text('return',691,706,47,d.ice,'mono',1)
        u.text(';',1268,706,47,d.ice,'mono',0)
        song(972,705,502,102,'collapse','mono')

@lru_cache(96)
def cellular(phrase):
    seed=np.unpackbits(np.frombuffer(phrase.encode('utf8'),np.uint8))
    seq=[np.resize(seed,(97,))]
    for n in range(78):
        a=seq[-1];seq.append(np.roll(a,1)^np.roll(a,-1))
    return np.asarray(seq)
def logic(u,d):
    """Small mechanisms under the voice. Every displayed register is calculated."""
    k=d.name;t=d.t;h=d.hit;w=d.white;r=d.red;ice=d.ice
    if k=='loss':
        # Unsent letters pass through a Rule 90 automaton. Columns fail by the repeated line.
        step=min(5,d.i-70);Y=767
        vanish=ease(114.88,113.9,t)
        at=int((t-110.9)*12.0)%51
        code=cellular(d.word[2])[at:at+20].copy()
        v=1-(step+sat(d.phrase/.88))/6.
        code[:,int(97*v):]=0
        iy,ix=np.nonzero(code)
        uv=[sk.Point(float(471+12*j+8*sin(.31*i+t*6)),float(717+9*i)) for i,j in zip(iy,ix)]
        if uv:u.c.drawPoints(sk.Canvas.kPoints_PointMode,uv,pen(fade(ice,.54*vanish),3.9))
        u.line(471+1164*v,701,471+1164*v,904,fade(r,.86*vanish),2.4)
        if t>111.59:return
        u.text('L ^ R',1672,818,28,r,'mono')
        u.text('xor( you, me )',1672,854,18,w,'mono')
    if k in ('blueprint','lobe','resonance','retro'):
        X=1230 if k in ('complete','resonance','retro') else 142
        Y=200 if k=='retro' else 865
        if k=='retro':
            Y=857
            u.text(f'τ  = {int(2048*cos(d.f*pi)):5d}',X+158,410,61,w,'mono')
            u.line(X-31,495,X+539,495,ice,2)
            for i in range(35):
                x=X-29+i*16.7
                u.line(x,495,x,495+9+(i%4==0)*14,w,1.5)
            u.star(X+254+278*cos(d.f*pi),495,19,r)
            u.text('R(−τ)',X+30,Y+51,28,r,'mono')
            X+=148
        if not d.voiced and k!='retro':return
        a=(t-52.55)*(-1 if k=='retro' else 1)
        cs,sn=cos(a),sin(a)
        mat=[[cs,-sn,0.],[sn,cs,0.],[0.,0.,1.]]
        if k=='lobe':
            xx,yy,zz=.1,.2,25.
            for _ in range(29+int(39*d.q)):
                xx,yy,zz=xx+.007*10*(yy-xx),yy+.007*(xx*(28-zz)-yy),zz+.007*(xx*yy-8/3*zz)
            mat=[[-10,10,0],[28-zz,-1,-xx],[yy,xx,-8/3]]
        for j,row in enumerate(mat):
            for n,val in enumerate(row):
                u.text(f'{val:+6.2f}',X+n*119+64,Y+j*27,21,fade(w if n==j else ice,.83),'mono')
        for j in (0,1):
            x=X-3+371*j
            u.line(x,Y-24,x,Y+62,r,1.4)
            for yy in (Y-24,Y+62):u.line(x,yy,x+11*(1-j*2),yy,r,1.4)
    if k in ('deep','read','horizon'):
        for j in range(12):
            txt=['phase','points','circle','tangents','eggplant','tomato','tabby','contact','isolation','memory','me','love'][j]
            alpha=.77*envelope(0,1,d.f,.22,.19)
            if k=='deep':
                from spatial import screen
                wx=-1.48+.265*j
                a=abs(wx)-.39*d.q
                z=.32*exp(-2.4*a*a)*cos(19*a)-.14*exp(-1.1*(a+.86)**2)*cos(11*a)
                x,y=screen(k,t,wx,0,z)
                u.line(x,y,x,882,fade(ice,alpha*.56),1.26)
                u.dot(x,y,3.3+h*2,fade(r,alpha))
                u.text(txt+'(t)',194+j*138,923,19,fade(w,alpha),'mono')
                u.line(x,882,194+j*138,906,fade(ice,.54*alpha),1.15)
                for p in range(7):
                    with u.at(x,y-26-p*33,1,0):
                        u.text(str(1 if ord(txt[p%len(txt)])&(1<<(int(t*7)%7)) else 0),0,0,19,fade(w,alpha*(1-p*.112)),'mono')
            if k=='read':
                a=t*.43+j*pi/6
                x,y=960+736*cos(a),459+358*sin(a)
                u.text(f'{j:02}. {txt}',x,y,21,fade(ice,alpha),'mono')
                u.line(x,y+15,960+.86*(x-960),459+.86*(y-459),fade(w,alpha*.6),1.2)
            if k=='horizon':
                x=223+j*131;y=493-170*sin(j*.75+t*2.)
                for n,ch in enumerate(txt):
                    z=ease(.28,.93,d.f)
                    a=n*3.93+1.89*j
                    u.text(ch,x+24*z*cos(a),y-30*n+z*(167+321*sin(a)),25,fade(r if j%3==0 else w,alpha*.83*(1-z)),'mono')
    if k in ('refuse','error'):
        a=t*2
        for j in (-1,1):
            for i in range(16):
                n=(int(31*t)*257+i*17)&0xffff
                x=944+j*(719+42*cos(a+.2*i)+40*d.damage*sin(i))
                y=227+i*36
                u.text(f'{n:04X}  ^  {n^0xffff:04X}',x,y,20,fade(r if i%4==0 else w,.65),'mono')
