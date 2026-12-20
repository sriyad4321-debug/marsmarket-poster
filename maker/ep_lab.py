from cast import *

OR=hx('ff9d3c'); OD=hx('d96f1a')
def cat(k,x,y,s=1,fa=0,ba=0,rot=0,face='ok',tw=0):
    """fa and ba turn the front and back half: 0 is feet down, pi is feet up"""
    with at(k,x,y,s,rot):
        stroke(k,P_curve([(-200,-10),(-290,-60*math.cos(ba)+20*math.sin(tw*6)),(-330,-170*math.cos(ba)),(-280,-230*math.cos(ba))]),OR,34,out=INK)
        for side,X,a in((-1,-150,ba),(1,120,fa)):
            for o in(-34,34): L=150*math.cos(a); shape(k,P_rr(X+o-21,min(0,L),42,max(44,abs(L)),20),OD if o<0 else OR,lw=10,sh=0); shape(k,P_el(X+o+4,L,28,18),WHT,lw=9,sh=0)
        shape(k,P_curve([(-215,0),(-190,-72),(0,-64),(170,-74),(205,0),(170,70),(0,58),(-190,70)],True),lg(0,-80,0,80,hx('ffb866'),OD),lw=12,sh=.18)
        for i in(-120,-60,0): stroke(k,P_curve([(i,-62),(i+12,-30),(i+4,0)]),OD,13)
        c=math.cos(fa)
        with at(k,235,-60*c,1,0 if c>=0 else math.pi):
            for q in(-1,1): shape(k,P_poly([(q*84,-40),(q*70,-138),(q*18,-84)]),OR,lw=11,sh=0); shape(k,P_poly([(q*70,-62),(q*64,-112),(q*36,-82)]),hx('ffb3c7'),out=None,sh=0)
            shape(k,P_el(0,0,104,90),rg(0,0,110,hx('ffc27a'),OR,fx=-20,fy=-30),lw=12,sh=0)
            if face=='wow':
                for q in(-1,1): shape(k,P_el(q*40,-10,28),WHT,lw=8,sh=0); shape(k,P_el(q*40,-8,12),INK,out=None,sh=0)
            elif face=='cool': shape(k,P_poly([(-86,-34),(86,-34),(70,16),(16,18),(0,-12),(-16,18),(-70,16)]),INK,out=None,sh=0)
            else:
                for q in(-1,1): stroke(k,P_curve([(q*40-20,-6),(q*40,-24),(q*40+20,-6)]),INK,10)
            shape(k,P_poly([(-11,22),(11,22),(0,34)]),hx('ff7a9a'),lw=5,sh=0); stroke(k,P_curve([(-26,44),(-12,52),(0,38),(12,52),(26,44)]),INK,7)
            for q in(-1,1):
                for j in(-1,1): stroke(k,P_poly([(q*58,28+j*7),(q*128,24+j*18)],False),INK,5)
def lines(k,u):
    r=random.Random(3)
    for i in range(16): x=r.uniform(30,1050); y=(r.uniform(0,1900)-u*1900)%1500+520; stroke(k,P_poly([(x,y),(x,y+r.uniform(70,190))],False),(1,1,1,.5),8)
def floor(k,y=1560): shape(k,P_rr(-40,y,1160,500,10),lg(0,y,0,1920,hx('8b5a3c'),hx('5a3524')),lw=12,sh=0); [stroke(k,P_poly([(x,y+10),(x-60,1920)],False),hx('4a2a1c'),6) for x in range(120,1200,220)]
def b0(k,u,d):
    back(k,u,'purple',rays=False,floor=False); lines(k,u); w=.12*math.sin(u*9)
    man(k,280,1010-60*math.sin(u*3),.95,'wow',-.6+w,None,u,math.pi+w,math.pi+.6); cat(k,790,1080+50*math.sin(u*3+1),.68,math.pi,math.pi,w,'wow',u); tag(k,'VS',540,1100,120,u-.15,YEL); tag(k,'BRO',280,1500,76,u-.3,WHT); tag(k,'CAT',790,1500,76,u-.45,WHT)
def b1(k,u,d):
    back(k,u,'pink',floor=False); floor(k); p=min(1,u/.35)**2; man(k,540,1150+190*p,1.15,'shut' if u>.35 else 'wow',-.3,None,u,math.pi+.05,math.pi+.3)
    if u>.35:
        for i in range(5): a=u*4+i*1.257; shape(k,P_poly([(540+230*math.cos(a)+(26 if j%2==0 else 11)*math.cos(j*math.pi/5-1.57),1290+46*math.sin(a)+(26 if j%2==0 else 11)*math.sin(j*math.pi/5-1.57)) for j in range(10)]),YEL,lw=6,sh=0)
        tag(k,'SPLAT!',540,760,120,u-.35,RED,WHT)
def b2(k,u,d): back(k,u,'blue',rays=False,floor=False); lines(k,u); cat(k,520,1150,1.25,math.pi*(1-ease((u-.35)/.8)),math.pi*(1-.10*ease((u-.35)/.8)),.05*math.sin(u*6),'wow',u); arrow(k,900,700,830,930,u-.3,YEL); tag(k,'FRONT FIRST',540,1560,84,u-.7,YEL)
def b3(k,u,d): back(k,u,'teal',rays=False,floor=False); lines(k,u); cat(k,520,1150,1.25,0,math.pi*.9*(1-ease((u-.3)/.7)),.05*math.sin(u*6),'ok',u); arrow(k,200,700,300,930,u-.2,YEL); tag(k,'THEN THE BACK',540,1560,84,u-.6,GRN,WHT)
def b4(k,u,d): back(k,u,'yellow',floor=False); floor(k); p=min(1,u/.25)**2; cat(k,520,900+470*p-30*math.sin(min(1,max(0,u-.25)/.3)*math.pi),1.25,0,0,0,'cool',u); tag(k,'NAILED IT',540,760,92,u-.5,GRN,WHT)
def b5(k,u,d): back(k,u,'night',floor=False); floor(k); cat(k,700,1370,.95,0,0,0,'ok',u); man(k,250,1430,1.0,'side',2.4,None,u); tag(k,'BENDY SPINE',600,850,84,u-.2,YEL); tag(k,"DON'T TEST IT",705,1050,64,u-1.8,RED,WHT)
make('lab',[("Bro versus cat. Who lands better?",b0,[(0,'whoosh',.6),(.15,'pop',.7)]),("Bro lands on his face.",b1,[(.3,'thud',1),(.5,'wrong',.5)]),("The cat twists its front half first.",b2,[(0,'air',.6),(.35,'swing',.6)]),("Then the back half follows.",b3,[(0,'air',.6),(.3,'swing',.6)]),("Feet first, almost every time!",b4,[(.22,'thud',.5),(.5,'ding',.6)]),("Its bendy spine does the trick. Please don't test it!",b5,[(.2,'pop',.5),(1.8,'pop',.7)])],bpm=144,root=196,sid=14,prog=[(0,4,7),(5,9,12),(7,11,14),(5,9,12)])
