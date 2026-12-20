from cast import *

mix=lambda a,b,q: tuple(a[i]+(b[i]-a[i])*q for i in range(3))+(1,)
GR,PK=hx('c9ccd6'),hx('ff6fa5')
def bird(k,x,y,s=1,q=1,t=0,eat=0):
    c=mix(GR,PK,q); d=lite(c,-.22)
    with at(k,x,y,s):
        stroke(k,P_curve([(10,60),(14,230),(8,430)]),d,15,out=INK); stroke(k,P_curve([(40,60),(96,190),(30,250)]),d,15,out=INK); stroke(k,P_poly([(8,430),(70,436)],False),d,15,out=INK)
        n=[(-110,-30),(-190,-130),(-110,-260),(-150,-390+10*math.sin(t*4))] if not eat else [(-110,-30),(-240,-90),(-290,120),(-280,330+16*math.sin(t*9))]
        stroke(k,P_curve(n),c,44,out=INK)
        shape(k,P_curve([(-150,0),(-70,-95),(90,-90),(215,-20),(120,75),(-60,85)],True),lg(0,-100,0,90,lite(c,.35),d),lw=12); [stroke(k,P_curve([(i,-30),(i+50,10),(i+110,4)]),d,10) for i in(-40,20)]
        hx_,hy=n[-1]
        with at(k,hx_-20,hy-(6 if not eat else -6),1,0 if not eat else -1.15): shape(k,P_el(0,0,56,46),c,lw=11,sh=0); shape(k,P_curve([(-46,-14),(-112,-6),(-128,52),(-92,50),(-48,26)],True),hx('fff0e0'),lw=9,sh=0); shape(k,P_curve([(-112,6),(-130,54),(-96,50)],True),INK,out=None,sh=0); shape(k,P_el(-8,-10,15),WHT,lw=6,sh=0); shape(k,P_el(-11,-10,7),INK,out=None,sh=0)
def chick(k,x,y,s,t):
    with at(k,x,y+12*abs(math.sin(t*6)),s):
        for q in(-1,1): stroke(k,P_poly([(q*40,90),(q*44,190),(q*80,192)],False),hx('8b8f9e'),16,out=INK)
        r=random.Random(2); pts=[(math.cos(i*math.tau/44)*(170+(5 if i%2 else -3)),math.sin(i*math.tau/44)*(140+(5 if i%2 else -3))) for i in range(44)]; shape(k,P_curve(pts,True),rg(0,0,190,hx('eef0f5'),hx('c3c7d3'),fx=-40,fy=-50),lw=12)
        pts=[(-60+math.cos(i*math.tau/32)*(104+(4 if i%2 else -2)),-190+math.sin(i*math.tau/32)*(94+(4 if i%2 else -2))) for i in range(32)]; shape(k,P_curve(pts,True),rg(-60,-190,120,hx('f4f5f9'),hx('cdd1dc')),lw=12,sh=0)
        shape(k,P_curve([(-146,-222),(-250,-172),(-146,-148)],True),hx('6d7180'),lw=9,sh=0); [(shape(k,P_el(-90+i*70,-210,22),WHT,lw=7,sh=0),shape(k,P_el(-94+i*70,-208,11),INK,out=None,sh=0)) for i in(0,1)]
def shrimp(k,x,y,s,r=0):
    with at(k,x,y,s,r): stroke(k,lambda c:c.arc(0,0,40,-.6,3.3),hx('ff8a5c'),34,out=INK); [stroke(k,P_poly([(math.cos(a)*24,math.sin(a)*24),(math.cos(a)*6,math.sin(a)*6+14)],False),hx('ff8a5c'),6) for a in(.3,1.1,1.9)]; shape(k,P_el(33,-24,6),INK,out=None,sh=0)
def water(k,y=1500): shape(k,P_curve([(-60,y),(270,y-20),(540,y+10),(810,y-16),(1140,y),(1140,2100),(-60,2100)],True),lg(0,y,0,1920,hx('7fe0f0'),hx('1f8fb8')),lw=12,sh=0)
def b0(k,u,d): back(k,u,'teal',floor=False); water(k,1480); chick(k,540,1260,1.35*pop((u+.2)/.3),u); tag(k,'NOT PINK?!',600,700,100,u-.75,RED,WHT); ring(k,540,1180,330,u-.5)
def b1(k,u,d):
    back(k,u,'blue',floor=False); water(k,1520)
    for i,x in enumerate((250,560,860)): chick(k,x,1340,.72*pop((u-i*.15)/.3),u+i)
    tag(k,'GRAY GANG',540,760,96,u-.6,WHT)
def b2(k,u,d):
    back(k,u,'orange',floor=False); bird(k,680,1150,1.15,.15+.15*u/d,u,1); water(k,1500)
    for i in range(7): q=(u*.8+i/7)%1; shrimp(k,360+170*math.sin(i*2.1)+30*math.sin(u*3+i),1800-240*q,.8,i+u); shape(k,P_el(150+i*130,1620+60*math.sin(i*3),13),hx('58c76a'),lw=5,sh=0)
    tag(k,'SNACK TIME',540,690,92,u-.4,YEL)
def b3(k,u,d): back(k,u,'night',floor=False); water(k,1560); q=ease((u-.2)/1.5); bird(k,590,1110,1.3,.2+.8*q,u); [shape(k,P_el(590+math.cos(i*.9+u*2)*(330-40*(i%3)),1040+math.sin(i*.9+u*2)*(300-30*(i%3)),12),PK,lw=5,sh=0) for i in range(14) if q>.15]; tag(k,'PINK!',800,700,100,u-1.3,PK,WHT)
def b4(k,u,d): back(k,u,'purple',floor=False); water(k,1560); q=ease((u-.5)/1.3); bird(k,590,1110,1.3,1-.75*q,u); shrimp(k,230,800,1.5,.2); cross(k,230,800,130,u-.3); tag(k,'FADING...',760,700,72,u-1.0,WHT)
def b5(k,u,d):
    back(k,u,'pink',floor=False); man(k,380,1420,1.35,'wow' if u<.5 else 'side',-.7,None,u); x,y=380+200*math.cos(-.7),1420-190+200*math.sin(-.7); shrimp(k,x+20,y-20,1.3,.5)
    with at(k,840,1180,1,.05): shape(k,P_el(0,0,150,220),rg(0,0,230,hx('eaf6ff'),hx('a9cbe6')),out=hx('c98a2c'),lw=26); shape(k,P_el(0,-20,70),WHT,lw=10,sh=0); [shape(k,P_el(q*24+4,-30,8),INK,out=None,sh=0) for q in(-1,1)]; stroke(k,P_poly([(-18,16),(20,14)],False),INK,8)
    tag(k,'STILL NOT PINK',540,1700,80,u-.8,INK,YEL)
make('flamingo',[("This is a baby flamingo. Wait, not pink?",b0,[(0,'pop',.6),(.75,'boing',.6)]),("They hatch gray or white.",b1,[(.0,'pop',.6),(.15,'pop',.6),(.3,'pop',.6)]),("Then they eat shrimp and algae, packed with color.",b2,[(.1,'whoosh',.4),(.4,'pop',.5)]),("Over a few years, that color fills their feathers.",b3,[(.2,'rise',.5),(1.3,'ding',.7)]),("Stop eating it, and the pink fades.",b4,[(.3,'wrong',.5)]),("Bro tried one shrimp. Nothing happened.",b5,[(.1,'click',.6),(.8,'boing',.5)])],bpm=100,root=233,prog=[(0,4,7),(-5,-1,2),(-3,0,4),(5,9,12)])
