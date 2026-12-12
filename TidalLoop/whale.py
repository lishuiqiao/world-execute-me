"""DS whale girl. All contours and pivots in local coordinates, no image input."""
from ink import *
from dataclasses import dataclass
K='161839';I='29284e';L='40497d';W='fdfeff';G='b3d3eb';B='709fde'
SKIN='eef5fa'; ROSE='7bb2dc'
@dataclass
class Pose:
    x:float=960
    y:float=510
    scale:float=1
    roll:float=0
    head:float=-5
    look:float=0
    gaze:float=0
    blink:float=0
    sing:float=0
    mood:float=.6
    wind:float=.3
    back:bool=False
    turn:float=0
    kick:float=0
    left:float=15
    right:float=20
    hug:float=0
    time:float=0
    wet:float=0
    dark:float=0

def bow(u,blue=False):
    main,sd,hi=('62a0df','344d92','a1e0ff') if blue else ('36365e','202043','3078af')
    for sign in [-1,1]:
        with u.at(0,0,sign,0,1):
            u.draw('M0 -3 Q12 -20 29 -17 Q36 -12 32 16 Q26 21 0 3Z',vert(-17,18,hi,main,sd),K,2.6)
            u.draw('M4 1 Q16 -7 23 -6 Q21 0 12 1 L24 9 Q12 7 4 1',sd)
            u.draw('M11 -8 Q23 -16 26 -13',None,hi,2)
    u.oval(0,0,7,8,main,K,2)
    u.oval(-2,-3,3,2,hi)

def whale(u,clr='304b93'):
    u.draw('M-30 7 C-33 -10 -15 -20 -3 -11 C9 -3 12 7 19 0 Q27 -5 23 -12 Q16 -13 16 -21 Q22 -20 25 -16 Q28 -22 34 -21 Q35 -14 28 -11 C31 17 -17 27 -30 7Z',clr)
    u.draw('M-29 6 Q-17 3 2 14 Q-19 20 -29 6Z',W)
    u.dot(-19,2,1.7,W)
    u.draw('M-11 -18 Q-14 -32 -21 -26 Q-17 -35 -11 -18 M-11 -18 Q-12 -38 -8 -34 M-10 -19 Q-8 -34 -1 -30 Q-1 -28 -10 -19',None,clr,2)

def fin(u):
    u.draw('M-12 -25 C51 -37 78 40 130 49 Q136 55 102 61 Q99 70 79 67 Q73 77 54 69 Q41 77 26 62 Q1 60 -12 30Z',vert(23,75,'bbbfdb','fcfdfe'),K,2.35)
    u.draw('M-11 -25 C52 -38 80 42 129 49 Q85 58 59 41 Q56 47 38 38 Q33 43 18 33 Q12 36 -6 21Z',vert(-25,62,'263567','47578e','2d3869'),I,1.7)
    u.draw('M11 -14 Q37 -12 65 20 Q34 -3 11 -4Z','5c70ac')
    u.draw('M28 47 Q32 56 40 60 M54 51 Q62 61 69 64 M88 57 L98 61',None,'90bee2',1.8)

