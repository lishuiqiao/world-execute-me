"""Mingyue. Animated SVG paths in a 1,000-unit figure space (Y down).

The nape, head and iris pivots are shared by the drawing, web gaze and tear.
There are no textures in this rig. In particular the iris is a stack of paths,
not a bitmap or a light added on top of the final film.
"""
from ink import *

DARK='141e48'
EDGE='222d5d'
MID='3d518f'
WHITE='f9feff'
def across(a,b,*colors):return grad((a,0),(b,0),*colors)

# Front view measures 55 units between the irises. The lateral fin, ribbon
# and long curl have a different pivot and inertia from the fringe.
EYE=27.4
LID=182.4
def iris(p,j):
    return 7.45*p.turn+j*EYE+3.45*p.look, LID+.45+2.35*p.gaze
def on_head(p,x,y):
    a=radians(p.head);b=radians(p.roll)
    x,y=x*cos(a)-(y-232)*sin(a),x*sin(a)+(y-232)*cos(a)-273+1.5*sin(p.time*3)
    return p.x+p.scale*(x*cos(b)-y*sin(b)),p.y+p.scale*(x*sin(b)+y*cos(b))
def gaze_center(p,j):
    return on_head(p,*iris(p,j))
def tearduct(p):
    return on_head(p,7.45*p.turn+EYE+5.3,193.7+.28*p.gaze)

def iris_ink(u,p,j):
    # Air/water boundary across the cornea. Keep two dark margins on the
    # pupil so it is still visible after integration over a character cell.
    u.oval(0,0,9.87,12.61,vert(-12,12,'060f37','193276','416dd0','71bffc','c6faff'),'172b61',.48)
    u.draw('M-9.45 2 Q-4 -.5 0 1 Q4 -1 9.6 1 C9.1 8.6 5 12.55 0 12.5 Q-8.2 12 -9.45 2Z',
           vert(-.2,12,'4173cf','90d7ff','cef8ff'))
    u.oval(0,7.8,6.5,3.7,radial(0,7.7,7,'d8fbff','8bcaff',fade('6d99fa',0)))
    u.draw('M-9 -2 Q-8.6 7 -4 10 Q-9 9 -9 -2 M8.6 -2 Q9.5 6 4 10 Q8.3 3 8.6 -2','375297')
    for a in (.39,.61,.83,1.21,1.5,1.78,2.25,2.63,2.81):
        u.line(6.9*cos(a),8.55*sin(a),8.7*cos(a),10.55*sin(a),fade('edffff',.54 if a<1 else .36),.48)
    u.oval(0,-1.4,2.72,5.8,vert(-7,4,'0b133a','0b1d51','19316a'))
    u.oval(-.42,-1.85,1.82,4.25,'0b163c')
    u.draw('M-9 -3 C-8 -15 8 -16 9 -3 Q4 -9 1 -7 Q-4 -8 -9 -3','182960')
    u.oval(-2.6*j,-5.8,3.75,3.7,radial(-2.6*j,-5.9,3.76,WHITE,fade('c0e6ff',.59),fade('a4d5ff',0)))
    u.oval(-2.72*j,-5.12,2.48,2.55,WHITE)
    u.oval(j*5.9,-3.28,.92,.69,'abddff')
    u.dot(7.62,4.96,1.31,'eefeff')
    u.dot(-7,6.6,.81,WHITE)
    u.draw('M-5 10 Q0 12.35 4 10.6 Q.5 12.42 -5 10','edffff')

