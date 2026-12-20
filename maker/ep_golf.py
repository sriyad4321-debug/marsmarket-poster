from mm import *
def grass(k,y=1450):
    shape(k,P_curve([(-60,y+40),(250,y-10),(620,y+24),(1140,y-16),(1140,2100),(-60,2100)],True),lg(0,y,0,1920,hx('6fe07a'),hx('178a4c')),lw=12,sh=0); r=random.Random(3)
    for i in range(44): x=r.uniform(0,W); Y=r.uniform(y+50,1900); stroke(k,P_curve([(x,Y),(x+6,Y-20),(x+16,Y-34)]),(.05,.40,.22,.5),7)
def wind(k,x,y,r,u,wide):
    for s in(-1,1):
        for n in(1.16,1.48,1.82):
            p=[]
            for i in range(22):
                X=x-r*2.6+i*r*.27; e=math.exp(-((X-x)/(r*1.0))**2); bk=max(0,(X-x)/r-.2); off=(.35+.55*(n-.7))*(1-e)+n*e; off+=min(.8,bk*.5) if wide and bk else (-min(.22,bk*.12) if bk else 0); p.append((X,y+s*r*off))
            stroke(k,P_curve(p),(1,1,1,.92),11,[70,34],-u*420)
    h=(.95 if wide else .34)*r
    for i in range(9 if wide else 5):
        q=(u*.9+i*.37)%1; X=x+r*1.2+q*r*1.7; Y=y+math.sin(i*2.4+u*4)*h*.75; R=(42 if wide else 18)*(1-.45*q); stroke(k,lambda c,X=X,Y=Y,R=R,i=i:c.arc(X,Y,R,u*9+i,u*9+i+4.6),RED if wide else GRN,12,out=INK)
def b0(k,u,d): back(k,u,'green'); grass(k); golfball(k,540,1100+18*math.sin(u*4),330*pop((u+.25)/.35),u*.9)
def b1(k,u,d):
    back(k,u,'blue',rays=False,floor=False); grass(k,1500)
    for y,far,dm,n,cl in((900,.48,False,'SMOOTH',RED),(1350,1,True,'DIMPLES',GRN)):
        p=ease((u-.1)/1.6); P=lambda q:(130+770*far*q,y-230*far**.7*math.sin(math.pi*q)); stroke(k,P_curve([P(p*i/12) for i in range(13)]),(1,1,1,.85),11,[6,28]); golfball(k,*P(p),58,u*9,dm); stroke(k,P_poly([(90,y+66),(990,y+66)],False),(1,1,1,.35),8)
        if p>.96: tag(k,n,*((760,y-60) if not dm else (330,y-60)),58,u-1.35,cl,WHT)
def b2(k,u,d): back(k,u,'orange',rays=False,floor=False); wind(k,410,1110,220,u,True); golfball(k,410,1110,220,0,False); tag(k,'DRAG!',800,1480,92,u-.6,RED,WHT)
def b3(k,u,d): back(k,u,'teal',rays=False,floor=False); wind(k,410,1110,220,u,False); golfball(k,410,1110,220,u*1.2); tag(k,'LESS DRAG',750,1480,78,u-.7,GRN,WHT)
def b4(k,u,d):
    back(k,u,'yellow'); grass(k,1520); golfball(k,300,1290,190,.4,False)
    for x,y,a in((230,1220,.5),(350,1330,-.6),(290,1400,.2),(370,1210,1.1)): stroke(k,P_curve([(x-34*math.cos(a),y-34*math.sin(a)),(x+6,y+8),(x+34*math.cos(a),y+34*math.sin(a))]),(.35,.38,.5,.85),10)
    tag(k,'OLD',300,1030,72,u-.2,WHT); p=ease((u-1.2)/.6)
    if p>0: x=560+250*p; y=1270-330*math.sin(p*1.9); golfball(k,x,y,150,u*5); tag(k,'COPIED ON PURPOSE',600,1620,62,u-2.4,INK,YEL)
make('golf',[("Why is a golf ball full of dents?",b0,[(0,'boing',.6)]),("Because a smooth ball flies only about half as far.",b1,[(.05,'swing',.9),(1.65,'thud',.7)]),("Air breaks away from a smooth ball early, and that drags it back.",b2,[(.1,'air',.7),(.6,'wrong',.45)]),("Dimples help air hug the ball longer, so there is less drag.",b3,[(.1,'air',.5),(.7,'ding',.5)]),("Golfers noticed it first. Their old, beat up balls flew farther than new ones!",b4,[(.2,'pop',.5),(1.2,'swing',.7),(2.4,'ding',.4)])],bpm=120,root=207)
