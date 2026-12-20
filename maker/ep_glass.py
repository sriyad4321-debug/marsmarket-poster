from cast import *
ITEMS=((3,'WINE GLASS',RED),(2,'WINDSHIELD',YEL),(1,'SIDE WINDOW',GRN))
def board(k,n,u):
    for i,(r,nm,c) in enumerate((ITEMS[2],ITEMS[1],ITEMS[0])):
        y=1440+i*128; on=(3-r)<=n
        shape(k,P_rr(90,y-50,900,104,30),(1,1,1,.96) if on else (1,1,1,.25),lw=9,sh=.18); shape(k,P_el(150,y+2,42),c,lw=8,sh=0); k.text(str(r),150,y+2,56,INK[:3])
        if on: p=pop(u/.3) if (3-r)==n else 1; k.text(nm,590,y+2,62*p,INK[:3],maxw=680)
def wine(k,u):
    p=min(1,u/.35)**2; br=u>.4
    if not br:
        with at(k,540,700+400*p,1,.4*p): shape(k,P_curve([(-130,-250),(-120,-60),(0,30),(120,-60),(130,-250)]),lg(-130,0,130,0,hx('e8f7ff',.9),hx('9fd8f0',.8)),lw=12); shape(k,P_curve([(-122,-130),(-95,-40),(0,18),(95,-40),(122,-130)],True),hx('c2274b'),lw=8,sh=0); stroke(k,P_poly([(0,30),(0,210)],False),hx('cdeeff'),16,out=INK); shape(k,P_el(0,220,95,20),hx('cdeeff'),lw=10)
    else:
        v=u-.4; r=random.Random(4); shape(k,P_el(540,1240,min(330,700*v),50),hx('c2274b',.85),lw=9,sh=0)
        for i in range(17):
            a=-math.pi*r.random(); s=r.uniform(220,620); x=540+math.cos(a)*s*min(v,.55); y=min(1240,1130+math.sin(a)*s*min(v,1)*1.1+900*v*v); L=r.uniform(60,130)
            with at(k,x,y,1,r.uniform(0,6)+ (v*5 if y<1235 else 0)): shape(k,P_poly([(-L,14),(L*.2,-L*.28),(L,-4),(L*.1,L*.2)]),lg(-L,0,L,0,hx('ffffff',.95),hx('8fd0ea',.9)),lw=7,sh=.15)
def shield(k,u):
    with at(k,540,930,pop((u+.1)/.3)):
        p=P_curve([(-400,250),(-330,-190),(0,-250),(330,-190),(400,250),(0,300)],True); shape(k,p,lg(-380,-200,380,260,hx('bfeeff'),hx('6fb6dc')),lw=20)
        with clip(k,p):
            shine(k,P_poly([(-300,300),(-60,-300),(40,-300),(-200,300)]),.25); q=ease((u-.4)/.35); r=random.Random(7)
            if q>0:
                for i in range(19):
                    a=i*math.tau/19+r.uniform(-.1,.1); stroke(k,P_poly([(70,-30)]+[(70+math.cos(a+r.uniform(-.1,.1))*s*q,-30+math.sin(a)*s*q) for s in(80,190,330,560)],False),(1,1,1,.95),6)
                for R in(60,125,210,310): stroke(k,P_poly([(70+math.cos(i*math.tau/19)*R*q*r.uniform(.88,1.1),-30+math.sin(i*math.tau/19)*R*q*r.uniform(.88,1.1)) for i in range(19)]),(1,1,1,.75),5)
    tag(k,'HOLDS ON',540,610,76,u-1.6,YEL)
def car(k,u):
    v=max(0,u-.45); r=random.Random(1)
    shape(k,P_curve([(40,1180),(60,1040),(230,985),(370,760),(560,725),(760,770),(880,975),(1010,1030),(1045,1180),(1000,1250),(80,1250)],True),lg(0,720,0,1260,hx('ff6b5e'),hx('b3202f')),lw=14)
    for x in(260,830): shape(k,P_el(x,1245,92),hx('1c1f35'),lw=12); shape(k,P_el(x,1245,44),hx('d9deea'),lw=9,sh=0)
    W1=P_poly([(318,965),(415,805),(560,785),(560,965)]); W2=P_poly([(600,785),(728,812),(812,965),(600,965)])
    for w in(W1,W2): shape(k,w,hx('1b1f3d'),lw=12,sh=0)
    with clip(k,W2): k.c.set_source_rgba(.62,.9,1,.55); k.c.paint(); shine(k,P_poly([(640,980),(720,770),(760,770),(690,980)]),.3)
    stroke(k,P_poly([(580,780),(580,1235)],False),INK,8); shape(k,P_rr(480,1030,66,20,9),hx('ffd0c8'),lw=7,sh=0)
    if not v:
        with clip(k,W1): k.c.set_source_rgba(.62,.9,1,.55); k.c.paint(); shine(k,P_poly([(360,980),(450,770),(490,770),(410,980)]),.3)
        return
    for j in range(11):
        for i in range(15):
            x,y=330+i*16,796+j*16
            if x<318+(965-y)*.6: continue
            d=math.hypot(x-450,y-880)/420; w=max(0,v-d*.5); g_=1335-r.random()*70*max(0,1-abs(x-450)/170); yy=min(g_,y+1500*w*w); xx=x+r.uniform(-110,110)*min(1,w*2)
            with at(k,xx,yy,1,w*r.uniform(-8,8) if yy<g_ else r.random()*3): k.c.rectangle(-9,-9,18,18); k.c.set_source_rgba(.62+.3*r.random(),.92,1,.97); k.c.fill_preserve(); k.c.set_source_rgba(.05,.3,.42,.9); k.c.set_line_width(2.4); k.c.stroke()
def b(n,fn,pal,ex=None):
    def f(k,u,d): back(k,u,pal,floor=False); fn(k,u); board(k,n,u)
    return f
def intro(k,u,d): back(k,u,'purple',floor=False); board(k,-1,u); tag(k,'WORST TO BEST',540,820,92,u-.2,YEL); [shape(k,P_poly([(x-26,y+60),(x+8,y-80),(x+34,y+20)]),hx('c8f2ff',.95),lw=9) for i,(x,y) in enumerate(((270,1120),(400,1060),(540,1130),(680,1050),(810,1120))) if u>.3+i*.08]
def outro(k,u,d): back(k,u,'yellow',floor=False); man(k,540,1180,1.35,'cool',-.5+.1*math.sin(u*8),None,u,0,math.pi+.5); board(k,2,9)
make('glass',[("Ranking the most satisfying glass breaks.",intro,[(0,'whoosh',.5),(.2,'pop',.7)]),("Number 3, a wine glass. Sharp shards. Ouch.",b(0,wine,'pink'),[(.4,'click',.9),(.42,'ding',.3),(.5,'wrong',.4)]),("Number 2, a windshield. It cracks, but a plastic layer holds it.",b(1,shield,'orange'),[(.1,'pop',.5),(.4,'click',.9),(1.6,'ding',.4)]),("Number 1, car side windows. They crumble into tiny cubes!",b(2,car,'teal'),[(.45,'thud',.8),(.55,'keys',.8),(1.6,'ding',.5)]),("Would you rank them the same?",outro,[(.1,'boing',.5)])],bpm=124,root=207,sid=18)
