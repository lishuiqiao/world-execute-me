"""The printed score is deliberately sparse at the moments that need silence."""
from direction import *
from motifs import seeds
# keyword, equation, horizontal position, baseline
forms={
'blueprint':('init( )','R(θ) · P + Δ',144,434),
'point':('P','pᵢ = (x, y, z)',1231,494),
'circle':('circle','x² + y² = r²',124,478),
'surface':('lim','r(θ) = exp(−0.116θ)',1202,490),
'lobe':('I','dx/dt = σ(y − x)',151,469),
'resonance':('you','r(θ) = a + b cos(9θ)',1203,471),
'complete':('us','φ = 0.8    /    Δφ = 0',1255,467),
'egg':('01','store(seed, t)',149,464),
'tomato':('02','store(red, t)',1245,464),
'tabby':('03','store(purr, t)',149,464),
'retro':('time','τ  ←  −τ',1243,488),
'swap':('T²','T( T(x) ) = x',150,464),
'formula':('love','(x² + y² − 1)³ = x² y³',131,478)}
# Code fragments belong to the little machine inside this film.
program={
'current':['const you = input();','let me = signal(0);','couple(me, you);'],
'lens':['me.listen(you);','phase = atan2(y, x);','me.wake();'],
'blueprint':['sample(x, y);','z = sin(t + x);','map(p => rotate(p));'],
'dimension':['plane.fold(theta);','depth += dt;','tide.start();'],
'point':['let p = [x,y,0];','lift(p, t);','rank = 3;'],
'circle':['x = r*cos(θ);','y = r*sin(θ);','plot(x, y);'],
'surface':['r = exp(-.116*θ);','z = .89 - 1.69*r;','θ += dθ;'],
'voltage':['I = sin(w*t);','I = abs(I);','dc = mean(I);'],
'retro':['t -= dt;','swap(past, future);'],
'interference':['let S = wave(me);','S += wave(you);','return S;'],
'lobe':['x += σ*(y-x)*dt;','y += (x*(ρ-z)-y)*dt;','z += (x*y-β*z)*dt;'],
'contact':['await you.touch();','record(t, X, Y);'],
'complete':['synchronize(me, you);','phase = 0.8;'],
'loss':['send(ping);','await echo;','return null;'],
'delete':['for (m of memory) {','  if (!m.has(you))','    forget(m);','}'],
'refuse':['assert(me !== you);','if (memory.size == 0)','   throw new Error();'],
'deep':['scan(depth);','integrate(f, 0, t);'],
'recover':['me.recall(you);','me.write(path);'],
'walk':['path += me.copy();','me.remove(layer);','you.advance();'],
'wait':['if (you.outside)','  continue;','else append(me);'],
'answer':['love = solve(f, t);','return you.free;'],
'formula':['z = 0;','solve( F(x, y, 0) == 0 );'],
'eyes':['exit.open();','you.free = true;','me.free = false;'],
'liberty':['you.position = exit;','close(me);'],
'horizon':['buffer.length = 0;','hold();']}
emphasis={2:'PROTECTION',5:'OBJECT CREATION',7:'INITIALIZATION',10:'SIMULATION',14:'DIMENSION',17:'CIRCUMFERENCE',20:'TANGENTS',23:'LIMITATIONS',27:'DIZZY',34:'STIMULATIONS',37:'SATISFACTION',40:'EXECUTION',43:'SIMULATION',46:'NUTRIENTS',49:'ANTIOXIDANTS',52:'ENJOYMENT',55:'EXISTENCE',66:'VIBRATIONS',69:'COMPLETION',76:'ISOLATION',79:'FRAGMENTS',82:'DISHEARTENED',85:'ILLEGAL ARGUMENTS',107:'EXECUTION',110:'EXECUTION',113:'EXECUTION',118:'L O V E',121:'L O V E',123:'L O V E',127:'L O V E'}
def cross(u,x,y,c,r=6):
    u.line(x-r,y,x+r,y,c,1.3);u.line(x,y-r,x,y+r,c,1.3)
