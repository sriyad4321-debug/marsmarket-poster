from cast import *

ST,SD=hx('b9c2d8'),hx('6d7896')
def teeth(k,y,gap,n=7,h=210):   # two steel combs seen from above, gap is how far apart they sit
    w=1180/n/2
    def comb(up,oy):
        p=[(-60,oy-(420 if up else -420))]+[(-60,oy)]
        for i in range(n):
            x=-50+i*2*w+(0 if up else w); p+=[(x+6,oy),(x+14,oy+(h if up else -h)),(x+w-14,oy+(h if up else -h)),(x+w-6,oy)]
        return P_poly(p+[(1150,oy),(1150,oy-(420 if up else -420))])
    k.c.rectangle(0,y-420,W,840); k.c.set_source_rgba(*hx('0c0f22')); k.c.fill()
    shape(k,comb(True,y-h/2-gap/2),lg(0,y-400,0,y+120,hx('8f9ab8'),ST,WHT),lw=10,sh=0); shape(k,comb(False,y+h/2+gap/2),lg(0,y-120,0,y+400,WHT,ST,hx('8f9ab8')),lw=10,sh=0)
    for s in(-1,1): shape(k,P_rr(-40,y+s*(h/2+gap/2+(250 if s>0 else 330))-40,1160,600,0) if s>0 else P_rr(-40,y-h/2-gap/2-2200,1160,1920,0),lg(0,y-900,0,y+900,hx('3c4262'),hx('4b5277')),lw=10,sh=0)
def sun(k,x,y,r,u):
    for i in range(12): a=i*math.pi/6+u; stroke(k,P_poly([(x+math.cos(a)*r*1.25,y+math.sin(a)*r*1.25),(x+math.cos(a)*r*1.6,y+math.sin(a)*r*1.6)],False),YEL,20,out=INK)
    shape(k,P_el(x,y,r),rg(x,y,r,hx('fff6c0'),hx('ffc928')),lw=11)
def deck(k,y,ext,gap=0,bump=0):
    for x in(190,890): shape(k,P_poly([(x-46,y+60),(x+46,y+60),(x+66,1990),(x-66,1990)]),lg(x-60,0,x+60,0,hx('a7b0c9'),hx('6d7896')),lw=11,sh=0)
    for s in(-1,1):
        e=540+s*(70-ext+gap); p=[(540+s*760,y-40),(e+s*160,y-40),(e+s*20,y-40-bump),(e,y-30-bump),(e,y+50-bump),(e+s*20,y+60-bump),(e+s*160,y+60),(540+s*760,y+60)]; shape(k,P_poly(p),lg(0,y-40,0,y+60,hx('dfe5f3'),hx('8d97b5')),lw=12,sh=0); stroke(k,P_poly([(540+s*760,y-30),(e+s*170,y-30)],False),hx('3c4262'),16)
def b0(k,u,d): teeth(k,1250,70-30*math.sin(u*6)); man(k,540,1010,1.1,'wow',-.5+.1*math.sin(u*20),None,u,.03*math.sin(u*26),math.pi+.5); tag(k,'CHOMP!',540,1560,110,u-.6,RED,WHT)
def b1(k,u,d): back(k,u,'orange',rays=False,floor=False); sun(k,860,720,100*pop((u+.1)/.3),u); deck(k,1330,44*ease(u/1.2)); man(k,250,1180,.72,'sad',2.5,None,u); arrow(k,330,1240,480,1240,u-.4,RED,18); arrow(k,750,1240,600,1240,u-.4,RED,18); tag(k,'IT GROWS',540,1580,92,u-.6,YEL)
def b2(k,u,d): q=ease((u-.3)/.5); back(k,u,'pink',floor=False); deck(k,1330,70,0,150*q); man(k,230,1180-70*q*abs(math.sin(u*7)),.72,'wow',-.6,None,u,-.12*q,math.pi+.6); tag(k,'CRACK!',700,760,110,u-.5,RED,WHT); [stroke(k,P_poly([(540+i*60,1180-150*q),(530+i*70,1250-120*q),(556+i*72,1330-60*q)],False),INK,8) for i in(-1,1) if q>.5]
def b3(k,u,d): teeth(k,1200,150*(1-ease((u-.2)/1.2))+14); tag(k,'HOT',540,720,104,u-.2,RED,WHT); tag(k,'SLIDE TOGETHER',540,1660,80,u-.7,YEL)
def b4(k,u,d): teeth(k,1200,14+150*ease((u-.15)/1.0)); r=random.Random(4); [shape(k,P_el((r.uniform(0,1080)+20*math.sin(u*2+i)),(r.uniform(560,1900)+u*160)%1400+540,r.uniform(7,14)),WHT,lw=4,sh=0) for i in range(30)]; tag(k,'COLD',540,720,104,u-.15,hx('8ff7ff')); tag(k,'SLIDE APART',540,1660,80,u-.6,WHT)
def b5(k,u,d): back(k,u,'teal',floor=False); deck(k,1380,20+18*math.sin(u*5)); man(k,540,1170,1.05,'cool',-.5,None,u,0,math.pi+.5+.1*math.sin(u*8)); tag(k,'ROOM TO MOVE',540,1640,84,u-.4,GRN,WHT)
make('bridge',[("Why does this bridge have teeth?",b0,[(0,'click',.8),(.25,'click',.7),(.6,'pop',.7)]),("Because bridges grow in the heat.",b1,[(.1,'rise',.6),(.6,'pop',.5)]),("With no gap, they can buckle and crack.",b2,[(.3,'thud',1),(.5,'click',.9)]),("So when it's hot, the teeth slide together.",b3,[(.2,'whoosh',.6),(1.2,'click',.8)]),("When it's cold, they slide apart.",b4,[(.15,'air',.6),(1.0,'click',.6)]),("It's just a bridge with room to stretch.",b5,[(.1,'boing',.5),(.4,'ding',.5)])],bpm=92,root=165,prog=[(0,3,7),(-4,0,3),(-2,2,5),(0,3,7)])