def eye(u,p,j):
    t=p.time
    l=sat(1-p.blink)
    mood=p.mood
    with u.at(56*j,43,j,-j*2,1):
        u.draw('M-35 -43 Q-5 -61 28 -48',None,fade(I,.72),3.2)
        with u.at(0,-4,1,-j*j*18*min(0,mood)):
            u.draw('M-34 -50 Q-8 -65 32 -45 Q-6 -59 -34 -45','465589')
        u.oval(9,35,52,24,radial(9,35,39,'adcfe9',fade('b6d5ec',0)))
        for i in range(4):u.line(6+8*i,35,4+8*i,43-i*.7,fade('83b7de',.65),1.45)
        if l>.075:
            with u.at(0,10,1,0,l):
                mask=u.draw('M-34 5 C-34 -35 -11 -45 8 -42 Q37 -39 34 -10 Q32 17 11 23 Q-21 33 -34 5Z',vert(-42,20,'4a96d0','fcfdfe','ffffff'))
                with u.clip(mask):
                    with u.at(10*p.look*j-3,-7+9*p.gaze):
                        u.oval(0,0,26,34,vert(-30,30,'1b2146','324590','5d9de0','9aeefe'),I,2.2)
                        u.oval(0,15,21,17,vert(4,32,'6b92df','a9f5ff'))
                        u.oval(0,-5,11.9,21,vert(-20,15,'19274d','264989'))
                        u.oval(0,18,13,9,'9bdeff')
                        for a in range(30,155,18):
                            b=radians(a);u.line(20*cos(b),23*sin(b),22*cos(b),28*sin(b),'cefbff',1.7)
                        u.oval(-7*j,-20,6.9,7.35,W)
                        u.star(j*12,-8,3.9,'f2fcff',0)
                        u.dot(j*13,14,2.7,W);u.dot(-14*j,12,2,'d3fcff')
                    u.draw('M-40 -22 Q0 -46 41 -16 L44 -60 -39 -63Z','46312150')
                u.draw('M-37 3 Q-36 -46 4 -47 Q29 -46 37 -27 L49 -33 L38 -18 L37 -1 Q32 -37 3 -36 Q-23 -37 -37 3Z','2c1d38')
                u.draw('M22 -38 L31 -51 L30 -35 M10 -43 L15 -55 L16 -40 M-30 -23 Q-20 -47 -7 -47', '112a3e','112a3e',1.8)
                u.draw('M16 22 Q23 21 26 17',None,'265f8b',1.5)
        else:
            u.draw('M-33 7 Q-4 -13 32 2 L42 -4 Q36 7 31 7 Q4 0 -33 5Z' if mood>.05 else 'M-33 -1 Q-4 11 31 2 L41 -5 Q37 9 27 10 Q-5 16 -33 -1Z','32213b','32213b',2)
        if p.wet>.01:
            ry=17+105*((t*.45+j*.23)%1)**2
            u.oval(16,30,12,3,fade('aee8ff',p.wet))
            with u.at(17,ry,p.wet):
                u.draw('M0 -22 Q1 -4 5 0 C10 13 -11 13 -6 0 Q-1 -5 0 -22Z',fade('aadafe',.77),W,1.1)
                u.dot(-2,1,2.5,W)


# The rig is built in a 1000 unit vertical plane. The chin rests at y=238.
INK='382c50'
NAV='192344'
SILK=('ebeeff','fcfdfe','dcebf6','a3c9e7')
def across(a,b,*c):return grad((a,0),(b,0),*c)

