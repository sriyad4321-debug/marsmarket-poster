from mm import *
import pymunk as pm
# real physics: cubes are released as the crack spreads, then fall and pile up
N=36; X0,Y0,CW,CH=160,620,21,19; IM=(560,900)
def sim(T=8.2):
    s=pm.Space(); s.gravity=(0,2300); s.iterations=14
    for a,b in(((60,1700),(1020,1700)),((60,300),(60,1700)),((1020,300),(1020,1700))): e=pm.Segment(s.static_body,a,b,14); e.friction=.8; e.elasticity=.25; s.add(e)
    rn=random.Random(2); B=[]
    for j in range(CH):
        for i in range(CW):
            b=pm.Body(1,220); b.position=(X0+i*N+N/2,Y0+j*N+N/2); d=math.hypot(b.position.x-IM[0],b.position.y-IM[1]); B.append([b,.95+d/900+rn.uniform(0,.12),False,d,rn.random()])
    ball=pm.Body(60,60*60*60/2*.5); ball.position=(560,-200); fr=[]; H_=4
    for f in range(int(T*F)):
        t=f/F; sp=.30 if .9<t<2.0 else 1   # slow motion on impact
        st=sim.t if hasattr(sim,'t') and f else 0
        for _ in range(H_):
            st+=sp/F/H_
            for o in B:
                if not o[2] and st>o[1]-.35*0:
                    b=o[0]; q=pm.Poly.create_box(b,(N-3,N-3),2); q.friction=.55; q.elasticity=.22; s.add(b,q); o[2]=True; k=max(0,1-o[3]/420); a=math.atan2(b.position.y-IM[1],b.position.x-IM[0]); b.velocity=(math.cos(a)*520*k+rn.uniform(-60,60),math.sin(a)*420*k-160*k); b.angular_velocity=rn.uniform(-9,9)
            s.step(sp/F/H_)
        sim.t=st; fr.append((st,[(o[0].position.x,o[0].position.y,o[0].angle,o[4],o[2]) for o in B]))
    return fr
S=sim(); base=[0]
def cube(k,x,y,a,q,sc=1):
    c=k.c; c.save(); c.translate(x,y); c.rotate(a); n=N/2-1
    c.rectangle(-n,-n,2*n,2*n); c.set_source_rgba(.45+.25*q,.86+.1*q,.92+.06*q,.78); c.fill_preserve(); c.set_source_rgba(.05,.28,.38,.9); c.set_line_width(2.6); c.stroke()
    c.move_to(-n,-n); c.line_to(n,-n); c.line_to(n*.2,-n*.2); c.line_to(-n,n*.35); c.close_path(); c.set_source_rgba(1,1,1,.42+.3*q); c.fill(); c.restore()
def scene(k,t):
    c=k.c; c.set_source(rg(W/2,1000,1300,hx('2b3f8f'),hx('151a45'),hx('090b22'))); c.paint()
    st,P=S[min(len(S)-1,int(t*F))]; hit=.95
    shape(k,P_rr(70,1700,940,90,20),lg(0,1700,0,1790,hx('4b57a8'),hx('252c66')),lw=12)
    broke=sum(p[4] for p in P)
    shape(k,P_rr(X0-34,Y0-34,CW*N+68,CH*N+68,40),(0,0,0,0),out=hx('0a0c1f'),lw=44,sh=0); shape(k,P_rr(X0-34,Y0-34,CW*N+68,CH*N+68,40),(0,0,0,0),out=hx('6f7cc9'),lw=20,sh=0)
    if not broke:
        pth=P_rr(X0,Y0,CW*N,CH*N,16); shape(k,pth,lg(X0,Y0,X0+CW*N,Y0+CH*N,hx('bdf3ff',.62),hx('62c9e6',.5),hx('a6ecfb',.62)),out=None,sh=0)
        with clip(k,pth): shine(k,P_poly([(X0+80,Y0+900),(X0+480,Y0-40),(X0+620,Y0-40),(X0+220,Y0+900)]),.22)
    else:
        for p in P: cube(k,*p[:4])
    if st<hit+.02: z=1.9-.9*min(1,st/hit); shape(k,P_el(IM[0]+ (1-min(1,st/hit))*420,IM[1]-(1-min(1,st/hit))*300,62*z),rg(IM[0]+(1-min(1,st/hit))*420,IM[1]-(1-min(1,st/hit))*300,62*z,WHT,hx('aab2c8'),hx('3c4258'),fx=IM[0]+(1-min(1,st/hit))*420-20*z,fy=IM[1]-(1-min(1,st/hit))*300-24*z),lw=9)
    elif st<hit+.10: shine(k,P_el(*IM,260),.75*(1-(st-hit)/.1))
TT=[0]
def mk(i):
    def f(k,u,d): scene(k,OFF[i]+u)
    return f
OFF=[0,2.45,5.1]
make('s1_satisfying',[("Watch what happens to car glass.",mk(0),[(.1,'rise',.4),(.93,'thud',.9),(.95,'click',.9),(1.1,'air',.7),(1.4,'keys',.6)]),("It crumbles into hundreds of tiny cubes.",mk(1),[(.0,'keys',.7),(.6,'keys',.6),(1.2,'keys',.4)]),("Glass breaking like this is less likely to cut you.",mk(2),[(.1,'keys',.25),(.6,'ding',.4)])],bpm=96,root=165)
