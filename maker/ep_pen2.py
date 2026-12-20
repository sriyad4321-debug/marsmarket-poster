from cast import *
def cap(k,x,y,s=1,hole=True,rot=0,sh=.22):
    with at(k,x,y,s,rot):
        shape(k,P_rr(86,-250,58,520,28),lg(86,0,144,0,hx('5fa0ff'),hx('1646b8')),lw=11,sh=sh)
        shape(k,P_rr(70,-262,60,70,20),hx('2560d8'),lw=10,sh=0)
        body=P_curve([(-78,-290),(0,-300),(78,-290),(92,0),(108,340),(0,356),(-108,340),(-92,0)],True); shape(k,body,lg(-110,0,110,0,hx('1d55cf'),hx('6fb0ff'),hx('2f74ee'),hx('123a9c')),lw=13,sh=sh)
        with clip(k,body): shine(k,P_rr(-62,-270,26,560,13),.55)
        shape(k,P_el(0,-290,80,30),lg(0,-320,0,-260,hx('9ccaff'),hx('3d82f2')),lw=11,sh=0)
        if hole: shape(k,P_el(0,-290,38,14),hx('0b1030'),lw=8,sh=0)
def throat(k,u):
    for s in(-1,1):
        p=[(540+s*(215+14*math.sin(i*.9+u*3)),560+i*100) for i in range(15)]; o=[(540+s*700,1960),(540+s*700,560)]
        f=lambda c,p=p,o=o:(P_curve(p)(c),[c.line_to(*q) for q in o],c.close_path()); shape(k,f,lg(540+s*200,0,540+s*560,0,hx('ff8fa3'),hx('e0486a'),hx('a82850')),lw=13,sh=0); stroke(k,P_curve([(x+s*34,y) for x,y in p]),(1,1,1,.35),14)

def b0(k,u,d):   # caught in the act
    back(k,u,'pink',rays=True,floor=False); c=math.sin(u*16); man(k,540,1700,2.5,'side',2.4,None,u)
    with at(k,560,1120+8*c,1,0): cap(k,130,0,.62,True,1.45+.06*c)
    for i in range(3):
        if int(u*5+i)%3==0: stroke(k,lambda c_,i=i:c_.arc(560+i*30,1110,26,.3+i,2.4+i),INK,9)
    if u>.6: tag(k,'CAUGHT',745,620,92,u-.6,RED,WHT,rot=.1)
def b1(k,u,d):
    back(k,u,'night',rays=False,floor=False); throat(k,u); p=min(1,u/.6); cap(k,540,560+570*ease(p),.94,False,rot=.1*math.sin(u*9)*(1-p)); tag(k,'STUCK!',540,1610,104,u-.8,RED,WHT); cross(k,850,880,90,u-.7)
def b2(k,u,d):
    back(k,u,'night',rays=False,floor=False); throat(k,u); cap(k,540,1130,.94); ring(k,540,858,96,u-.05,YEL)
    for i in range(11):
        q=(u*.75+i/11)%1; y=600+1150*q; a=min(1,q*6,(1-q)*6); x=540+22*math.sin(i*2+u*5)*abs(q-.23)*3; shape(k,P_el(x,y,17),hx('8ff7ff',a),out=INK[:3]+(a,),lw=7,sh=0)
    tag(k,'AIR',850,760,84,u-.5,hx('8ff7ff'))
def b3(k,u,d):
    back(k,u,'orange',floor=False); man(k,330,1420,1.15,'proud' if u<1.0 else 'side',-.9,None,u)
    with at(k,720,1080,pop(u/.3),.08*math.sin(u*3)): cap(k,0,0,.8)
    if u>1.0: cross(k,720,1080,250,u-1.0); tag(k,'NOT MAGIC',700,1560,84,u-1.1,INK,YEL)
def b4(k,u,d):
    back(k,u,'blue',floor=False); v=max(0,u-.22); man(k,320,1420,1.15,'wow' if u<.9 else 'cool',-.5,None,u,-.1*ease(u/.2)*(u<.9))
    x,y=430+900*v,1080-620*v+820*v*v
    if v>0 and x<1200: cap(k,x,y,.42,True,v*11)
    if u>.5: tag(k,'PTOO!',700,820,120,u-.5,GRN,WHT)
def bi(k,u,d):
    back(k,u,'blue'); p=pop(u/.35)
    with at(k,540,1120,p,.02*math.sin(u*3)): shape(k,P_rr(-390,-300,780,600,50),lg(0,-300,0,300,WHT,hx('dfe9ff')),lw=14); shape(k,P_rr(-390,-300,780,130,50),hx('2fd07f'),lw=14,sh=0); k.text('WORLD STANDARD',0,-236,58,(1,1,1)); k.text('ISO 11540',0,-30,118,INK[:3],maxw=660); k.text('SAFETY RULES FOR PEN CAPS',0,110,42,INK[:3],maxw=680)
    with at(k,850,1400,pop((u-.6)/.3),-.15): shape(k,P_el(0,0,105),YEL); stroke(k,P_poly([(-46,4),(-12,42),(52,-38)],False),INK,26)
make('pen',[("Be honest, you chew these.",b0,[(0,'click',.7),(.3,'click',.7),(.6,'pop',.7),(.9,'click',.5)]),("If one gets stuck in your throat,",b1,[(.1,'whoosh',.5),(.6,'thud',.8),(.8,'wrong',.5)]),("this tiny hole helps some air get past.",b2,[(.1,'air',.8),(.5,'ding',.4)]),("There is even a world safety rule for it.",bi,[(0,'whoosh',.4),(.6,'ding',.5)]),("It lowers the risk. It is not magic.",b3,[(.1,'pop',.5),(1.0,'thud',.7)]),("So spit it out, bro!",b4,[(.2,'whoosh',.8),(.5,'pop',.8),(1.0,'boing',.4)])],bpm=104,root=220,style='sneaky',key=-2,mood='warm')