def locks(u,p):
    # Each S-curve has a dark underside, a broad reflected ribbon, the
    # narrow inner edge and a free end. The turns alternate over/under,
    # leaving openings all the way through the silhouette.
    t=p.time;w=p.wind
    u.draw('M-70 152 C-98 285 -120 332 -101 441 Q-55 506 18 485 Q136 481 101 301 L68 154Z',
        vert(171,475,'172249','283770','3c508b','7197d7'),NAV,1.53)
    def curl(j,k,h,b,a,line,shine):
        wave=w*(sin(t*2.38-.51*k+j*.56)*2.6+sin(t*1.68-.21*k)*1.86)
        # Two superposed slow modes, with most excursion at the far tips.
        with u.at(0,158,j,j*wave*.67,1):
            with u.at(0,-158):
                shade=vert(h,b,'1e2c60','304480','4358a3','698ed4','9bc6f8','83b0ed')
                skin=u.draw(a,shade,'233366',1.04)
                with u.clip(skin):
                    u.draw(line,vert(h,b,'364780','596fb9','95c2fc','c1e6ff'))
                    u.draw(shine,None,vert(h,b,fade('6581c3',.53),'88b8f4','d3efff'),.88)
                u.draw(shine,None,fade('7ba0df',.74),.52)
    for j in (-1,1):
        # Core, seen between the two sides of the collar.
        with u.at(0,0,j,0,1):
            u.draw('M56 143 C91 202 135 329 119 404 Q107 462 73 489 Q38 478 29 428 L-12 395 9 240Z',
                   vert(186,487,'1a2557','263674','354e93','5e7bc3','91b1eb'),NAV,1.4)
            for k in range(4):
                with u.at(23+k*13,185,1,.9*w*sin(t*3.4-k)):
                    u.draw('M1 3 C36 97 0 124 39 181 C61 220 51 265 13 282 C42 258 42 220 8 173 Q-21 147 1 3',
                           vert(10,250,'24316a','425793','384e90','6782ce','7ea4e7'),fade(NAV,.56),.91)
                    u.draw('M5 24 C45 161 -7 129 28 182 Q79 258 14 282',
                           None,fade('92beef',.52),.85)
        curl(j,0,220,477,
            'M77 208 C110 288 68 330 134 373 C215 423 149 452 137 418 Q160 451 125 463 Q146 413 86 382 C35 353 99 247 77 208Z',
            'M108 353 C158 411 207 401 173 440 Q202 408 123 391 Q94 373 108 353 M126 422 Q147 448 126 464Z',
            'M104 357 C151 398 199 401 171 430 M127 417 Q145 455 119 467')
        curl(j,1,192,503,
            'M69 188 Q73 235 98 263 C131 299 109 334 132 374 C155 427 129 476 102 462 Q136 495 156 444 C146 511 64 501 85 421 Q101 376 79 342 Q31 292 69 188Z',
            'M83 226 C139 310 94 343 127 390 Q160 448 115 466 Q141 421 98 375 Q64 345 83 226 M108 475 C77 456 128 417 105 386 Q136 421 108 453 Q109 477 134 481Z',
            'M107 292 C141 354 86 399 115 449 Q124 461 136 450 M108 417 Q91 451 108 472 M119 478 Q143 481 150 467')
        curl(j,2,192,392,
            'M73 181 C77 235 100 245 126 273 C159 306 119 325 153 338 C182 352 189 391 155 390 Q138 388 143 374 Q150 394 164 379 C184 349 94 327 116 298 C130 274 64 260 73 181Z',
            'M91 239 C121 277 146 265 135 309 Q130 321 158 344 C189 371 167 398 150 387 Q191 370 146 346 C90 315 161 295 91 239',
            'M94 250 C170 298 102 306 154 340 Q185 359 174 380 M144 332 Q175 352 166 372')
        curl(j,3,206,471,
            'M67 185 C101 298 152 276 131 359 C123 388 156 419 136 448 Q118 471 104 442 C113 494 180 451 162 408 Q135 345 150 325 C152 283 87 242 67 185Z',
            'M96 259 Q150 286 143 327 Q129 363 149 388 C184 454 149 468 129 461 C176 448 139 389 136 379 C116 303 156 325 96 259',
            'M124 288 C177 329 107 344 153 403 Q184 456 129 463 M126 449 Q146 454 147 432')
        curl(j,4,179,477,
            'M51 179 Q65 296 123 322 C174 345 99 381 95 406 C86 438 123 455 136 447 C118 474 64 437 77 399 C87 365 115 366 81 333 C46 293 32 208 51 179Z',
            'M60 238 C88 306 149 306 137 351 Q134 367 106 387 Q128 361 107 340 Q58 293 60 238 M98 394 C84 449 114 444 138 445 Q92 480 82 410Z',
            'M54 233 C83 316 161 322 127 366 Q69 419 109 443 M110 451 Q125 456 139 447')
        curl(j,5,219,467,
            'M69 215 Q86 279 120 313 C166 355 70 368 114 424 C148 473 178 435 164 408 C198 448 135 496 100 437 Q60 388 97 345 Q112 331 81 293 Q60 265 69 215Z',
            'M66 228 Q74 290 124 321 C157 350 55 384 115 440 C69 373 125 378 132 354 Q143 320 105 299 M121 433 Q145 468 166 439 Q154 486 121 433Z',
            'M79 264 Q104 301 123 315 Q146 346 115 364 C78 378 100 447 137 460 C178 475 185 433 172 413')
        curl(j,6,186,383,
            'M73 185 C56 313 161 327 116 368 Q90 383 77 353 Q88 370 100 360 C128 332 34 289 73 185Z',
            'M70 211 C83 308 141 311 117 357 Q130 329 78 287 Q69 274 70 211',
            'M72 221 C74 292 148 322 114 362 M81 356 Q104 380 117 357')
        curl(j,7,204,473,
            'M67 200 C80 280 150 281 137 345 C130 381 175 376 174 432 C174 475 135 473 127 455 C151 474 187 426 130 386 C88 361 150 339 95 285 Q63 269 67 200Z',
            'M82 255 C157 318 99 355 147 386 C177 416 183 469 139 463 Q184 459 147 411 C132 396 107 380 114 340 Q117 296 82 255',
            'M70 222 C91 277 153 303 129 346 C115 373 201 415 160 453 Q150 469 133 460')
        with u.at(0,155,j,j*(.72*w*sin(t*2.48+j)),1):
            u.draw('M65 32 C82 104 114 93 145 155 C168 196 180 212 170 224 M112 163 Q151 199 123 229 C97 260 129 324 164 316 M84 105 C115 139 169 148 120 209 Q83 257 123 275',
                 None,vert(81,306,'4e64af','a2c7fb','93c8f9'),.92)
            u.draw('M66 51 C126 127 126 181 84 199 M91 128 C142 226 69 244 120 291 Q154 324 183 290 M89 113 Q124 142 122 188',
                 None,fade('829ade',.81),.6)