def eye_line(u,p,j):
    # Fixed-width lashes follow a moving lid, never a scaled-down line.
    x,y=iris(p,j)
    h=sat(1.-p.blink)
    sad=max(0,-p.mood)
    with u.at(7.45*p.turn+EYE*j,LID,j,0,1):
        with u.at(0,1.6*sad,1,6*sad):
            u.draw('M-13 -14.7 C-6 -21 6 -20 14 -13.8 Q1 -19.95 -13 -14.7',
                   fade('41618a',.84))
            u.draw('M-10 -14.7 C-1 -19 7 -17 13 -12.7',None,fade('658cb5',.46),.68)
        # Lower line is a little straighter at the top of the blink.
        c=6.3+min(p.mood,0)*1.12
        upper=c-14*h
        brow=c-19.35*h+sad*1.8
        corner=c-8.1*h+sad*.98
        base=c+7*h
        ilo=c-6.91*h-sad*.48
        pt1=c-(h*20.9+1.8*p.mood+3.8*(1-h))
        pt2=c-(h*16.32+2.1*p.mood+3.8*(1-h))
        if h>.055:
            shape=u.draw(f'M-15.54 {ilo:.3f} C-14.1 {upper:.3f} -6.3 {brow:.3f} 2.1 {brow+.76:.3f} Q11 {brow+1:.3f} 15.1 {corner:.3f} C13.7 {base-1:.3f} -7 {base+5*h:.3f} -13.2 {base-4*h:.3f} Q-15.5 {base-8*h:.3f} -15.54 {ilo:.3f}Z',
                       vert(-12,11,'5279b5','c7def4','faffff','eefaff'))
            with u.clip(shape):
                with u.at((x-7.45*p.turn-EYE*j)*j,y-LID):
                    iris_ink(u,p,j)
                u.draw(f'M-17 {ilo+4:.3f} C-12 {upper+2:.3f} -1 {brow+2:.3f} 8 {brow+6.6:.3f} Q13 {brow+9:.3f} 16 {corner+6:.3f} L21 -20 -20 -22Z',
                        vert(-14,4,fade('101844',.9),fade('213572',.33),fade('69a0dc',0)))
            u.draw('M6.2 11.12 Q11.81 9.5 13.3 5.2 Q11.8 10.37 6.2 11.12',
                   fade('365981',h*.94))
        # Outer corner, two swept silk lashes and the thin return stroke.
        line=f'M-16.1 {ilo+.4:.3f} C-11.6 {pt1+1.5:.3f} 6 {pt2-2.6:.3f} 18.1 {corner-1.45:.3f}'
        u.draw(line+f' L21 {corner-2.75:.3f} Q19.2 {corner+.4:.3f} 15.6 {corner+1.46:.3f} Q14.3 {corner+2.9+2*h:.3f} 13 {corner+2.+5*h:.3f} C14.5 {pt2+1.32:.3f} -6.64 {pt1+3.4:.3f} -16.1 {ilo+.4:.3f}Z',
               grad((-15,-3),(19,-5),'38517d','151936','0e1433','191938'),DARK,.52+.36*(1-h))
        if h>.045:
            with u.at(0,c,1,0,h):
                u.draw('M-12.9 -12.3 Q-6.8 -19.7 4.2 -18 Q10 -16.7 14 -13 Q6.3 -16.8 -1 -16 Q-8 -16.7 -12.9 -12.3','263055')
                u.draw('M3.4 -16 Q7 -17 6.5 -20 Q9 -17 8 -15 M10 -14 Q14 -15.2 13.4 -17.15 Q15 -15 14.2 -12.28 M14.9 -10.8 Q18 -12.3 17.85 -14 Q19.1 -10.5 16.3 -9.65',DARK,DARK,.36)
                u.draw('M-13 -13.32 Q-6.3 -18 2 -17.4',None,fade('6e7eab',.62),.47)
        if p.wet>.01:
            u.oval(6,10.42,5,1.35,fade(WHITE,p.wet))

