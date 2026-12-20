from cast import *
def jeans(k,front=True):
    cloth(k,P_curve([(120,760),(540,735),(960,760),(1010,1180),(1060,2100),(610,2140),(540,1600),(470,2140),(20,2100),(70,1180)],True),lw=14)
    stitch(k,P_curve([(540,860),(545,1200),(540,1600)])); stitch(k,P_curve([(655,868),(650,1150),(560,1330)]))
    with clip(k,P_curve([(120,760),(540,735),(960,760),(1010,1180),(1060,2100),(610,2140),(540,1600),(470,2140),(20,2100),(70,1180)],True)):
        for s in(1,-1):
            X=lambda x:540+s*(x-540); p=P_curve([(X(445),860),(X(425),1010),(X(300),1130),(X(60),1175),(X(60),860)]); cloth(k,p,'3f72c2','1f4288',sh=0,lw=10); stitch(k,P_curve([(X(470),862),(X(450),1025),(X(312),1158),(X(60),1205)]))
def pocket(k,y=0):
    p=P_poly([(205,900+y),(400,892+y),(398,1085+y),(302,1120+y),(208,1090+y)]); cloth(k,p,'76a7ef','3f74cc',y0=880,y1=1120,lw=11,dx=8,dy=14); stitch(k,P_poly([(222,935+y),(384,928+y)],False),6); stitch(k,P_poly([(224,925+y),(226,1077+y),(302,1103+y),(383,1073+y),(383,920+y)],False),6)
    for x in(220,386): shape(k,P_el(x,912+y,13),rg(x,912+y,13,hx('ffe0b8'),hx('b5652a'),fx=x-4,fy=908+y),lw=5,sh=0)
def belt(k):
    cloth(k,P_poly([(100,700),(980,700),(985,862),(95,862)]),'6496e6','3a68b8',y0=700,y1=862,lw=14); stitch(k,P_poly([(110,724),(970,724)],False)); stitch(k,P_poly([(110,838),(970,838)],False))
    for x in(215,865): cloth(k,P_rr(x-32,672,64,215,14),'7cabf0','3f74cc',y0=670,y1=890,lw=10); stitch(k,P_poly([(x-18,690),(x-18,870)],False),5); stitch(k,P_poly([(x+18,690),(x+18,870)],False),5)
    shape(k,P_el(540,782,50),rg(540,782,50,hx('ffe9cf'),hx('d08a4a'),hx('8a4a1c'),fx=522,fy=764),lw=9); stroke(k,P_el(540,782,32),hx('7a3f16'),5)
def all_(k): jeans(k); pocket(k); belt(k)

def b0(k,u,d):   # already stuck and pulling
    back(k,u,'orange',floor=False); all_(k); q=math.sin(u*30)*(6 if u<1.6 else 2); man(k,700+q,1530,1.25,'wow' if u>.3 else 'side',-2.6,None,u,.04*math.sin(u*30)); P=P_curve([(700+q,1355),(560+q*.6,1290),(430,1130+q),(318,1010)]); stroke(k,P,INK,27); shape(k,P_el(318,1000,24),INK,out=None,sh=0); ring(k,302,1005,150,u-.5)
    if u>.8: tag(k,'STUCK',720,640,100,u-.8,RED,WHT)
def b1(k,u,d):
    back(k,u+2,'night',floor=False); all_(k); cross(k,302,1000,150,u-.25)
    for i,(e,x,y) in enumerate((('FINGERS',720,1080),('COINS',740,1250))):
        tag(k,e,x,y,76,u-.15-i*.75,WHT); cross(k,x,y,90,u-.45-i*.75)
def b2(k,u,d): back(k,u,'teal',floor=False); man(k,290,1440,1.15,'wow',-.75,None,u); watch(k,690,1080,270*pop(u/.35),u,False); tag(k,'POCKET WATCH',600,1560,76,u-.6,YEL)
def b3(k,u,d):
    back(k,u+1,'teal'); jeans(k); p=ease((u-.15)/1.0); x=800-498*p; y=1330-560*math.sin(p*math.pi*.5)+(158*ease((u-1.1)/.4)); watch(k,x,y,82,u,False); pocket(k); belt(k)
    if u<1.1: watch(k,x,y,82,u,False)
    if u>1.5: tag(k,'PERFECT FIT',560,1330,74,u-1.5,GRN,WHT)
def b4(k,u,d):
    back(k,u,'purple')
    for i,(n,x,y) in enumerate((('FRONT',300,900),('TINY',780,900),('FRONT',300,1340),('BACK',780,1340))):
        p=pop((u-.12-i*.28)/.3)
        if p<=0: continue
        hot=i==1; s=1 if not hot else .78
        with at(k,x,y,p*(1.06+.03*math.sin(u*6) if hot else 1)): cloth(k,P_poly([(-165*s,-165*s),(165*s,-165*s),(165*s,95*s),(0,180*s),(-165*s,95*s)]),'ffd98a' if hot else '6ea0ee','ffac2f' if hot else '2f5fb5',y0=-170,y1=180,lw=12); stitch(k,P_poly([(-140*s,-120*s),(140*s,-120*s)],False)); k.text(n,0,10,52 if not hot else 46,INK[:3] if hot else (1,1,1),maxw=270)
        tag(k,str(i+1),x-150*s,y-165*s,58,(u-.2-i*.28))

def b5(k,u,d):
    back(k,u,'pink',floor=False); man(k,330,1420,1.2,'cool',-.75+.08*math.sin(u*7),None,u); x,y=330+180*math.cos(-.75),1420-168+180*math.sin(-.75); shape(k,P_rr(x-34,y-30,68,60,14),hx('23264a'),lw=10); k.text('12:00',x,y,24,(1,1,1))
    with at(k,770,1120,1.15*pop(u/.3),.05*math.sin(u*4)): k.c.translate(-302,-1005); pocket(k)
    tag(k,'STILL HERE',740,1420,80,u-.9,GRN,WHT)
make('jeans',[("Bro got his finger stuck in the tiny pocket.",b0,[(.05,'boing',.6),(.8,'pop',.7)]),("It is not for fingers, or coins.",b1,[(.25,'wrong',.5),(1.2,'wrong',.5)]),("It was made for a pocket watch!",b2,[(0,'whoosh',.5),(.3,'tick',.7),(.6,'ding',.4)]),("Levi's says that was always the plan.",b3,[(.15,'whoosh',.5),(1.2,'click',.8),(1.5,'ding',.4)]),("The first jeans had only 4 pockets, and this was one of them.",b4,[(.15,'pop',.6),(.43,'pop',.8),(.71,'pop',.7),(.99,'pop',.7)]),("Wristwatches took over. The pocket never left.",b5,[(.1,'pop',.5),(.9,'ding',.5)])],bpm=118,root=175,prog=[(0,3,7),(5,8,12),(-2,2,5),(3,7,10)])