from portrait import head, gaze_center, tearduct

def tail(u,p):
    t=p.time
    with u.at(28,537,1,-4*sin(t*2.8)-p.kick*7):
        u.draw('M-18 -43 C13 51 139 94 160 2 C165 -17 112 -18 128 -74 Q134 -86 138 -69 C149 -49 165 -61 174 -37 C178 -63 207 -62 216 -79 C228 -33 188 -21 181 -5 C157 152 17 134 -30 49Z',vert(-68,109,'738acd','354682','2b3b7a','182958'),NAV,1.5)
        u.draw('M123 63 Q161 48 171 0 Q155 62 123 63 M135 -61 Q145 -47 149 -29 Q143 -35 135 -61 M185 -44 Q210 -56 213 -64 Q208 -43 185 -44','748ed3')
        u.draw('M142 -62 Q166 -54 172 -33 M173 -37 L171 -12 M213 -71 Q203 -56 196 -56',None,'a4b7e8',.84)
def shoe(u,p,j):
    with u.at(34*j,659,j,-j*(.9+6*p.kick)+sin(2*p.time+j)*2*abs(p.wind),1):
        u.draw('M-27 42 Q-25 113 -20 145 L-14 238 15 238 Q32 123 27 82 L31 62Z',across(-26,26,'97c2e4','d6e7f4','eff6fb','ddebf6','78b0db'),'2a6796',1.15)
        u.draw('M-29 89 L-24 120 Q-4 132 25 124 L31 69Z',fade('539bd2',.42))
        u.draw('M-18 209 Q0 214 18 209 Q12 252 19 292 L-20 296 Q-14 239 -18 209Z',across(-18,20,'a4cae7','fefeff','f1f7fb','a1c8e6'),I,1.1)
        u.draw('M-23 295 C-19 268 18 261 22 293 Q34 321 25 338 L-23 338 Q-30 317 -23 295Z',vert(275,339,'413e70','1c2047','545784','131738'),K,1.53)
        u.draw('M-18 301 Q-15 278 12 285 L17 304 Q0 299 -18 301Z',vert(281,304,'bad7ed',W))
        u.draw('M-19 296 Q-16 272 16 285 M-25 326 Q1 333 27 326',None,K,4)
        u.dot(18,287,3.3,G);u.oval(5,313,5.5,1.5,W)
        u.draw('M-17 330 Q-2 333 21 329 M-24 321 Q-25 309 -15 306',None,'888fb7',1)
def fabric(u,x,y,a,s=1):
    with u.at(x,y,s,a):
        u.draw('M-8 -17 C-9 -9 -18 -.6 -14.3 8 Q-13.8 13 -8 13 Q-4 17.6 4 16 Q15 15 15.4 9 Q16 4 12 -4 L8 -17Z',
                  across(-15,16,'94a8cf','eaf0fc','f0f6fc','fcfeff','abbddd'),'485d8b',.86)
        u.draw('M-8 -12 C-5 -5 -6 2 -10 7 Q-7 6 -2 -2 Q0 -6 3 1 Q6 3 9 11 Q6 -.4 7 -13Z',
                vert(-12,9,'8396bf',fade('9eafcd',.35)))
        u.draw('M-7 12 Q1 16 9 12 M-11 5 Q-12 0 -8 -6',None,'fcfeff',.85)
def apron_frill(u):
    # Arc length is nearly uniform along the three edges of the apron.
    for j in (-1,1):
        with u.at(0,0,j,0,1):
            for x,y,a,z in [(16,211,-10,1.25),(44,202,-28,1.13),(65,186,-48,1.12),
                         (77,163,-70,1.14),(84,136,-85,1.08),(83,110,-93,1.06),
                         (78,85,-103,1.0),(72,62,-112,.99),(64,41,-115,.97),
                         (56,21,-110,.93),(51,1,-108,.96)]:
                fabric(u,x,y,a,z)
            u.draw('M37.72 1 C52 18 94 136 64 168 Q45 204 0 204 Q52 211 72 163 C103 102 45 4 43 1Z',
                   fade('718bb8',.48))