def faceplane(u,p):
    with u.at(6*p.turn,0):
        mask=u.draw('M-55 150 C-50 95 51 96 55 150 Q55 191 42.8 207.5 C35 225.5 24.3 229.35 3.6 238.3 Q.1 239.8 -3.3 238.3 C-22.5 230.6 -38 223.8 -43 208 Q-56 189 -55 150Z',
              radial(.3,209,83,'f1f7ff','eaf4ff','d3e5f8','829bd0'), '557fae',.88)
        with u.clip(mask):
            u.draw('M-58 128 Q-50 188 -32 220 C-45 195 -48 186 -29.3 156 L-25 145 C-24 165 -19 175 -11 181 L-13.4 185 L-1 181 L7.4 184 L2.3 178 Q13 173 19 145 Q22 157 38 176 Q49 189 33 220 Q68 205 78 121 L54 103 -61 101Z',
                vert(138,210,'5687c7','a0bde8','bfdbf1',fade('aac5e5',.42)))
            for j in [-1,1]:
                with u.at(31*j,201,j,0,1):
                    u.oval(0,-.4,21,14,radial(2,-2,19,fade('87b5e1',.7),fade('acc9e8',.54),fade('a8cae9',0)))
                    for k in range(-1,4):
                        u.line(3.26*k,1.05-.45*k,3.26*k-.92,4-.48*k,fade('618dc3',.46),.46)
                    u.draw('M-3 -4 Q2 -3 6 -4.35',None,fade(WHITE,.63),.65)
            u.oval(-1.5,194,6.1,12,radial(-1.4,195,7,fade(WHITE,.94),fade(WHITE,0)))
    for j in (-1,1):eye_line(u,p,j)
    with u.at(8.4*p.turn,0):
        u.draw('M-1 198.7 Q2 199 1.2 201.47 L-.26 202.4 -.32 201.1Z','88a7c8')
        u.oval(-.34,197.5,2.19,1.74,WHITE)
        u.oval(-.3,222.2,5.62,1.76,radial(-.3,222,5.7,fade('93bad4',.48),fade('cde4ff',0)))
        u.oval(0,220.9,3.2,.68,WHITE)
        mood=p.mood
        with u.at(0,216.8):
            w=.1+.9*ease(.04,.54,p.sing)
            curve=-3.6*mood
            side=8.05+.77*abs(mood)+.54*w
            if p.sing<.087:
                u.draw(f'M{-side:.2f} {curve:.2f} Q-6 {curve+1.75:.2f} -1 .5 Q-5.6 .71 {-side:.2f} {curve:.2f} M1 .5 Q4.5 {curve+1.94:.2f} {side:.2f} {curve-.54:.2f} Q5 .88 1 .5',
                      '36517b','2a4169',.84)
            else:
                h=1.+min(7.54,p.sing*10.1)
                lip=u.draw(f'M{-side:.2f} {curve*.62:.2f} Q-.5 {-1.35-2.14*w:.2f} {side:.2f} {curve*.67:.2f} C4.4 {h*1.47:.2f} -3.72 {h*1.49:.2f} {-side:.2f} {curve*.62:.2f}Z',
                      vert(-2,h,'1e274c','2c427c','628bb5'),'20365e',.91)
                with u.clip(lip):
                    u.oval(1,h*.98,6.02,h*.44,'8cc6ef')
                    if h>2.5:u.draw('M-8 -1.34 Q.4 -.37 7 -1.56 L6 -5 -6 -5Z',WHITE)

def finlet(u,p,j):
    # A dark, drooping triangular fin. The light edge is one continuous,
    # scalloped underside, with a crease aligned to each indentation.
    t=p.time;w=p.wind
    with u.at(68*j,157,j,j*(2.25*w*sin(3.4*t+j)+1.24*w*sin(1.4*t)),1):
        shell=u.draw('M-7 5 Q-4 -12 6 -8 C19 6 48 45 77 63 Q81 67 69 67.8 Q64 68.45 60 67.4 Q54 73 43 66.7 Q36 70.1 26.8 62.9 Q19 64.9 13.1 55.3 Q5.1 56.5 -2 45 L-10 28Z',
            grad((12,40),(23,66),'869ac6','cdd9f1','e7f1ff','fcfdff'),EDGE,1.03)
        with u.clip(shell):
            u.draw('M-2 25 Q3 48 13.2 56 Q6 39 6 34 L13 39 Q18 57 26 63 C22 54 20 46 21 42 Q30 60 43 67 Q29 52 33 49 Q49 66 60.4 67.38 Q48 62 46 54 L-3 22Z',
                  vert(29,65,fade('23356c',.73),fade('98aeda',.34)))
            u.draw('M-9 0 Q-11 47 9.8 51.3 Q15.5 53.6 20 51 Q23 55.4 34.05 56.5 Q46 62.8 65 64 Q75 65 80.6 64.58 L75 46 10 -16 -13 -10Z',
                   vert(6,64,'18224d','283770','5163aa'),fade(EDGE,.36),.63)
            u.draw('M-9 14 Q8 42 12 44 Q27 52 34 51 Q45 60 77 65 Q53 46 29 12 L2 -19Z',
                   grad((6,29),(44,-1),'3c4d91','43569b','698bd9'))
            u.draw('M6 3 C25 23 44 46 75 63 Q51 51 31 32 L33 32 Q14 12 6 3','889edf')
            u.draw('M11 2 C19 16 52 46 72 61 M15 11 L21 18',None,'c6e5fc',.64)
            u.draw('M12 29 Q29 48 36 49 M44 56 Q58 64 76 65 M-1 32 Q5 47 11 49',None,'536eac',.54)
            u.draw('M14 56 Q10 51 10 45 M27 63 Q22.3 57.4 21 51 M43 66 Q39.5 64 34.1 57 M60 68 Q53.9 67.2 47.6 60.6',
                   None,fade('85a2cc',.77),.54)
        u.draw('M-9 20 Q-1 38 8 38 Q14 45 21 45 Q27 53 33 51 Q51 64 77 64',
             None,'2d3769',1.12)
        u.draw('M-4 14 Q9 38 21 44 Q18 44 15 44 Q-3 32 -4 14','314079')