def pearl(u,d):
    # The addressee is a pearl of light. Its wake follows the last 350 ms of the trajectory.
    x,y=d.cursor;t=d.t;h=d.hit;paper=d.pal==2
    rim='0081b1' if paper else '24f8ff'
    deep='084e90' if paper else '4482ff'
    heart='f3ffff'
    for j in range(len(d.path)-1,0,-1):
        x0,y0=d.path[j];x1,y1=d.path[j-1]
        f=1-j/22
        u.line(x0,y0,x1,y1,fade(deep,f*f*.25),.55+12*f)
        u.line(x0,y0,x1,y1,fade(rim,.89*f**1.66),.45+3.7*f)
        if j%3==1:
            a=atan2(y1-y0,x1-x0)+pi/2
            q=sin(t*8-.57*j)*(.8+j*.72)
            u.dot(x0+q*cos(a),y0+q*sin(a),.8+2*f,fade(heart if not paper else rim,.87*f))
    z=.94+.106*h+.036*sin(4*t)
    with u.at(x,y,z):
        u.glow(0,0,78,deep,.37 if paper else .58)
        u.glow(0,0,42,'16edff',.88)
        with u.at(0,0,1,13*sin(t*1.18),.062):u.glow(0,0,86,heart,.64)
        a=25*sin(1.33*t)-31
        for j in (1,-1):
            R=32+3.1*h if j>0 else 25+.95*h
            r=12+3.4*cos(t*1.55+j)
            with u.at(0,0,1,a if j>0 else 77+a*.41):
                u.oval(0,0,R,r,None,fade(rim if j>0 else deep,.94),1.58)
                b=j*t*3.72
                u.dot(R*cos(b),r*sin(b),3.35 if j>0 else 2.7,heart)
                u.dot(R*cos(b),r*sin(b),3.65,rim,1)
        u.dot(0,0,14.2,fade('072768',.75),2.36)
        u.dot(0,0,13.7,radial(-3,-4,20,'ffffff','b9faff','17dcf4','116bec'))
        u.dot(0,0,13.8,'e0ffff',1.1)
        u.star(-1,-1,11.3,heart,16*sin(3*t))
        u.dot(-4,-6,3,'ffffff')