def ruche(u):
    for j in (-1,1):
        with u.at(0,0,j,0,1):
            u.draw('M40 266 Q61 259 68 263 Q76 311 46 370 L32 370Z',
                    across(34,70,'6e7fa4','d6e4f3','799dcc'),EDGE_STITCH,.95)
            for x,y,a,z in [(42,358,-72,.75),(49,341,-73,.84),(55,321,-77,.94),
                            (59,300,-78,1.03),(61.5,276,-91,1.12)]:
                fabric(u,x,y,a,z)
            u.draw('M33 370 Q55 314 43 269 Q51 263 68 263 Q42 257 39 271 Q49 316 29 370Z',
                   vert(263,371,'cad6e8','ffffff','cfdbf2'),MID_STITCH,.85)
            u.draw('M38 281 Q46 318 29 365 M60 265 Q51 266 47 270',None,WHITE_T,.86)
            for k in range(13):
                y=282+k*6
                x=40-(y-296)**2*.00235
                u.oval(x,y,1.04,1.1,'90aacd')
            for k in range(11):
                y=305+5.6*k
                u.draw(f'M4 {y-.2} Q9.6 {y+2.2} 5 {y+5.61}',None,'96aaca',.75)
            u.draw('M6 300 Q8.33 328 6 365 M28 294 Q39 327 27 364',None,WHITE_T,1.36)
