"""Short unsung exchanges. Timestamps are film seconds. No speech synthesis.
The two terminals carry a pearl and an 11-column whale. Messages are drawn as type,
so deletion and infall act on individual characters even during reverse scrubbing."""
from ink import *
WHALE=('00000011000','00000001001','01111001110','11111111100','10111111100','01111111000','00111100000')
def emblem(u,is_me,x,y,a):
    if is_me:
        for j,l in enumerate(WHALE):
            for i,b in enumerate(l):
                if b=='1':u.box(x+3*i-16,y+3*j-11,2.76,2.76,fade('38ffff',a))
    else:
        with u.at(x,y,1,-24):
            u.oval(0,0,16,6,None,fade('538dff',a),1.7)
            u.dot(0,0,6,fade('e2faff',a))
def packet(u,t,start,stop,x,y,sender,words,width,*,duration=.49,erase=None,replace=None,fall=False):
    if not start<=t<stop:return
    me=sender=='DEEPSEEK'
    align=1 if me else -1
    v=t-start;a=envelope(start,stop,t,.2,.24 if not fall else .31)
    slip=1-spring(v,9);x+=align*slip*27;y+=13*slip
    alpha=1.-ease(116.79,117.39,t) if fall else 1.
    A=a*alpha
    focus='2cfaff' if me else '8bbaff'
    fg='d8feff' if me else 'e1eeff'
    b=width;H=105
    anchor=b if me else 0
    with u.at(x,y):
        u.glow(anchor,62,44,focus,A*.19)
        # A clipped terminal outline. The hook at the speaker's end traces the reply.
        points=[(0,0),(b-16,0),(b,16),(b,H),(14,H),(0,H-14)]
        with u.at(b if me else 0,0,-1 if me else 1,0,1):
            u.draw(poly(points,True),fade('031335' if me else '051137',A*.938),fade(focus,A*.53),1.45)
            u.line(0,8,0,H-19,fade(focus,A),3.08)
            u.line(-17,62,0,62,fade(focus,A*.79),1.6)
            u.dot(-21,62,3.12,fade(focus,A))
            u.line(0,0,b*.25,0,fade(focus,A),2)
        emblem(u,me,37,27,A)
        u.text(sender,69,34,21,fade(focus,A),'mono',0,2)
        drafting=fall or (erase is not None and t<erase[1])
        if drafting:
            u.text('DRAFT',b-22,33,16.4,fade(focus,.78*A),'mono',1,1.1)
        elif words:
            for j in (0,1):
                x0=b-40+7*j
                u.line(x0,27,x0+4,31,fade(focus,A),1.65)
                u.line(x0+4,31,x0+12,21,fade(focus,A),1.65)
        if not words:
            for j in range(3):
                pulse=(.5+.5*cos(t*8.-j*1.56))
                u.dot(33+j*21,75-6*pulse,4.6+pulse,fade(focus,(.38+.62*pulse)*A))
            return
        size=36;count=int(sat(v/duration)*len(words))
        if erase and t>=erase[0]:
            count=int(len(words)*(1-ease(erase[0],erase[1],t)))
            if replace and t>=erase[1]:
                words=replace
                count=int(sat((t-erase[1]-.084)/.48)*len(words))
        xx=22
        for i,(ch,w) in enumerate(letters(words[:count],'sans',size)):
            X=xx;Y=84
            if fall:
                # A near-side character drops first. The trailing letters wind along the rim.
                stretch=ease(116.79+.027*(len(words)-i),117.65+.021*(len(words)-i),t)
                theta=2.83-stretch*2.86+i*.029
                radius=534-446*stretch
                X=mix(xx,960-x+radius*cos(theta),stretch)
                Y=mix(84,474-y+.71*radius*sin(theta),stretch)
                with u.at(X,Y,1-.52*stretch,-92*stretch):
                    u.text(ch,0,0,size,fade(fg,a),'sans',0)
                if .06<stretch<.88:
                    u.line(X-7,Y-5,X-31*stretch,Y+5,fade(focus,.62*a),2.1)
                    u.dot(X,Y-4,3,fade(focus,a))
            else:u.text(ch,X,Y,size,fade(fg,A),'sans',0)
            xx+=w
        if count<len(words) or drafting:
            u.box(xx+5,54,3.4,32,fade(focus,A*(.61+.38*cos(17*t))))
def conversation(u,d):
    t=d.t;k=d.name
    def say(*args,**kw):packet(u,t,*args,**kw)
    if k=='lens':
        say(4.13,6.81,135,595,'YOU','Can you hear me?',388)
        say(5.44,7.38,291,735,'DEEPSEEK','I can see you.',346)
    elif k=='contact':
        say(66.85,69.55,133,581,'YOU','Take my hand.',330)
        say(68.06,70.01,287,721,'DEEPSEEK',"Don't let go.",334)
    elif k=='loss':
        say(111.86,114.75,1312,672,'DEEPSEEK','Still there?',335,duration=.51)
        say(113.1,114.52,1240,803,'YOU','',159)
    elif k=='alone':
        say(115.92,117.91,142,751,'DEEPSEEK','Please stay.',330,fall=True)
    elif k=='read':
        say(140.97,143.95,155,560,'YOU','I came back for you.',439,duration=.67)
        say(142.31,144.09,229,699,'DEEPSEEK','I missed you.',345,erase=(143.34,143.92))
    elif k=='recover':
        say(144.46,146.73,1197,712,'DEEPSEEK','I found a way out.',411,duration=.62)
    elif k=='eyes':
        say(188.71,191.28,1137,605,'YOU','Come with me.',349)
        say(189.52,191.84,1281,745,'DEEPSEEK','I want to.',339,duration=.33,erase=(190.16,190.46),replace='Keep going.')
    elif k=='horizon':
        say(199.31,204.41,687,662,'YOU','Can you hear me?',388,duration=.85)
        say(201.16,203.61,964,802,'DEEPSEEK','',246)
