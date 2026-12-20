from mm import *
ITEMS=((3,'WINE GLASS',RED),(2,'PHONE SCREEN',YEL),(1,'CAR WINDOW',GRN))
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
def phone(k,u):
    with at(k,540,960+10*math.sin(u*4),pop(u/.3),.06*math.sin(u*2)-.08):
        shape(k,P_rr(-190,-350,380,700,52),hx('23264a'),lw=13); scr=P_rr(-164,-322,328,644,34); shape(k,scr,lg(-160,-320,160,320,hx('6a3df0'),hx('ff7ab8')),lw=7,sh=0)
        q=ease((u-.4)/.4); r=random.Random(7)
        with clip(k,scr):
            if q>0:
                for i in range(15):
                    a=i*math.tau/15+r.uniform(-.1,.1); stroke(k,P_poly([(40,-90)]+[(40+math.cos(a+r.uniform(-.12,.12))*s*q,-90+math.sin(a)*s*q) for s in(90,210,380,640)],False),(1,1,1,.9),6)
                for R in(70,150,250): stroke(k,P_poly([(40+math.cos(i*math.tau/15)*R*q*r.uniform(.85,1.1),-90+math.sin(i*math.tau/15)*R*q*r.uniform(.85,1.1)) for i in range(15)]),(1,1,1,.7),5)
        shine(k,P_rr(-150,-310,50,620,20),.18)
def car(k,u):
    for wx in(270,810): shape(k,P_el(wx,1235,92),hx('1c1f35'),lw=12)
    shape(k,P_curve([(80,1230),(75,1080),(160,975),(310,700),(540,670),(770,700),(920,975),(1005,1080),(1000,1230)],True),lg(0,680,0,1240,hx('ff6b5e'),hx('b3202f')),lw=14)
    for wx in(185,895): shape(k,P_el(wx,1085,52,36),hx('fff2b0'),lw=10,sh=0)
    shape(k,P_rr(380,1090,320,70,24),hx('2a1a33'),lw=10,sh=0)
    for i in range(3): stroke(k,P_poly([(400,1108+i*17),(680,1108+i*17)],False),hx('8a7f9e'),5)
    shape(k,P_rr(130,1180,820,46,22),hx('d9deea'),lw=10,sh=0)
    win=P_poly([(205,965),(335,755),(735,755),(880,965)]); shape(k,win,hx('1b1f3d'),lw=12,sh=0); r=random.Random(1); v=max(0,u-.45)
    for j in range(11):
        for i in range(34):
            x,y=205+i*20,765+j*19; 
            if not(205+(965-y)*.62<x<880-(965-y)*.69): continue
            d=math.hypot(x-540,y-860)/500; w=max(0,v-d*.5); yy=min(1345-r.random()*22-max(0,46-abs(x-540)*.14),y+1500*w*w); xx=x+r.uniform(-60,60)*min(1,w*2)
            with at(k,xx,yy,1,w*r.uniform(-8,8) if yy<1290 else r.random()*3): k.c.rectangle(-9,-9,18,18); k.c.set_source_rgba(.62+.3*r.random(),.92,1,.95); k.c.fill_preserve(); k.c.set_source_rgba(.05,.3,.42,.9); k.c.set_line_width(2.2); k.c.stroke()
def b(n,fn,pal,ex=None):
    def f(k,u,d): back(k,u,pal,floor=False); fn(k,u); board(k,n,u)
    return f
def intro(k,u,d): back(k,u,'purple',floor=False); board(k,-1,u); tag(k,'WORST TO BEST',540,820,92,u-.2,YEL); [shape(k,P_poly([(x-26,y+60),(x+8,y-80),(x+34,y+20)]),hx('c8f2ff',.95),lw=9) for i,(x,y) in enumerate(((270,1120),(400,1060),(540,1130),(680,1050),(810,1120))) if u>.3+i*.08]
make('s2_ranking',[("Ranking how glass breaks.",intro,[(0,'whoosh',.5),(.2,'pop',.7)]),("Number 3, a wine glass. Sharp shards. Ouch.",b(0,wine,'pink'),[(.4,'click',.9),(.42,'ding',.3),(.5,'wrong',.4)]),("Number 2, a phone. It cracks, but holds together.",b(1,phone,'orange'),[(.1,'pop',.5),(.4,'click',.9)]),("Number 1, car windows. They crumble into tiny cubes!",b(2,car,'teal'),[(.45,'thud',.8),(.55,'keys',.8),(1.6,'ding',.5)])],bpm=124,root=207)