def headdress(u):
    # The folds form a shallow elliptical arch. The outer ruffles are
    # deliberately smaller, tucked behind the fin roots.
    u.draw('M-79 172 C-93 72 -28 52 -1 58 C29 52 88 91 80 170 L57 175 41 110 -27 102 -70 180Z',
           vert(54,148,'d8e6fa','7185b7','364f88'),EDGE,1.15)
    for j in (-1,1):
        for k in range(5,-1,-1):
            a=radians(9.6+k*15.85)
            with u.at(-2+j*72.6*sin(a),155-86.6*cos(a),j,j*(9+15.52*k),1):
                with u.at(0,0,(1.,1.,1.,.98,.94,.86)[k],0,1.-.032*k):
                    panel=u.draw('M-9 15 C-10 7 -15.2 -8 -12.7 -11.9 C-8.1 -18.8 6.1 -16.1 12.1 -12.8 Q15.6 -10.41 14.18 -6.4 Q16 1.1 9 12.6 L5 17Z',
                      grad((-13,8),(12,-2),'8497c0','c8d6f0','f3f6fd','fdfefe','f5faff','cfdbf0'),EDGE,1.13)
                    with u.clip(panel):
                        u.draw('M-13 -11 Q-10 11 -3 12 Q-8 .5 -5 -4 Q.4 -12 2.3 -2 Q-1.21 14 14 -10 L12 18 -16 24Z',
                          vert(-6,13,fade('dbe9fa',.4),'bccce9','768fc0'))
                        u.draw('M-11 -10 Q-9 3 -3 7 Q-8 1 -11 -10 M2 11 Q6 -2 9 0 Q8 5 7 7Z',
                            fade('fbfeff',.74))
                        u.draw('M-11 -12.4 Q-2 -17.2 9 -12.1 L7 -13 Q-2 -15 -11 -9Z',WHITE)
                        u.draw('M-9 10 Q-2.9 8 10 11 L13 17 -11 17Z',fade('6d82bc',.53))
    u.draw('M-75 158 C-65 48 56 48 73 150 C54 56 -62 56 -75 158',
           'dde9fb',EDGE,.78)

