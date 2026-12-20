from cast import *
ROW="ASDFGHJKL;"
def key(k,x,y,s,l,hot=0,bump=0,dn=0):
    d=s*.13; a,b=(('ffe27a','ffb21f') if hot else ('ffffff','d9def0')); shape(k,P_rr(x-s/2,y-s/2+d*.2,s,s+d,s*.19),hx('8a6a10') if hot else hx('8e95b8'),lw=max(6,s*.05),dx=s*.05,dy=s*.1)
    Y=y+d*dn; t=P_rr(x-s/2,Y-s/2,s,s,s*.19); shape(k,t,lg(0,Y-s/2,0,Y+s/2,hx(a),hx(b)),lw=max(6,s*.05),sh=0)
    with clip(k,t): shine(k,P_rr(x-s*.42,Y-s*.44,s*.84,s*.2,s*.1),.55)
    k.text(l,x,Y-s*.05,s*.52,INK[:3])
    if bump: shape(k,P_rr(x-s*.17,Y+s*.27,s*.34,s*.10,s*.05),lg(0,Y+s*.27,0,Y+s*.37,hx('ffffff'),hx('6b5a1c') if hot else hx('7d84a6')),lw=max(4,s*.025),sh=0)
def row(k,y,dn=None,s=90):
    shape(k,P_rr(22,y-s*.78,1036,s*1.75,34),lg(0,y-80,0,y+90,hx('4a4f78'),hx('23264a')),lw=12)
    for i,l in enumerate(ROW): key(k,108+i*96,y,s*.93,l,l in"FJ",l in"FJ",(dn or {}).get(l,0))
X=lambda l:108+ROW.index(l)*96
def hand(k,xs,y,fl=False):
    g=lg(0,y,0,y+420,hx('ffd9b0'),hx('e79a62')); a,b=min(xs)-44,max(xs)+44
    shape(k,P_curve([(a,y+250),((a+b)/2,y+215),(b,y+250),(b+6,y+430),(b-38,y+620),(b-30,y+1500),(a+30,y+1500),(a+38,y+620),(a-6,y+430)],True),g,lw=11)
    for i,x in enumerate(xs): o=([46,10,0,20] if not fl else [20,0,10,46])[i]; shape(k,P_rr(x-34,y+o,68,330,34),g,lw=10,sh=0); shape(k,P_rr(x-19,y+o+12,38,44,18),hx('fff0e2'),lw=5,sh=0)
    k.c.new_path(); P_curve([(a+10,y+270),((a+b)/2,y+240),(b-10,y+270),(b-4,y+430),(b-48,y+620),(b-40,y+1500),(a+40,y+1500),(a+48,y+620),(a+4,y+430)],True)(k.c); k.c.set_source(g); k.c.fill()

def b0(k,u,d):   # a dare in the first second
    back(k,u,'night',rays=True,floor=False); man(k,540,1560,1.75,'ok' if u<.35 else 'shut',.55,None,u,0,2.6); tag(k,'NO PEEKING',540,640,104,u-.15,RED,WHT); row(k,1560)
def b1(k,u,d):
    back(k,u,'purple',floor=False)
    for i,(l,x) in enumerate((('F',300),('J',780))): p=pop((u-.02-i*.12)/.3); k.c.save(); k.c.translate(x,1090); k.c.scale(max(.01,p),max(.01,p)); key(k,0,0,390,l,1,1); k.c.restore(); ring(k,x,1222,92,u-.45-i*.15,RED)
def b2(k,u,d): back(k,u,'blue'); row(k,930); p=1-ease(u/.6); hand(k,[X(c) for c in"ASDF"],948+700*p); hand(k,[X(c) for c in"JKL;"],948+700*p,True)

def b3(k,u,d):
    back(k,u,'teal',floor=False); n=int(u*9); L="FJDKSLAFJ"; man(k,540,1330,1.5,'cool',.75+.12*math.sin(u*18),None,u,0,2.4+.12*math.cos(u*18)); row(k,1500,{L[n%9]:1,L[(n+4)%9]:1})
    if u>.5: tag(k,'TOO EASY',540,575,78,u-.5,GRN,WHT)
def b4(k,u,d):
    back(k,u,'orange'); shape(k,P_rr(190,740,700,760,50),lg(0,740,0,1500,hx('4a4f78'),hx('23264a')),lw=14)
    for j,r in enumerate(("789","456","123")):
        for i,c in enumerate(r): key(k,320+i*220,870+j*225,188,c,c=='5' and u>1.5,c=='5')
    ring(k,540,1095,135,u-1.6,RED)

def b5(k,u,d): back(k,u,'pink',floor=False); man(k,540,1330,1.5,'wow',-.5-.1*math.sin(u*12),None,u,0,math.pi+.5+.1*math.sin(u*12)); tag(k,'DID YOU KNOW?',540,1700,88,u-.3,YEL)
make('keys',[("Close your eyes and find F and J.",b0,[(.15,'pop',.8),(.4,'boing',.4)]),("Feel the two bumps?",b1,[(.05,'click',.8),(.17,'click',.8),(.5,'ding',.4)]),("They show your pointer fingers where to sit.",b2,[(.05,'whoosh',.45),(.6,'click',.7)]),("So you can type without looking down.",b3,[(.1,'keys',.7),(1.0,'keys',.6)]),("Many number pads hide one more, on the 5.",b4,[(.1,'whoosh',.4),(1.5,'pop',.9)]),("Did you know that one?",b5,[(.1,'boing',.5),(.3,'pop',.5)])],bpm=140,root=233,style='chip',key=3,mood='cold')