EDGE_STITCH='475e8c';MID_STITCH='7c8fb6';WHITE_T='fbfdff'
def gown(u,p):
    t=p.time
    for j in (-1,1):shoe(u,p,j)
    with u.at(0,423,1,2.7*sin(2.6*t)*p.wind):
        for r in [1,0]:
            for i in range(-8,9):
                fabric(u,(20.7-.69*r)*i,315+19*r-.68*i*i,-i*3.87+1.1*cos(i*3.83),1.29+.052*cos(i*4.17))
        dr=u.draw('M-46 -7 Q-94 17 -123 123 L-175 269 C-141 312 129 322 175 269 Q148 215 119 118 Q89 18 46 -7Z',across(-173,177,'242750','313769','242a57','424876','26295d','3a4376','171c43'),K,1.7)
        with u.clip(dr):
            for i in range(-4,5):
                with u.at(i*12,5,1,-i*4.4+sin(t*2+i)*.9*p.wind):
                    u.draw('M0 0 Q10 110 27 324 L-15 323 Q-6 155 0 0Z',across(-13,28,fade('15163a',.1),fade('121331',.82),fade('606699',.38),fade('737cb5',.17)))
                    u.draw('M6 88 Q19 211 17 317',None,fade('818fbd',.24),1)
        for d in [0,5]:
            u.draw(f'M-169 {254+d} C-109 {303+d} 118 {301+d} 169 {254+d}',None,G,1.3 if d==0 else 2)
        for j in [-1,1]:
            with u.at(0,0,j,0,1):
                for i in range(9):
                    x=9+i*18
                    with u.at(x,283-x*x*.00118,.91,-x*.16):
                        u.draw('M-11 0 Q0 -12 11 0 M0 -5 Q-6 -11 0 -17 Q6 -12 0 -5 M-11 -9 Q-1 -11 0 -5 Q-6 -4 -11 -9',None,G,1.14)
                        u.dot(-8,-4,1.23,W)
                with u.at(98,251,.78,-9):
                    u.draw('M-2 0 L-24 60 -10 55 -4 62 4 8 12 59 20 51 25 56 9 0Z','4794cf',G,1.6)
                    for k in [-1,1]:
                        with u.at(0,0,k,0,1):u.draw('M1 -2 Q28 -22 25 6 Q21 20 5 5Z',vert(-11,13,'6fabd9','cfe3f2','4492ce'),K,1.45)
                    u.dot(0,0,6.2,G)
        apron_frill(u)
        u.draw('M-40 -5 C-69 52 -86 130 -62 170 Q-44 203 0 202 Q57 205 69 160 Q82 98 40 -5Z',across(-74,73,'abcee9','f7fbfd','e6f0f8','fcfefe','c9e0f1','f8fbfd','cfe3f2'),L,1.18)
        u.draw('M-28 1 Q-66 104 -10 164 Q-51 95 -28 1 M0 69 Q35 40 31 0 Q30 38 0 69 M12 1 Q60 25 50 129 Q77 86 29 0',vert(0,162,'92bfe2',fade('d1e4f3',.36)))
        u.draw('M-62 127 Q-62 196 1 197 Q64 196 64 133',None,'afd0ea',1.7)
        u.draw('M-31 9 C-10 28 -14 48 1 45 C17 41 15 21 29 9 Q22 95 2 101 Q-15 100 -22 53 Q-10 80 1 79 C14 77 17 45 21 37 C6 69 -10 60 -31 9Z',
               vert(3,109,fade('90a4c7',.46),fade('bfd6ed',.19)))
        u.draw('M-38 17 Q-69 87 -60 145 M-61 149 C-51 202 19 208 48 179',None,W,1.58)
        with u.at(0,159,.88):whale(u)
    # neckline, bodice
    u.draw('M-18 199 L-18 252 -46 264 3 304 46 265 18 251 18 199Z',vert(215,266,'526e9e','99b5d7','e8f3fc'),'245a84',1.14)
    u.draw('M-25 259 Q-68 258 -72 282 Q-74 331 -47 368 L-43 424 Q0 445 43 424 L47 370 Q74 333 72 283 Q66 256 25 259Z',across(-67,65,'151835','434b81','1d2147','3a4078','1c2242'),NAV,1.56)
    u.draw('M-33 266 C-45 282 -61 322 -34 373 L32 373 C64 326 45 291 34 266Z',across(-45,45,'9ac4e4','f6fafd','fefeff','d9e9f5','fcfdfe','a6cbe8'),I,1.1)
    u.draw('M-46 334 Q-31 364 -15 354 Q23 374 46 333 L39 378 -39 378Z',vert(332,373,fade('71acda',.05),'87b9df'))
    for i in range(-3,4):
        if i:
            u.draw(f'M{i*8} 280 Q{i*16} 334 {i*8} 370',None,'9ac4e4',.96)
    ruche(u)
    u.draw('M-45 368 Q0 371 45 368 L41 419 -41 419Z',across(-42,43,'23254e','464b77','23244d'),NAV,1.25)
    for y in (307,331,355):u.dot(0,y,3.56,I);u.dot(-1,y-1,.9,'8a95c2')
    for j in [-1,1]:
        for y in (382,403):u.dot(j*18,y,5.4,radial(j*18-1.7,y-2,8,W,'97c3e4','3077ae'),0)
    u.draw('M-44 413 Q0 420 44 413 L46 430 Q3 436 -46 430Z',vert(413,433,'a4cae7',W,'b3d3eb'),L,1.06)
    u.draw('M-22 259 L-24 248 Q-20 238 -14 246 Q-5 241 0 251 Q8 241 15 246 Q20 240 24 247 L22 259 0 273Z',vert(241,266,'a9bad2','e4edf8'),I,1)
    for j in (-1,1):
        with u.at(0,0,j,0,1):
            u.draw('M5 263 Q4 246 13 247 Q6 249 10 264 M18 248 Q16 253 20 258',fade('8aa0c5',.46))
            u.draw('M31 373 L27 410 M-1 372 L-1 409',None,fade('93bee4',.32),.64)
    with u.at(0,273):
        u.draw('M-12 2 L-33 34 -16 31 -11 40 0 7 13 41 18 32 32 33 13 0Z',across(-25,25,'505380','141733','535779'),K,1.1)
        u.draw('M-29 29 L-18 26 -14 32 M15 33 L19 26 25 28',None,G,.75)
        bow(u);u.oval(0,0,8.2,9.3,radial(2,4,14,'99f4ff','548bd4','2a4388'),G,2)
        u.oval(-3,-3,2,2.5,W)
        u.oval(0,0,6.13,7.16,None,'56e6fa',.72)
        u.oval(2,4,2.35,1.26,'82ccec')

