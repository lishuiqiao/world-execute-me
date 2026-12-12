"""A cycle of 12 movements. Each entry marks its own downbeat."""
from press import *
from whale import *
from score import *
spectrum=np.load(ROOT/'spectrum.npy')
from rhythm import controls
response=controls(spectrum)
timestamps=[v[0] for v in lines]
chapters=[
 (0,'接通电源','Ignition'),(14.97,'第一次潮汐','Tidal field'),(29.709,'你的坐标','Coordinates'),
 (44.452,'相位相遇','In phase'),(59.223,'双生轨道','Two lobes'),(74.045,'三份记忆','Keepsakes'),
 (88.587,'交换变量','Exchange'),(110.9,'失联','No reply'),(133.612,'记忆深处','Underflow'),
 (147.66,'写成一条路','The crossing'),(177.246,'爱的表达式','The solution'),(192.16,'放你离开','Release')]
EDITS=[
(0,0,'current'),(3.873,0,'lens'),(7.446,0,'blueprint'),(11.095,1,'dimension'),
(14.97,0,'title'),(22.34,0,'tunnel'),(26.15,0,'beacon'),
(29.709,0,'point'),(33.412,2,'circle'),(37.067,0,'sine'),(40.706,0,'surface'),
(44.452,4,'voltage'),(47.672,5,'blind'),(51.363,2,'retro'),(55.083,0,'interference'),
(59.223,0,'lobe'),(62.589,0,'resonance'),(66.601,1,'contact'),(70.084,5,'prison'),
(74.045,2,'egg'),(77.576,2,'tomato'),(81.351,2,'tabby'),(85.078,0,'proof'),
(88.587,1,'pairs'),(92.015,1,'clock'),(95.465,4,'swap'),(99.349,5,'trance'),
(103.489,0,'vibrations'),(107.22,0,'complete'),(110.9,0,'loss'),(115.78,5,'alone'),
(118.333,5,'delete'),(125.708,3,'refuse'),(131.224,3,'error'),
(133.612,4,'deep'),(140.44,4,'read'),(144.22,4,'recover'),
(147.66,5,'rewrite'),(155.2,3,'reveal'),(158.9,3,'numbers'),
(162.632,3,'walk'),(166.016,3,'pass'),(169.824,3,'wait'),(173.643,5,'hold'),
(177.246,4,'love'),(180.857,0,'answer'),(184.54,2,'formula'),(188.483,0,'eyes'),
(192.16,0,'liberty'),(198.21,0,'horizon'),(205.811,0,'last'),(207.15,0,'sleep')]
starts=[e[0] for e in EDITS]+[212.33]
def norm(t,a,b):return sat((t-a)/(b-a))
class Score:
    def __init__(d,t):
        d.t=t;d.i=bisect_right(timestamps,t)-1
        d.word=lines[max(0,d.i)]
        d.phrase=t-d.word[0]
        d.k=k=bisect_right(starts,t)-1
        d.begin,d.pal,d.name=EDITS[k]
        d.chapter=bisect_right([x[0] for x in chapters],t)-1
        d.bg,d.ice,d.white,d.red=PALETTES[d.pal]
        d.span=starts[k+1]-d.begin;d.q=t-d.begin;d.f=d.q/d.span;d.e=ease(0,1,d.f)
        d.beat=(t-.24)/BEAT;d.beatx=d.beat%1
        d.lo,d.voice,d.hi,d.attack=map(float,spectrum[int(t*120)][:4])
        d.bands=spectrum[int(t*120)][4:]
        d.kick,d.click,d.vocal,d.energy,d.recoil=map(float,response[int(t*120)])
        d.hit=.12*exp(-7*d.beatx)+.23*d.lo+.12*d.attack+.23*d.kick+.17*d.click+.13*d.recoil
        d.press=exp(-max(0,d.phrase)*10)
        d.atlas=1;d.label='';d.ghost=0.;d.damage=0.;d.grain=1.
        d.alpha=ease(-.06,.25,t)
        d.cursor=None;d.girl=None;d.letter=''
        d.accent=ease(0,.16,d.q)*ease(d.span,d.span-.15,d.q)
        # 16.7 s of illustrated performance. The rest of the movie is line work and data.
        if d.name in ('lens','contact','alone','recover','eyes'):
            x,y,s,a,head,left,right,hug={
                'lens':(1326,1729,3.58,0,-4,10,9,0.),
                'contact':(1338,897,1.77,3,-5,96,21,0.),
                'alone':(935,537,.81-.48*d.e,0,7,7,15,.96),
                'recover':(599,988,1.92,3,8,14,93,0.),
                'eyes':(683,1847,4.52,-3,3,82,19,0.)
            }[d.name]
            p=Pose(x+27*sin(t*1.1),y+5*sin(t*3.2),s,roll=a+1.7*sin(t*1.8),head=head+2*sin(t*2.4),wind=.77,time=t,
                  left=left+14*sin(t*2.2),right=right+8*cos(t*3),hug=hug,look=-.81 if x>960 else .81,mood=-.68 if d.name in ('recover','alone') else .61,
                  wet=.81 if d.name in ('eyes','alone') else 0)
            if d.name=='lens':p.blink=1-ease(4.2,5.67,t)
            elif d.name=='eyes':p.blink=ease(190.77,191.58,t)
            elif d.name=='alone':p.blink=1
            else:p.blink=1-ease(.03,.13,abs(d.q-1.17))
            p.sing=0 if d.name=='recover' else sat(d.voice-.25)*(.46+.44*sin(t*23.5))
            d.girl=p
            p.look*=.79+.2*sin(3*t);p.turn=p.look*.72
            p.gaze=.24*sin(t*3.4)
            if d.name=='lens':
                # Pull back as her eyes come into focus, just enough to
                # admit the single loose strand into the top of the picture.
                come=ease(4.17,5.87,t)
                p.scale+=.36*(1.-come)
                p.y+=46*(1.-come)
                p.gaze=.39-.57*ease(4.84,5.7,t)
                p.look=-.16-.79*ease(4.51,5.54,t)
                p.mood=-.07+.88*ease(4.87,5.54,t)
                p.head+=5*(1-ease(4.28,5.72,t))
            elif d.name=='contact':
                p.head+=3.5*sin(pi*d.f)
                p.left=78+27*ease(66.97,68.23,t)-8*ease(69.37,70.,t)
                p.gaze=-.38+.67*ease(67.18,68.52,t)
                p.mood=.57-.83*ease(68.64,69.94,t)
            elif d.name=='alone':
                drop=ease(115.78,117.68,t)
                p.x=960-113*(1-drop)+42*sin(drop*pi)
                p.y=374+106*drop
                p.scale=.415-.244*drop
                p.head=12+7*drop
                p.roll=-27+51*drop
                p.hug=.28+.68*ease(115.84,116.84,t)
                p.left=112-95*ease(115.78,116.84,t)
                p.blink=ease(115.97,116.69,t)
                p.mood=-.94;p.wet=0;p.sing=0
            elif d.name=='recover':
                p.mood=-.9+1.11*ease(144.88,146.37,t)
                p.head+=8-12*ease(144.46,145.52,t)
                p.gaze=.48-.74*ease(144.78,145.64,t)
            elif d.name=='eyes':
                p.wet=0
                p.head+=6.5*ease(189.88,191.55,t)
                p.gaze=-.52+.94*ease(189.95,190.78,t)
                p.look=.94-.31*ease(189.91,190.61,t)
                p.mood=.53-1.11*ease(189.48,190.22,t)+.87*ease(190.62,191.29,t)
                p.sing*=1-.94*ease(189.84,190.42,t)
            p.turn=p.look*.72
        if d.name in ('error','refuse'):d.damage=d.press*.81+.064*d.lo
        if d.name=='sleep':d.alpha=1-.978*ease(212.025,212.31,t)
