from mm import *
PAP=hx('fbf7ec')
def paper(k,u):
    k.c.set_source_rgba(*PAP); k.c.paint(); k.c.set_source_rgba(.2,.4,.8,.13); k.c.set_line_width(3)
    for y in range(80,H,86): k.c.move_to(0,y); k.c.line_to(W,y)
    k.c.stroke(); k.c.set_source_rgba(.9,.2,.2,.25); k.c.move_to(96,0); k.c.line_to(96,H); k.c.stroke()
def man(k,x,y,s=1,face='ok',arm=0,hammer=False,t=0,lean=0):
    wob=lambda i:5*math.sin(math.floor(t*8)*2.1+i)
    with at(k,x,y,s,lean):
        for q in(-1,1): stroke(k,P_curve([(0,40),(q*45+wob(1),140),(q*80,270)]),INK,20)
        stroke(k,P_curve([(0,-190),(wob(2),-80),(0,40)]),INK,20); stroke(k,P_curve([(0,-140),(-80,-80+wob(3)),(-120,0)]),INK,20)
        ax,ay=150*math.cos(arm),-140+150*math.sin(arm); stroke(k,P_curve([(0,-140),(ax*.5,ay*.5-80),(ax,ay)]),INK,20)
        if hammer:
            with at(k,ax,ay,1,arm+.2): shape(k,P_rr(-20,-12,230,24,10),hx('c98a4a'),lw=9,sh=0); shape(k,P_rr(170,-64,74,128,14),hx('9aa3bd'),lw=10,sh=0)
        shape(k,P_el(0,-300,118),WHT,lw=18,sh=0)
        if face=='ok': [shape(k,P_el(q*40,-320,12),INK,out=None,sh=0) for q in(-1,1)]; stroke(k,P_curve([(-45,-270),(0,-245),(45,-270)]),INK,12)
        if face=='wow': [shape(k,P_el(q*42,-325,30),WHT,lw=9,sh=0) or shape(k,P_el(q*42,-325,11),INK,out=None,sh=0) for q in(-1,1)]; shape(k,P_el(0,-245,22,32),INK,out=None,sh=0)
        if face=='cool': shape(k,P_poly([(-95,-350),(95,-350),(80,-300),(20,-296),(0,-330),(-20,-296),(-80,-300)]),INK,out=None,sh=0); stroke(k,P_curve([(-40,-255),(10,-240),(50,-268)]),INK,12)
def window(k,broken,v=0):
    stroke(k,P_rr(640,760,320,620,20),INK,22); r=random.Random(8)
    if not broken: shape(k,P_rr(652,772,296,596,12),hx('9fe3f7',.7),out=None,sh=0); stroke(k,P_poly([(700,1000),(840,820)],False),WHT,16); stroke(k,P_poly([(740,1060),(900,860)],False),WHT,16); return
    for j in range(17):
        for i in range(8):
            x,y=670+i*36,790+j*35; w=max(0,v-math.hypot(x-680,y-980)/1100); yy=min(1610-r.random()*110*math.exp(-((x-800)/170)**2),y+1900*w*w); xx=x+r.uniform(-90,90)*min(1,w*2.4)
            with at(k,xx,yy,1,w*r.uniform(-7,7) if yy<1480 else r.random()*3): shape(k,P_rr(-15,-15,30,30,4),hx('9fe3f7'),lw=5,sh=0)
def b0(k,u,d): paper(k,u); window(k,False); man(k,360,1400,1.12,'ok',-1.9+.12*math.sin(u*9),True,u)
def b1(k,u,d):
    paper(k,u); h=min(1,u/.22); br=u>.22; window(k,br,u-.22); man(k,360,1400,1.12,'wow' if u>.45 else 'ok',-1.9+1.75*h**2,True,u,lean=.10*h)
    if .22<u<.6: tag(k,'CRUNCH!',700,690,104,u-.22,YEL,rot=-.12)
def b2(k,u,d):
    paper(k,u); window(k,True,9); man(k,360,1400+10*math.sin(u*10),1.12,'cool',-.5+.15*math.sin(u*6),False,u)
    if u>.5: tag(k,'NO SHARP SPEARS',600,680,70,u-.5,GRN,WHT)
make('s3_stickman',[("Bro tried to break a car window.",b0,[(.1,'boing',.5)]),("And it turned into a pile of cubes?",b1,[(.0,'swing',.6),(.22,'thud',.9),(.3,'keys',.8),(.8,'boing',.4)]),("It's built that way, so it is less likely to slice you.",b2,[(.5,'ding',.5)])],bpm=126,root=220)