def arm(u,p,j):
    a=p.right if j>0 else p.left;h=p.hug
    with u.at(65*j,286,j,-j*mix(a*.74,10,h),1):
        u.draw('M-7 -12 Q20 -33 28 10 C32 32 49 53 22 68 L22 117 Q11 130 -11 119 L-18 71 Q-31 54 -22 34Z',across(-23,33,'1d2042','474a80','393969','1a1c47'),K,1.4)
        u.draw('M-8 73 Q1 48 18 54 L26 47 Q16 63 13 69 M-17 60 Q-10 67 -9 42Z M-14 113 Q-5 93 9 84 L-5 109Z','242649')
        u.draw('M8 -11 Q31 15 26 35 Q22 19 10 18 Q19 18 8 -11',fade('8995bf',.55))
        with u.at(4,111,1,-mix(10+.26*a+2*sin(3.4*p.time),-146,h)):
            u.draw('M-16 -3 Q-3 -8 14 -6 C17 31 37 68 23 93 Q1 108 -22 94 Q-35 68 -16 2Z',across(-28,31,'1c2245','474978','323668','202149'),K,1.32)
            u.draw('M-12 -3 L6 9 -15 5 -10 22 -19 16 M-20 88 Q-17 76 -9 72 L-14 91 Q-4 72 19 71 Q4 90 7 95Z','232447')
            u.draw('M-23 92 Q-3 86 22 92 L25 106 -25 106Z',I,K,1.3)
            u.draw('M-23 99 Q-3 94 23 99 M-21 104 Q0 100 23 104',None,G,.68)
            u.draw('M-17 91 Q-9 72 -16 45 Q-11 60 -8 79 L-1 68 Q-8 84 -5 89 M18 8 Q13 37 30 55 L21 22Z',fade('7e94ca',.32))
            for i in range(-2,3):u.star(i*8,97+i*i*.4,3.7,G)
            for i in [-1,0,1]:fabric(u,i*15,116,-10*i,.94)
            with u.at(0,126,.913,j*(4.4*sin(3.4*p.time)+5),1.027):
                u.draw('M-9 -4 Q0 0 10 -4 Q10 6 16 15 Q22 24 20 41 L18 50 Q14 53 14 44 L13 31 L12 55 Q8 61 7 53 L6 34 L5 58 Q0 65 0 55 L-1 34 L-3 53 Q-8 58 -8 49 L-9 22 Q-14 24 -17 33 Q-21 42 -24 35 Q-23 26 -17 18 Q-14 14 -9 -4Z',across(-20,20,'7cb3dd','d4e6f4','ebf3fa','b0d1ea'),'2d70a4',1.2)
                u.draw('M-9 0 L10 -2 12 6 Q-3 5 -11 9Z M-9 21 Q0 18 6 25 L-5 22Z','93c0e3')
                u.draw('M0 32 L1 46 M7 33 L8 46 M14 33 L15 42',None,'e8f2f9',1.4)
def girl(u,p):
    with u.at(p.x,p.y,p.scale,p.roll):
        with u.at(0,-505):
            tail(u,p)
            locks(u,p)
            for j in [-1,1]:
                if p.hug<.46:arm(u,p,j)
            gown(u,p)
            if p.hug>=.46:
                for j in [-1,1]:arm(u,p,j)
            with u.at(0,232+1.5*sin(3*p.time),1,p.head):
                with u.at(0,-232):head(u,p)
def export():
    root=Path(__file__).resolve().parent
    from typecase import proof
    proof(root)
if __name__=='__main__':export()