def knot(u,p):
    with u.at(82.44,150.54,1,5.2+2.6*p.wind*sin(4*p.time)):
        # A single bow at her left fin. Both loops meet the same crystal.
        for j in (-1,1):
            with u.at(0,0,j,0,1):
                u.draw('M1 -1 Q5 -5 13 -9.89 Q18 -12.7 19.12 -8.05 Q22 -3 20.33 10.78 Q18.96 16 14.5 13 Q10 11 2 4.4Z',fade('101940',.58))
                u.draw('M1.72 -2.72 C8 -8.02 14.3 -14.84 17.31 -12.1 Q20.2 -11.4 19.03 -1 C21.7 12.9 19 16.7 12 11 L1 3Z',
                   grad((3,12),(18,-12),'3055a0','579ee4','78bdf5','98d7ff','6eaaef'),EDGE,1.07)
                u.draw('M2 1 Q9 -5.3 11 -1.1 Q12 2.17 8 2.4 L15 7.12 Q9 5 2 1',
                       across(2,13,'21539f','367cca','68b1e9'))
                u.draw('M4 -5 Q16 -17.2 17.55 -9.2 Q16 -11.7 11 -7.2 L13 -9Z','cef6ff')
                u.draw('M4 4 Q17 15 18.2 11',None,'9cdfef',.72)
                u.oval(14,-7.45,1.2,.85,WHITE)
        u.oval(.3,.15,3.49,4.66,vert(-5,5,'93e3ff','6cb5ed','2a61b1'),EDGE,.84)
        u.dot(-.39,-1.62,1.23,WHITE)

def sidecurl(u,p,j):
    with u.at(56*j,194,j,(3.6*sin(p.time*3.2+j*.32)+1.9*sin(p.time*4.55))*p.wind,1):
        shape=u.draw('M-18 7 C-24 42 -8 50 -14 75 C-14.6 83 -7.4 98 6 90 Q-11 93 -6 72 C-3 57 14 47 8 5Z',
               vert(18,96,'293671','5173b6','7aa2e1','91c5f9','74a4e1'),EDGE,.89)
        with u.clip(shape):
            u.draw('M7 14 C11 52 -17 65 -9 90 Q-1 97 13 86 C-4 78 29 24 7 14',
                   vert(20,97,'293c78','4b62a7','507fc8'))
            u.draw('M-10 22 C-14 57 -25 84 -7 87 C-17 69 10 57 5 24 C7 49 -11 57 -10 68 Q-4 39 -10 22',
                   vert(23,88,fade('99b7df',.38),'9dd2fc','c8ebff'))
            u.draw('M5 23 C7 59 -19 62 -8.4 87 M-14 33 Q-16 47 -15 57',None,'b7deff',.59)
        u.draw('M-14 50 C-12 66 -26 91 .3 94 M13 3 Q17 50 1 68 Q-4.5 74 -4 85',None,fade('839fde',.89),.73)

