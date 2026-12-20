from mm import *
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
def b0(k,u,d):
    back(k,u,'purple')
    for i,(l,x) in enumerate((('F',300),('J',780))): p=pop((u-.02-i*.15)/.3); k.c.save(); k.c.translate(x,1090); k.c.scale(max(.01,p),max(.01,p)); key(k,0,0,390,l,1,1); k.c.restore(); ring(k,x,1222,92,u-.6-i*.15,RED)
def b1(k,u,d): back(k,u,'blue'); row(k,930); p=1-ease(u/.6); hand(k,[X(c) for c in"ASDF"],948+700*p); hand(k,[X(c) for c in"JKL;"],948+700*p,True)
def b2(k,u,d):
    back(k,u,'teal'); n=int(u*7); L="FJDKSLAFJ"; row(k,1420,{L[n%9]:1,L[(n+4)%9]:1}); shape(k,P_rr(170,700,740,480,36),hx('2a2d55'),lw=14); shape(k,P_rr(202,732,676,416,18),lg(0,730,0,1150,hx('eaf3ff'),hx('bcd6ff')),lw=8,sh=0)
    s="look up, not down"; k.c.select_font_face(k.font,0,1); t=s[:int(u*11)]; k.text(t+('|' if int(u*4)%2 else ' '),540,940,64,INK[:3],maxw=620)
def b3(k,u,d):
    back(k,u,'orange'); shape(k,P_rr(190,740,700,760,50),lg(0,740,0,1500,hx('4a4f78'),hx('23264a')),lw=14)
    for j,r in enumerate(("789","456","123")):
        for i,c in enumerate(r): key(k,320+i*220,870+j*225,188,c,c=='5' and u>.9,c=='5')
    ring(k,540,1095,135,u-1.1,RED)
def b4(k,u,d):
    back(k,u,'pink'); row(k,1420); sh=u>.5
    for s in(-1,1):
        x=540+s*190; shape(k,P_el(x,960,140,120),WHT,lw=13)
        if not sh: shape(k,P_el(x+20*math.sin(u*6),970,52),rg(x,970,52,hx('6aa8ff'),hx('1b3fa8')),lw=9,sh=0); shape(k,P_el(x+20*math.sin(u*6)+14,952,15),WHT,out=None,sh=0)
        else:
            with clip(k,P_el(x,960,140,120)): shape(k,P_rr(x-150,830,300,150+90*min(1,(u-.5)/.12),10),hx('ffc08a'),lw=0,out=None,sh=0)
            stroke(k,P_curve([(x-104,1020),(x,1066),(x+104,1020)]),INK,14)
    tag(k,'GO!',540,1660,96,u-1.3,GRN,WHT)
make('keys',[("Find these two bumps without looking.",b0,[(.05,'click',.8),(.2,'click',.8),(.6,'pop',.5)]),("They show your pointer fingers where to sit.",b1,[(.05,'whoosh',.45),(.6,'click',.7)]),("So you can type without ever looking down.",b2,[(.1,'keys',.6),(1.1,'keys',.5)]),("Number pads often hide one too, on the 5.",b3,[(.9,'pop',.8)]),("Close your eyes and find F and J. Did you get it?",b4,[(.5,'boing',.5),(1.3,'ding',.45)])],bpm=116,root=220)
