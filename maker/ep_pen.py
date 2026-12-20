from mm import *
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
def b0(k,u,d): back(k,u,'yellow'); cap(k,520,1230,1.18,rot=.06*math.sin(u*3)); ring(k,545,890,120,u-.1,RED); arrow(k,900,640,650,830,u-.3,RED)
def b1(k,u,d): back(k,u,'night',rays=False,floor=False); throat(k,u); p=min(1,u/.9); cap(k,540,700+430*ease(p),.94,False,rot=.1*math.sin(u*9)*(1-p)); tag(k,'STUCK',540,1610,96,u-1.2,RED,WHT); cross(k,850,880,90,u-1.1)
def b2(k,u,d):
    back(k,u,'night',rays=False,floor=False); throat(k,u); cap(k,540,1130,.94)
    for i in range(11):
        q=(u*.75+i/11)%1; y=600+1150*q; a=min(1,q*6,(1-q)*6); x=540+22*math.sin(i*2+u*5)*abs(q-.23)*3; shape(k,P_el(x,y,17),hx('8ff7ff',a),out=INK[:3]+(a,),lw=7,sh=0)
    tag(k,'AIR',850,760,84,u-.3,hx('8ff7ff'))
def b3(k,u,d):
    back(k,u,'blue'); p=pop(u/.35)
    with at(k,540,1120,p,.02*math.sin(u*3)): shape(k,P_rr(-390,-300,780,600,50),lg(0,-300,0,300,WHT,hx('dfe9ff')),lw=14); shape(k,P_rr(-390,-300,780,130,50),hx('2fd07f'),lw=14,sh=0); k.text('WORLD STANDARD',0,-236,58,(1,1,1)); k.text('ISO 11540',0,-30,118,INK[:3],maxw=660); k.text('SAFETY RULES FOR PEN CAPS',0,110,42,INK[:3],maxw=680)
    with at(k,850,1400,pop((u-.6)/.3),-.15): shape(k,P_el(0,0,105),YEL); stroke(k,P_poly([(-46,4),(-12,42),(52,-38)],False),INK,26)
def b4(k,u,d):
    back(k,u,'pink'); w=.10*math.sin(u*14)*(1 if u<1.9 else 0); cap(k,540,1170,1.05,rot=.35+w)
    for i,(x,y) in enumerate(((430,1330),(470,1420),(660,1290),(640,1200))):
        if u>.2+i*.2: stroke(k,lambda c,x=x,y=y:c.arc(x,y,34,.3+i,2.6+i),hx('0b1f66'),12)
    if u>1.9: cross(k,540,1150,310,u-1.9); tag(k,'STOP CHEWING',540,1640,84,u-2.2,INK,YEL)
make('pen',[("This tiny hole could save a life.",b0,[(0,'pop',.7),(.3,'whoosh',.4)]),("Pen caps are easy to chew on, and they can get stuck in your throat.",b1,[(.1,'whoosh',.5),(.9,'thud',.7),(1.2,'wrong',.5)]),("The hole helps some air get past.",b2,[(.1,'air',.8)]),("There is even a world safety standard for it.",b3,[(0,'whoosh',.4),(.6,'ding',.5)]),("It lowers the risk, it doesn't remove it. So maybe stop chewing the cap!",b4,[(.2,'click',.6),(.4,'click',.6),(.6,'click',.6),(1.9,'thud',.8)])],bpm=112,root=196)