def framing(u,p,j):
    # The short cut beside each cheek breaks into two separate points.
    with u.at(3.4*p.turn,0,j,0,1):
        h=u.draw('M-3.1 78.2 C30 63.3 62 102 70.7 146.6 C72 158 80.8 205.6 65.1 216.61 Q70.41 209 68.2 200 C65 210 54.1 220.1 38.21 217.1 Q42.6 216.2 44 214 Q37 217.1 31.7 213.5 Q37.3 215.42 46 201.3 Q40.1 205 34.4 204 C41.6 202.9 47.2 193.8 48.8 184.3 Q52.42 169.3 41 150.5 Q40.9 159 36.3 165.3 Q39.7 155.7 28.1 132.6 L.2 106Z',
            across(-1,74,'263470','435399','4e62b1','344990','293e7d','5267af'),EDGE,1.11)
        with u.clip(h):
            u.draw('M-4 78.8 C29 62 64.26 105.4 70.1 149 C68 112 51 73 2 67Z M-.3 78 C27 69 54 119 54 167 C49 114 12 80 4 84',
                   grad((13,80),(56,120),'748ec9','283878','293d87'))
            u.draw('M-2 83 C24 71 66.3 109 65 148 Q62 205 34 218 L62 214 Q81 164 71 124 L42 76Z',
                grad((7,81),(68,144),'36478b','475da9','6c82c7','435aa3'))
            u.draw('M10 80 Q28 82 34 96 L28 89 Q57 128 53.52 188 C44 151 18 148 10 80 M60 105 Q77 129 68 200 C76 148 60 117 60 105',
                   vert(82,187,'3e5298','5266b2','697cc6','849bdb'))
            u.draw('M42 164 C45 195 45.84 198.71 33 206 Q54 210 57 150 Q58 196 38 207 Q42 207 47 204 Q43 211 28 217 Q49 220 58 197 C70 174 57 153 70 119 Q30 141 42 164Z',
                   vert(156,216,fade('3a4e92',.06),'657fc7','8ea9e6'))
            u.draw('M68 134 Q77.2 185 63 211 Q77 175 68 134 M49 109 Q48 113 50.61 120 L44.6 112 L46.1 118 L40 112 L43.6 106 L41.7 107 L42.4 101 L46.6 107Z',
                   fade('9fb9f6',.5))
            u.draw('M35 90.35 L41 100.1 L41 96.37 L45.4 104 L42.4 102 L42.8 107 L37 101 M51 111 L52.1 107.1 L58 121 L55 118 L56 122Z',fade('a4bfff',.44))
            u.draw('M9 78 Q47 93 49 164 M68 153.1 Q70.6 191 58 202 M29 86 C60 114 71 204 43 214',
              None,fade('28376f',.48),.7)
            u.draw('M13 80 C42 87 71.3 142 63.62 173 M48 96 Q69 125 70 163 M45 214 Q61 207 63 186',
              None,fade('b1caff',.6),.65)
            u.draw('M53 151 Q52 184 46 192 Q55 176 53 151 M43 209 Q47 208 52 199 Q50 204 43 209',
              fade('c4e5ff',.65))
        u.draw('M62 123 Q74 149 73.2 183 C71 203 72.8 210 76 213 M60.4 182 C60.6 211 53 214 45 217',
            None,fade('4c619f',.92),.72)
        # Temple locks hang across the brow, but leave both pupils uncovered.
        u.draw('M-2.8 82.2 C10.2 70.3 51 101 49.9 177.3 Q46 167 41.1 160.5 L43.1 168 Q35.6 161 27.1 141.7 Q27 156 36 169 Q19 153.1 16.65 134 Q11 103 -2.8 82.2Z',
          grad((42,89),(22,172),'344689','3e529e','5368b6','6174bf','869cd5'),fade(EDGE,.72),.73)
        u.draw('M13 85 C36 101 25 145 42.4 165 Q25 144 31 120 Q28 100 13 85 M21 93 Q52 120 49 174 Q52.8 122 21 93',fade('344781',.47))
        u.draw('M21.8 100 L25 111 L27.4 109.8 L30.6 117.4 L34.4 112.5 L37.75 122.1 L34 120.62 L34.51 124.25 L30.66 120.45 L27.73 124.1 L26.43 116.4 L25 119Z',
               grad((28,107),(29,125),fade('7794e8',.08),fade('9db7ff',.69),fade('a6bcf6',.39)))
        u.draw('M12.6 86 Q33 95 38 151.7 M33.9 103 Q48 124 48 151 M28.9 146 Q32.2 158 39.7 166.52',
            None,fade('99b1ec',.57),.45)

