from cast import *

def sky(k,u,e=True,ey=2350,er=760):
    c=k.c; c.set_source(lg(0,0,0,1920,hx('05071a'),hx('1b1f5c'))); c.paint(); r=random.Random(9)
    for i in range(70): a=.4+.5*abs(math.sin(u*2+i)); c.new_path(); c.arc(r.uniform(0,W),r.uniform(0,H),r.uniform(2,5),0,7); c.set_source_rgba(1,1,1,a); c.fill()
    if e: earth(k,540,ey,er,u)
def earth(k,x,y,r,u):
    shape(k,P_el(x,y,r*1.06),hx('6fc8ff',.25),out=None,sh=0); shape(k,P_el(x,y,r),rg(x,y,r,hx('6ac6ff'),hx('2b7fe0'),hx('123f9c'),fx=x-r*.3,fy=y-r*.5),lw=12,sh=0)
    with clip(k,P_el(x,y,r)):
        for i,(a,d,s) in enumerate(((0,.75,.34),(1.1,.6,.26),(2.2,.8,.3),(3.4,.55,.3),(4.6,.78,.28),(5.5,.5,.2))): q=a+u*.25; shape(k,P_curve([(x+d*r*math.cos(q)+s*r*(1+.25*math.sin(j*2.3+i))*math.cos(j),y+d*r*math.sin(q)+s*r*.7*(1+.25*math.cos(j*1.7+i))*math.sin(j)) for j in range(6)],True),hx('47c46b'),lw=7,sh=0)
def astro(k,x,y,s,t,rot=0,face='ok',arm=-.6,arm2=3.7):
    with at(k,x,y,s,rot): shape(k,P_rr(-70,-200,140,190,36),hx('cfd6ea'),lw=11,sh=0); man(k,0,0,1,face,arm,None,t,0,arm2,0,hx('eef2ff')); stroke(k,P_el(0,-300,152),INK,30); stroke(k,P_el(0,-300,152),hx('dfe9ff'),16); shine(k,P_el(-60,-370,34,20,-.6),.8)
def station(k,x,y,s,rot=0):
    with at(k,x,y,s,rot):
        for q in(-1,1):
            for o in(0,1): shape(k,P_rr(q*(150+o*135)-60,-130,120,260,10),lg(0,-130,0,130,hx('3f6fe0'),hx('1c3590')),lw=9,sh=0); [stroke(k,P_poly([(q*(150+o*135)-60,-130+j*52),(q*(150+o*135)+60,-130+j*52)],False),hx('9dbbff'),4) for j in range(1,5)]
        stroke(k,P_poly([(-350,0),(350,0)],False),hx('cfd6ea'),18,out=INK); shape(k,P_rr(-80,-60,160,120,44),lg(0,-60,0,60,WHT,hx('aeb8d6')),lw=10,sh=0); shape(k,P_rr(-34,-150,68,300,30),lg(0,-150,0,150,WHT,hx('aeb8d6')),lw=10,sh=0); shape(k,P_el(0,0,22),hx('8ff7ff'),lw=7,sh=0)
def streak(k,u,n=14):
    r=random.Random(3)
    for i in range(n): x=r.uniform(30,1050); y=(r.uniform(0,1500)-u*1500)%1300+560; stroke(k,P_poly([(x,y),(x,y+r.uniform(90,220))],False),(1,1,1,.45),8)
def b0(k,u,d): sky(k,u); astro(k,540+24*math.sin(u*1.6),1380+40*math.sin(u*2),1.15,u,.35*math.sin(u*1.1),'ok'); tag(k,'ZERO GRAVITY?',540,640,84,u-.5,YEL)
def b1(k,u,d):
    sky(k,u); cross(k,540,800,150,u-.02); p=ease((u-.5)/.9)
    for i,(n,v,c) in enumerate((('GROUND',1.0,GRN),('UP THERE',.9,hx('8ff7ff')))): y=1080+i*200; shape(k,P_rr(140,y,800,110,30),(1,1,1,.14),lw=9,sh=0); shape(k,P_rr(140,y,max(60,800*v*p),110,30),c,lw=9,sh=0); k.text(n,420,y+56,58,INK[:3]); k.text(str(round(100*v*p))+'%',840 if v==1 else 770,y+56,58,INK[:3])
def b2(k,u,d): sky(k,u); streak(k,u); astro(k,540,1400+14*math.sin(u*18),1.15,u,0,'wow',-1.0+.1*math.sin(u*20),math.pi+1.0); tag(k,'FALLING',540,640,100,u-.5,RED,WHT); arrow(k,900,900,900,1220,u-.3,RED)
def b3(k,u,d): sky(k,u); streak(k,u); station(k,540,900,1.1,.05*math.sin(u*9)); astro(k,540,1420,.8,u,.1*math.sin(u*6),'side'); tag(k,'SAME SPEED',540,1720,80,u-.6,YEL)
def b4(k,u,d):
    sky(k,u,False); earth(k,540,1180,250,u); q=-1.9+u*1.5; f=lambda c:c.arc(540,1180,430,0,7); stroke(k,f,(1,1,1,.6),8,[20,22]); station(k,540+430*math.cos(q),1180+430*math.sin(q),.42,q+1.57); x,y=540+430*math.cos(q),1180+430*math.sin(q); tag(k,'MISSED!',540,1760,92,u-1.0,GRN,WHT)
def b5(k,u,d): sky(k,u); astro(k,540,1300,1.0,u,u*.5,'cool'); tag(k,'ALL DAY LONG',540,620,92,u-.4,hx('8ff7ff'))
make('space',[("He thinks there is no gravity up here.",b0,[(.1,'air',.5),(.5,'pop',.6)]),("Wrong! It's about 90 percent as strong as on the ground.",b1,[(.02,'wrong',.8),(.5,'rise',.5)]),("So why is he floating? He's falling!",b2,[(.1,'whoosh',.7),(.5,'boing',.6)]),("His space station is falling too, just as fast.",b3,[(.1,'whoosh',.6),(.6,'pop',.5)]),("But it's going sideways so fast, it keeps missing the Earth.",b4,[(.1,'swing',.6),(1.0,'ding',.6)]),("So he falls all day long.",b5,[(.1,'air',.5),(.4,'ding',.5)])],bpm=84,root=147,sid=26,prog=[(0,7,12),(-4,3,8),(3,10,15),(-2,5,10)])
