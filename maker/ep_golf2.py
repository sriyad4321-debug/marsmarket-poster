from cast import *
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

def b0(k,u,d):   # swing is already happening in the first frames
    back(k,u,'green',rays=False,floor=False); grass(k,1500); a=-2.3+3.2*ease(min(1,u/.32)); hit=u>.26
    man(k,300,1330,1.02,'ok' if u<.75 else 'wow',a,'club',u,.06*ease(u/.3)); 
    if not hit: golfball(k,500,1545,52,0,False)
    else: v=u-.26; x=500+390*min(1,v/.75); y=1545-620*v*1.5+1150*v*v*.95; golfball(k,x,min(y,1500+45),52,u*7,False)
    if u>1.05: tag(k,'THAT IS IT?',700,720,84,u-1.05,RED,WHT)
def b1(k,u,d):
    back(k,u,'night',rays=False,floor=False); grass(k,1560); man(k,300,1390,1.02,'sad',2.6,None,u); r=170*pop(u/.3); golfball(k,740,1180,r,0,False); tag(k,'SMOOTH',740,1420,70,u-.2,RED,WHT); tag(k,'HALF AS FAR',610,700,86,u-.9,YEL)
def b2(k,u,d):
    back(k,u,'blue',rays=False,floor=False); grass(k,1500); a=-2.3+3.2*ease(min(1,u/.3)); man(k,260,1330,1.02,'ok' if u<.6 else 'proud',a,'club',u,.06)
    if u<.25: golfball(k,460,1545,52,0)
    else: v=u-.25; q=v/1.0; x=460+900*q; y=1545-1500*q+420*q*q; P=[(460+900*q*i/10,1545-1500*q*i/10+420*(q*i/10)**2) for i in range(11)]; stroke(k,P_curve(P),(1,1,1,.8),10,[8,26]); golfball(k,x,y,52,u*9)
    if u>1.1: tag(k,'BYE!',800,900,120,u-1.1,GRN,WHT)
def b3(k,u,d): back(k,u,'teal',rays=False,floor=False); wind(k,410,1110,220,u,False); golfball(k,410,1110,220,u*1.2); tag(k,'LESS DRAG',750,1480,78,u-.9,GRN,WHT)
def b4(k,u,d):
    back(k,u,'yellow',floor=False); grass(k,1520); man(k,290,1360,1.02,'cool',-.6+.1*math.sin(u*6),None,u)
    for i,(x,y,r) in enumerate(((640,1480,78),(790,1490,78),(930,1480,78),(715,1350,78),(860,1355,78),(788,1225,78))):
        if u>.1+i*.1:
            golfball(k,x,y,r*pop((u-.1-i*.1)/.25),i,False)
            for s in range(3): q=i*1.7+s*2.1; stroke(k,P_curve([(x+30*math.cos(q)-18,y+30*math.sin(q)-12),(x+30*math.cos(q),y+30*math.sin(q)+6),(x+30*math.cos(q)+16,y+30*math.sin(q)+14)]),(.35,.38,.5,.85),7)
    tag(k,'OLD BUT FAST',740,790,62,u-1.1,INK,YEL)
make('golf',[("He hit a perfectly smooth golf ball.",b0,[(.2,'swing',.9),(1.05,'wrong',.6)]),("It flew about half as far.",b1,[(.05,'thud',.7),(.9,'boing',.5)]),("Now the one full of dents. Gone!",b2,[(.15,'swing',.9),(1.1,'pop',.7)]),("Dents help air hug the ball, so less drags it back.",b3,[(.1,'air',.5),(.9,'ding',.5)]),("Golfers noticed it because their old, beat up balls flew farther!",b4,[(.1,'pop',.5),(.3,'pop',.5),(.5,'pop',.5),(1.1,'ding',.5)])],bpm=132,root=196,style='bounce',key=0,mood='warm')