def profile(u,p,j):
    # Facing the viewer's left shows the bow. The far ear stays occluded.
    t=p.time
    with u.at(0,146,j,0,1):
        u.oval(6,10,78,91,across(-67,88,'2d3870','4e6ab6','172759'),NAV,1.48)
        u.draw('M-62 -9 Q-54 30 -62 40 L-77 49 Q-77 52 -69 57 L-68 66 L-65 70 Q-62 78 -60 80 Q-61 93 -51 93 L-21 87 Q18 80 36 42 L36 -18Z',
               radial(-38,57,81,'f4f9fc','d2e5f3','76afdb'),'27618d',1.3)
        u.draw('M-64 46 Q-54 26 -27 38 Q-41 14 -55 18 L-61 29Z','93c0e3')
        u.oval(-37,57,17,8,radial(-37,57,19,'a8cce8',fade('b6d4ec',0)))
        with u.at(-73,21,.33,0,.39):eye(u,p,1)
        u.draw('M-67 66 Q-62 68 -57 66',None,'2a6897',1.25)
        if p.sing>.23:u.oval(-65,67,2.3,4.2*p.sing,'27608c')
        u.draw('M-40 -62 Q-14 -107 44 -68 C113 -31 70 59 116 119 C42 105 1 41 -7 -15Z',
         across(-16,93,'3c4c8b','4253a5','324786','182653','5474b0'),NAV,1.5)
        for i in range(-4,5):
            with u.at(-27,18,.94,i*14+45):fabric(u,0,-92,180,.99)
        u.draw('M-19 -69 Q-84 -53 -78 27 L-66 46 Q-73 24 -58 -4 L-61 10 Q-42 1 -24 48 Q-24 66 -49 75 Q-20 73 -13 60 Q-36 108 -13 144 C-41 98 23 95 16 38 C38 -4 10 -58 -19 -69Z',
             across(-79,14,'7295cb','405399','5164a8','283b75','5a72b8'),NAV,1.1)
        u.draw('M-29 -54 Q-38 3 -15 25 Q3 49 -31 72 Q14 51 -18 1 Q-34 -25 -29 -54 M-52 -40 Q-71 -14 -55 16 Q-59 -14 -52 -40','6c8acd')
        u.draw('M-30 -49 Q-70 10 -33 38 M-13 -54 Q39 66 -29 73 M47 -17 C61 53 112 83 87 109',None,'8babe3',.89)
        u.draw('M-65 -24 L-51 -33 -47 -29 -40 -38 -41 -28 -45 -19 -52 -23 -61 -15Z M-16 -34 L-6 -28 -2 -32 4 -18 -3 -21 -9 -16Z','829adb')
        with u.at(16,19,.69,18+4*sin(t*3),.74):fin(u)
        if j>0:
            with u.at(19,7,.66,7):bow(u,True)
        with u.at(-19,-77,.87,3*sin(t*3)):
            u.draw('M0 0 C6 -43 -51 -39 -51 -12 Q-25 -45 -3 -3Z',vert(-24,0,'8da8ed','384d9c'),NAV,.84)
def sidegirl(u,p,side):
    with u.at(p.x,p.y,p.scale,p.roll):
        with u.at(0,-505):
            tail(u,p)
            with u.at(23*side,1,.88,0,1):locks(u,p)
            with u.at(0,0,.675,0,1):
                arm(u,p,side);gown(u,p)
            with u.at(46*side,0):arm(u,p,-side)
            with u.at(0,232,1,p.head):
                with u.at(0,-232):profile(u,p,side)
def backgirl(u,p):
    with u.at(p.x,p.y,p.scale,p.roll):
        with u.at(0,-505):
            for j in [-1,1]:arm(u,p,j)
            gown(u,p)
            u.draw('M-44 399 Q-101 428 -175 692 Q0 760 175 692 Q94 422 44 399Z',
                across(-171,174,'1b2549','424c7a','222650','454e7f','161838'),K,1.4)
            for i in [-3,-2,-1,0,1,2,3]:
                with u.at(i*14,430,1,-i*5.5):
                    u.draw('M0 0 L23 268 2 280 -13 274Z',across(-14,25,'202145','3a416e','232751'))
            u.draw('M-159 671 Q0 733 159 671 M-160 675 Q0 739 160 675',None,G,2)

            with u.at(-15,-25,-1,0,1):tail(u,p)
            locks(u,p)
            with u.at(0,0,-1,0,1):head(u,p)
            u.draw('M-70 143 C-64 54 45 50 64 130 Q87 206 41 268 Q-2 311 -11 412 Q-82 239 -70 143Z',vert(97,412,'45539c','334888','4762a6','8bb3ed'),NAV,1.17)
            for j in [-1,1]:
                with u.at(0,0,j,0,1):
                    u.draw('M9 82 C53 121 10 191 23 222 Q61 299 15 361 Q103 333 52 224 C31 172 83 144 9 82Z',vert(87,356,'3b498d','435ca0','2a387a','8cb4ea'),I,1.2)
                    u.draw('M61 208 Q52 269 18 309 Q-39 385 18 430 Q-16 388 45 319 C85 284 73 237 61 208Z',vert(211,430,'253570','5b7fc9','99c3ef'),I,1.1)
                    u.draw('M9 91 Q32 141 13 194 M60 216 Q68 246 42 298 M1 381 Q4 359 21 339',None,'718fd4',1.24)
            with u.at(-81,151,.58,4):bow(u,True)
            with u.at(0,446,1.73):bow(u)