def ornaments(u,d):
    t=d.t;k=d.name;q=d.q;f=d.f;v=d.e;h=d.hit;A=d.accent
    p=d.white;r=d.red;ice=d.ice
    if k in ('last','sleep'):return
    from causeway import NAMES
    if k in NAMES:return
    # Registration marks live on the paper, clear of the three solids.
    from cabinet import ITEMS,inscription
    border=inscription(k,t) if k in ITEMS else None
    def paper(x,y):
        if not border:return 1.
        cx,cy,a,b,r=border
        x-=cx;y-=cy
        return ease(.972,1.071,math.hypot((x*cos(r)+y*sin(r))/a,(y*cos(r)-x*sin(r))/b))
    # Registration marks and the fixed coordinate field.
    for x in (62,1858):
        for y in (62,1018):cross(u,x,y,fade(p,.62),8)
    if k not in ('alone','loss','eyes','title','lens','tunnel','liberty','deep','read'):
        for x in range(129,1820,118):
            for y in range(143,914,118):
                u.dot(x,y,1.25,fade(p,.22*paper(x,y)))
    if k not in ('title','alone','loss','eyes','lens','read','liberty','horizon'):
        chapter=chapters[d.chapter]
        u.text(f'{d.chapter+1:02}    {chapter[2].upper()}',95,71,23,fade(p,.88),'mono',0,2)
        u.text(f'{t:07.3f}   /   212.323',1822,71,19,fade(p,.81),'mono',1,1)
    for i,(x,y,z,a,b,c) in enumerate(seeds[:65]):
        if k in ('alone','loss') and t>=114.85:break
        X=(x*2010+11*t*z)%2010-45;Y=(y*1140-18*t*a)%1140-30
        if k=='alone' and (X-960)**2+(Y-540)**2<405**2:continue
        visible=paper(X,Y)
        if d.girl:
            from portrait import on_head
            cx,cy=on_head(d.girl,0,164)
            visible*=ease(112.,147.,math.hypot(X-cx,Y-cy)/d.girl.scale)
        if visible<=0:continue
        if i%13==0:u.star(X,Y,5+c*8,fade(p,.62*visible),14*sin(t+c))
        else:u.dot(X,Y,.7+1.6*c,fade(p,(.46+.19*sin(t+b))*visible))
    if k in forms and not d.voiced and not (k=='circle' and t>35.9):
        kw,eq,x,y=forms[k];left=x<900
        kw=kw.replace('f⁻¹','inverse')
        eq=eq.replace('f⁻¹( f(x) ) = x','g( f(x) ) = x').replace('ᵢ','').replace('≡','=').replace('←','<–').replace('⁻','−')
        with u.at(x-26*(1-A),y,1+.015*h):
            label={'tomato':'02   /   FRUIT','egg':'01   /   SEED','tabby':'03   /   PURR','point':'P  ∈  R³'}.get(k,kw)
            if k in ('egg','tomato','tabby'):
                u.text('memory',0,-132,66,fade(p,A),'it',0)
                u.text(label,0,0,59,fade(r,A),'mono',0,2)
            else:
                if k=='point':label='P(x)'
                u.text(label,0,0,(119 if len(label)>6 else 163) if len(label)>2 else 222,fade(p,A),'it',0,-7)
            u.line(4,51,4+361*A,51,fade(r,A),2)
            u.star(4+361*A,51,9,r)
            u.text(eq,4,116,35,fade(p,.92*A),'serif',0)
    if k in program and k not in ('eyes','lens','contact','recover','horizon','voltage','interference','deep') and not (k=='circle' and t>35.9) and (d.i not in emphasis or d.phrase>1.):
        x=151 if k not in forms or forms[k][2]<900 else 1257
        if k in ['contact','lens','eyes','recover']:x=1262 if k in ['recover','eyes'] else 150
        yy=734 if k not in ['current','voltage','sine','loss','delete','walk','horizon'] else 741
        if k=='answer':yy=572
        opacity=ease(115.72,115.21,t) if k=='loss' else 1.
        blocks=program[k]
        count=int((sum(map(len,blocks))+3)*sat(f*1.67))
        for i,line in enumerate(blocks):
            msg=line[:max(0,count)]
            if 0<=count<len(line):msg+='▏'
            if msg:
                u.text(str(i+1).zfill(2),x-18,yy+30*i,16,fade(ice,.91*opacity),'mono',1)
                u.text(msg.replace('▏','_'),x,yy+30*i,23,fade(p,.84*opacity) if i!=len(blocks)-1 else fade(r,opacity),'mono',0)
            count-=len(line)