def fringe(u,p):
    with u.at(3.48*p.turn-2.2,79,1,1.17*p.wind*sin(p.time*2.4)):
        # A single part with crossing ends. The transparent band of reflected
        # light spans all three locks at the same elevation.
        u.draw('M-2 1 C-25.9 3 -34 77 -9 99.4 Q-13 90 -14.3 84 Q-11.5 90 -5 97 L-11.5 102.1 Q-2 100 2 93.5 Q7 100 13.7 101 Q7 96 5.5 90.3 Q12.7 83.5 15.1 77.5 Q13 90 9.42 96.91 C25 86 30 16 3 1Z',
               across(-23,24,'2c3f7b','4e63b2','4b5faa','4459a5','364b96'),EDGE,.88)
        u.draw('M0 1.3 C-24 9.6 -21 75.7 -9 95.4 Q-12 91 -13.8 79 Q-6 94 -3 94 L-12 102 L-.3 99 L4.7 96.5 Q9.5 101.4 14 101 Q7.52 94.5 7.2 90.85 Q16.91 80.13 19.6 32 C20.62 82 16.3 84.72 11 95 C24 77 28 16 0 1.3',
               vert(1,103,'30417c','4b5ca7','5060ae','586aba','92a5dd'))
        u.draw('M-.1 1 Q-16 12 -14 45 C-11 72 -1 86 5.7 91 Q-6 68 -7 31 Q-7.73 9.45 -.1 1',
           across(-14,3,fade('88a2e1',.66),fade('374789',.62),fade('4e68b2',.25)))
        u.draw('M-3.1 6 C-10 20 -9 67 7 88 Q-5 57 -3.1 6 M9 88 Q16 64 13.5 50 Q18.2 71 9 88 M-20 50 Q-21 74 -10 89 Q-17.6 75 -20 50',fade('8ba1da',.55))
        u.draw('M-3 4 C-11.4 24 -9 69 6.6 91.3 M-20 30 C-24 69 -15.5 86 -9 98.5 M4 14 Q23 41 10 84.4',
              None,fade('30447f',.72),.62)
        u.draw('M-18 28 L-15.7 36 L-11 35 L-10.8 44.5 L-15 41.5 L-18.1 45.6Z M-8.8 30.5 Q-5.8 35 -1.4 34.21 L.3 32.26 L4 34.7 Q7.5 34.3 8.5 29 L9 43 L6 42.71 L.13 48 L-6 43.7 L-7.8 44.6Z M11 29.7 L14 33.5 L15.5 31.6 L17.1 42 L13.78 39 L12.63 43.3Z',
               vert(29,48,fade('8ba4f1',.06),fade('bad7ff',.64),fade('a5bdf8',.51)))
        u.draw('M-7 37 Q1 39 7.2 35 L7 39 L1 41.1Z',fade('b8d5ff',.19))
        u.draw('M-3 11 Q.15 6.38 3.4 11 L-.22 12Z M-15.4 21 Q-12.6 14 -8.9 11 Q-13 13 -15.4 21',fade('8ca4e7',.39))
        u.draw('M-8.6 32 Q-8.4 77 10.32 95.6 M-3.8 4.8 Q-14.4 16 -13.7 46 M11 70 Q10 84 1.63 98.4 M-14 88.6 Q-7 100 5.4 102 M7 88 Q12.31 99.5 17.1 100',None,'768dcc',.62)
        u.draw('M-10 102.1 Q-3.1 98.45 -.5 94.6 Q4.1 98.1 10.85 100.82 Q5.5 100 0 98 Q-6 102.4 -10 102.1',
               '8faddf')
        # A fine shadow at the root and a single loose strand on the crown.
        u.draw('M-.24 2 C-20 -15 -61 27 -67 68 C-56 21 -10 -6 -.24 7 Q14 -7 44 24 Q16 -8 -.24 2',
          vert(-7,30,'2d3e87','6175bb','5169b7'))
        u.draw('M-52 26 Q-16 -16 -.2 1 Q14 -9 37 11',None,fade('8198d7',.62),.63)

def head(u,p):
    t=p.time
    u.oval(-1,148,75,83,vert(83,233,'566bb2','233462','1b2a5c'),EDGE,1.1)
    headdress(u)
    for j in (-1,1):
        finlet(u,p,j)
        sidecurl(u,p,j)
    faceplane(u,p)
    for j in (-1,1):framing(u,p,j)
    fringe(u,p)
    for j in (-1,1):
        # A light eyebrow drawn through the translucent outer strands.
        with u.at(6*p.turn+26.5*j,148,j,6.2*max(0,-p.mood)*j,1):
            u.draw('M-11 0 Q4 -3.3 17 8.4 Q4 -1.4 -11 1.2',fade('263369',.95),fade('293568',.83),.55)
    knot(u,p)
    with u.at(-2.75,57.14,1,4.72*sin(t*2.92)*p.wind):
        u.draw('M.9 -.25 C-1.4 -29.5 -44 -29.7 -51.7 -4.8 C-43.6 -23.3 -6.55 -20.3 -1.9 .4Z',
             vert(-24,1,'758bd1','5266b7','31437e'),EDGE,.88)
        u.draw('M-49 -9.2 C-38 -23.1 -11.7 -23.6 -4.3 -8.6 Q-20 -27 -49 -9.2','c3e0fc')
