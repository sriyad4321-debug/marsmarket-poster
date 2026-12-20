from mm import *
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
def b0(k,u,d): back(k,u,'orange'); all_(k); ring(k,302,1005,165,u-.1); arrow(k,820,1420,455,1120,u-.35)
def b1(k,u,d):
    back(k,u+2,'orange'); jeans(k); y=560+430*min(1,u/.4)**2; 
    if u<.95: coin(k,302,min(y,905)-(120*max(0,math.sin(min(1,(u-.4)/.5)*math.pi)) if u>.4 else 0),74,u*3)
    pocket(k); belt(k); cross(k,302,1000,150,u-.65)
def b2(k,u,d): back(k,u,'teal'); watch(k,540,1130,330*pop(u/.35),u,False)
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
    back(k,u,'pink'); all_(k); h=ease((u-.2)/.4); 
    for i,(e,x) in enumerate((('KEYS',330),('COINS',430),('LINT',380))): tag(k,e,x+260-i*40,1240+i*150,72,u-.9-i*.3,(YEL,GRN,WHT)[i],rot=(-.06,.05,-.03)[i])
    ring(k,302,1005,165,u-.1)
make('jeans',[("This tiny pocket is not for coins.",b0,[(.1,'pop',.7),(.35,'whoosh',.4)]),("It never was.",b1,[(.4,'coin',.7),(.65,'wrong',.6)]),("It was made for a pocket watch.",b2,[(0,'whoosh',.5),(.35,'tick',.6)]),("Levi's says that was the plan from the start.",b3,[(.15,'whoosh',.5),(1.2,'click',.8),(1.5,'ding',.4)]),("The first jeans had only 4 pockets, and this was one of them.",b4,[(.15,'pop',.6),(.43,'pop',.8),(.71,'pop',.7),(.99,'pop',.7)]),("Wristwatches took over, but the pocket stayed. What do you keep in yours?",b5,[(.1,'pop',.5),(.9,'pop',.6),(1.2,'pop',.6),(1.5,'pop',.6)])],bpm=108,root=185)