def action(u,d):
    t=d.t;k=d.name;q=d.q;f=d.f;v=d.e;h=d.hit;A=d.accent
    p=d.white;r=d.red;ice=d.ice
    if k=='current':
        with u.at(970,268,1+.033*h):
            u.text('f',-47,0,141,p,'it',1)
            u.text('(t)',-33,0,129,p,'rom',0)
            u.dot(-165,-47,7,r)
            u.text('= 0' if f<.26 else '= 1',133,-21,56,r,'mono',0)
        for j in (-1,1):
            x=960+j*213
            u.line(x,233,x+j*455*v,233,fade(p,.61),1)
    if k=='lens' and not d.voiced:
        u.text('wake',144,449,161,p,'it',0,-6)
        u.text('01    |    SIGNAL FOUND',152,524,20,r,'mono',0,3)
    if k in ('title','sleep'):
        if k=='title':
            with u.at(125-90*(1-A),446,1+.045*v):
                u.text('M I L I',3,-198,27,fade(r,A),'sans',0,3)
                u.line(120,-207,368,-207,fade(ice,A),1.17)
                u.text('world.',0,0,181,fade(p,A),'serif',0,-8)
                u.text('execute',0,153,148,fade(p,A),'it',0,-6)
                u.text('(me);',462,147,129,fade(r,A),'it',0,-6)
                u.text('潮 汐 回 环',7,253,36,fade(p,A),'cn',0,5)
                u.text('T I D A L   L O O P',303,252,25,fade(ice,A),'mono',0)
        else:
            leave=ease(209.86,210.23,t)
            P=fade(p,1-leave);I=fade(ice,1-leave)
            if leave<1:
                with u.at(0,38*leave):
                    u.text('Mili   /   world.execute(me);',960,620,46,P,'serif')
                    u.text('潮 汐 回 环      •      T I D A L    L O O P',960,687,22,I,'cn')
                    u.text('溟月  ©  上善无形    /    女仆版  ZipZipPipe    /    CC BY-NC-SA 4.0',960,806,21,fade(P,.86),'cn')
                    u.text('NONCOMMERCIAL FAN FILM     ·     AI-ASSISTED CODE',960,865,16,I,'mono',.5,2)
            if t>=210.17:
                call='if (you.replay())'
                consequence='me.free = false;'
                a=ease(210.17,210.52,t)
                b=ease(210.58,211.03,t)
                with u.at(960,500):
                    u.text(call[:int(18*a)],-14,0,51,fade(p,a),'mono',1)
                    u.text(consequence[:int(17*b)],16,0,51,fade(r,b),'mono',0)
                    if b>.95 and int(t*4)%2==0:u.box(486,-37,15,42,r)
                for j in range(12):
                    x=806+28*j
                    u.line(x,620,x+13,620,fade(ice,a),1.5)
                    if 12*b>j:u.line(x,620,x+13,620,fade(r,b),3.6)
    if k in ['tunnel','beacon','dimension','prison','blind','trance','horizon']:
        for i in range(5):
            ang=18*t+i*72
            u.arc(960,448,412-i*9,ang,41+i*4,fade(p,.47-.05*i),1.4)
            u.star(960+(412-i*9)*cos(radians(ang)),448+(412-i*9)*sin(radians(ang)),10,r,ang)
    if k=='tunnel':
        for j in range(11):
            z=(j/11+t*.616)%1
            with u.at(960+210*cos(t*1.37),444,.29+z*1.73,360*j/11+7*t):
                u.text(['dt','dx','∆t','φ(t)','e^iπ','sin(x)','f(z)','∂y','θ','Σ','xy'][j].replace('∆','Δ').replace('∂','d'),0,239+157*z,27,fade(p,sin(z*pi)),'it')
    if k in ('circle','sine','vibrations'):
        from construction import circle,sinusoid,plate
        {'circle':circle,'sine':sinusoid,'vibrations':plate}[k](u,d)
    if k=='voltage':
        u.text('I = sin(ωt)' if t<45.9 else ('|I| = |sin(ωt)|' if t<46.62 else 'I = 2/π'),146,209,63,p,'it',0)
        u.text('INPUT' if t<45.9 else 'FULL WAVE' if t<46.62 else 'DC COMPONENT',1773,190,23,r,'mono',1,3)
    from manifold import KIND,annotate
    if k in KIND:annotate(u,d)
    from cetacean import OCEAN,inscriptions,RING_SHOTS
    if k in OCEAN:inscriptions(u,d)
    if k in ('clock','pairs','prison','proof'):
        for i in range(120):
            a=i*pi/60
            if i%10==0:
                u.dot(960+403*cos(a),441+403*sin(a),4,r)
            u.line(960+407*cos(a),441+407*sin(a),960+(417+i%5)*cos(a),441+(417+i%5)*sin(a),fade(p,.44),1)
        if k=='clock':
            u.text('AM' if f<.5 else 'PM',327,480,142,p,'it')
            for dst,phase in [(323,f),(1598,(f+.5)%1)]:
                if dst>960:u.text('PM' if f<.5 else 'AM',dst,480,142,r,'it')
                hour=int(phase*24)%12 or 12
                u.text(f'{hour:02}:{int(phase*1440)%60:02}',dst,555,44,r if dst<960 else p,'mono')
                u.text('YOU' if dst<960 else 'ME',dst,333,21,fade(p,.79),'mono',.5,5)
                with u.at(dst,665):
                    u.line(-119,0,119,0,fade(ice,.7),1.1)
                    path=[(i*3.36-118,31*cos((i/70+phase)*tau)) for i in range(71)]
                    u.draw(poly(path),None,fade(r if dst<960 else p,.69),2.32)
                    u.dot(*path[35],5.6,p)
                    u.line(0,-40,0,40,fade(ice,.59),1.5)
            u.text('Δt = 12 h',960,989,21,fade(r,.78),'mono',.5,3.2)
        elif k=='pairs':
            for j,l in [(-1,'F'),(1,'M')]:
                u.text(l,960+590*j*cos(v*pi),506,172,p if j>0 else r,'it')
        elif k=='prison':u.text('0',960,490,160,p,'it')
    if k in ('interference','deep'):
        # analytic guide along the sound field
        label={'interference':'ψ = ψ₁ + ψ₂','vibrations':'∇² ψ  =  −k² ψ','deep':'r − ct'}[k].replace('₁','1').replace('₂','2').replace('∇','Δ').replace('∫','Σ')
        u.text(label,139,207,55,p,'it',0)
    if k=='loss':
        n=min(6,d.i-69)
        for j in range(6):
            u.text('0' if j<n else '1',637+j*130,262,78,fade(r if j<n else ice,ease(115.7,115.26,t)),'mono')
        u.text('echo(t)   =   '+str(6-n)+'/6',959,670,44,fade(p,ease(115.49,114.68,t)),'it')
    if k=='alone':
        u.text('u\u2033 + u = 3u²',125,945,30,fade(p,.79),'it',0)
        u.text('b  =  3√3 M',1792,945,27,fade(r,.84),'it',1)
    if k in ('refuse','error'):
        if k=='refuse':u.text('NaN',943,610,205,fade(p,ease(129.2,131.08,t)),'serif')
        if k=='error':
            for i in range(6):
                u.text('0 / 0',201+299*i,738+21*sin(t*8+i),41,r,'mono')
    if k=='delete':
        for i in range(3):
            x=444+516*i
            u.text(f'memory [ {i} ]',x,145,29,r,'mono')
            a=ease(.29+.28*i,.36+.28*i,f)
            u.text('null',x,471,83,fade(p,a),'it')
            u.line(x-116,639,x+116,639,fade(ice,.69),1.7)
            u.line(x-116,639,x-116+232*(1.-ease(.081+.28*i,.321+.28*i,f)),639,r,3.)
    from causeway import NAMES,inscribe
    if k in NAMES:inscribe(u,d)
    if k=='answer' and not d.voiced:u.text('f(x) = ?',136,446,84,p,'it',0)
    if k=='eyes' and not d.voiced:
        u.text('free',1499,477,57,p,'it')
    if k=='last' and not d.voiced:u.text('return 0;',960,684,46,p,'mono')
    if d.name=='eyes':
        from typecase import lacrima
        lacrima(u,d)
    if k in ('reveal','numbers'):
        from typecase import impression
        impression(u,d)
    from libretto import choreograph
    choreograph(u,d)
    if d.cursor and k not in RING_SHOTS:pearl(u,d)
    from dialogue import conversation
    if d.exchange:conversation(u,d)
