# one cup match: python3 match.py stadium|building MATCHNO [times...]   (no times = full video)
import sys,math,struct,subprocess,colorsys,json,os; sys.path.insert(0,'/home/claude/fac')
import numpy as np,cv2,soundfile as sf,scipy.signal as sg
from PIL import Image,ImageDraw,ImageFont
import bracket; from cups import *
CN,NO=sys.argv[1],int(sys.argv[2]); ARG=sys.argv[3:]; TAG=f'{CN}{NO+1:02d}'; os.makedirs('w',exist_ok=True)
c=CUP[CN]; RR=rounds(c); OO=order(c); r_,i_=OO[NO]; a_,b_,win=RR[r_][i_]; los=b_ if win==a_ else a_; nr=RN[len(RR[r_])]; val=c['val']; T=c['T']; STA=CN=='stadium'
nxt=None
if NO+1<len(OO): q=RR[OO[NO+1][0]][OO[NO+1][1]]; nxt=q[:2]
W,H,FPS,CX=1080,1920,30,540; PB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'; rg=np.random.default_rng(NO+3); R=11.6 if STA else 9.6
FILL=14.6; BIGV=val(win); rate=0
# ---------- shapes ----------
SH=[]  # dicts: poly, chan, spouts, kind...
def grow(k,y0,y1):   # y0 top limit, y1 floor of the slot
    v=val(k); s=dict(k=k,name=T[k][0],v=v,open=True,base=y1)
    if STA:
        q=math.sqrt(v/90000); F,P,HT=230*q,470*q,340*q; s.update(F=F,P=P,HT=HT,poly=[(CX-P,y1-HT),(CX-F,y1),(CX+F,y1),(CX+P,y1-HT)],mouth=P-2,sw=P*1.25); s['N']=int(round(478*v/90000)); return s
    A=150000*v/BIGV*{'vab':1.08,'pal':1.13,'nes':1.04,'col':1.04}.get(k,1); s['sw']=0
    if k=='vab': h=math.sqrt(A/1.36); w=1.36*h; s['poly']=[(CX-w/2,y1-h),(CX-w/2,y1),(CX+w/2,y1),(CX+w/2,y1-h)]; m=52
    elif k=='pyr': h=math.sqrt(A*2/1.57); w=1.57*h; m=50; t=h*(1-2*m/w); s['poly']=[(CX-m,y1-t),(CX-w/2,y1),(CX+w/2,y1),(CX+m,y1-t)]; s['cap']=(y1-t,y1-h)
    elif k=='emp':
        u=[(.50,0),(.50,.11),(.40,.11),(.40,.27),(.31,.27),(.31,.86),(.21,.86),(.21,1)]; ar=2*sum((u[i][0])*(u[i+1][1]-u[i][1]) for i in range(0,8,2)); asp=.50; h=math.sqrt(A/(ar*asp)); w=asp*h
        L=[(CX-x*w,y1-y*h) for x,y in u]; s['poly']=L[::-1]+[(2*CX-x,y) for x,y in L]; m=.21*w
    elif k in('nes','col'): asp=2.6 if k=='nes' else 2.9; h=math.sqrt(A/(asp*.74)); P=asp*h/2; F=P*.48; s.update(P=P,F=F,HT=h,poly=[(CX-P,y1-h),(CX-F,y1),(CX+F,y1),(CX+P,y1-h)],sw=P*1.25); m=P-2
    elif k=='tok': asp=2.5; h=math.sqrt(A/(asp*.80)); w=asp*h; m=50; top=[(CX+w/2*math.cos(t),y1-h*.45-h*.55*math.sin(t)) for t in np.linspace(0,math.pi,40)]; top=[p for p in top if abs(p[0]-CX)>=m]; rt=[p for p in top if p[0]>CX]; lf=[p for p in top if p[0]<CX]; s['poly']=lf+[(CX-w/2*.94,y1),(CX+w/2*.94,y1)]+rt
    elif k=='pal': u=[(.5,0),(.5,.36),(.40,.36),(.40,.68),(.27,.68),(.27,1)]; ar=2*(.5*.36+.4*.32+.27*.32); asp=2.35; h=math.sqrt(A/(ar*asp)); w=asp*h; L=[(CX-x*w,y1-y*h) for x,y in u]; s['poly']=L[::-1]+[(2*CX-x,y) for x,y in L]; m=52
    elif k=='pen':
        Rr=math.sqrt(A/2.378); P5=[(CX+Rr*math.cos(math.radians(90+72*j)),y1-Rr*.809-Rr*math.sin(math.radians(90+72*j))) for j in range(5)]; m=50; dy=m*math.tan(math.radians(36)); ap=P5[0]; s['poly']=[(CX-m,ap[1]+dy),P5[1],P5[2],P5[3],P5[4],(CX+m,ap[1]+dy)]; s['R']=Rr; s['c']=(CX,y1-Rr*.809)
    s['mouth']=m; G={'pyr':.845,'emp':.79,'nes':.86,'col':.85,'tok':.81,'pal':.83,'pen':.83,'vab':.85}[k]; s['N']=int(round(150000*.83/(math.pi*R*R)*v/BIGV)); return s
SH=[grow(a_,300,742 if not STA else 775),grow(b_,900,1385 if not STA else 1400)]
rate=max(s['N'] for s in SH)/FILL; BG1=[((70,30,20),(40,20,60)),((30,60,20),(30,30,60)),((80,40,30),(60,30,20)),((70,20,60),(30,25,60))][NO%4]
for s in SH: s['t']=s['N']/rate+.42; s['top']=min(p[1] for p in s['poly'])
bigS=[s for s in SH if s['k']==win][0]; smS=[s for s in SH if s['k']==los][0]; gap=bigS['t']-smS['t']; MAIN=bigS['t']+3.3
def sim(s,j):
    f=f'w/{TAG}_{j}'; m=np.zeros((H,W),'u1'); cv2.fillPoly(m,[np.array(s['poly'],np.int32)],255); mo=s['mouth']; sy=s['top']-112 if j==0 or s['top']>1000 else s['top']-72; cv2.rectangle(m,(int(CX-mo),int(sy-60)),(int(CX+mo),int(s['top']+6)),255,-1); s['mask']=cv2.fillPoly(np.zeros((H,W),'u1'),[np.array(s['poly'],np.int32)],255)
    q=(cv2.resize(m,(540,960),interpolation=cv2.INTER_AREA)>127).astype('u1'); d=2*(cv2.distanceTransform(q,cv2.DIST_L2,5)-cv2.distanceTransform(1-q,cv2.DIST_L2,5)); cv2.GaussianBlur(d.astype('f4'),(0,0),.8).tofile(f+'.fld')
    sp=[(CX,sy)] if s['sw'] else [(CX-26,sy+8),(CX,sy),(CX+26,sy+8)]
    if not os.path.exists(f+'.bin') or 'sim' in os.environ: print(TAG,s['k'],s['N'],subprocess.check_output(['./pour',f+'.fld',f+'.bin',str(R),str(s['N']),str(rate),str(MAIN+.2),str(s['sw']),str(len(sp))]+[str(v) for p in sp for v in p],text=True).strip(),'rim %d'%s['top'])
    raw=open(f+'.bin','rb').read(); fr=[];o=0
    while o<len(raw): n=struct.unpack_from('i',raw,o)[0]; fr.append(np.frombuffer(raw,'f4',n*4,o+4).reshape(n,4)); o+=4+16*n
    s['f']=fr; s['sy']=sy
for j,s in enumerate(SH): sim(s,j)
# ---------- ball sprites ----------
ph=(1+5**.5)/2; V=np.array([(0,a,b*ph) for a in(-1,1) for b in(-1,1)]+[(a,b*ph,0) for a in(-1,1) for b in(-1,1)]+[(a*ph,0,b) for a in(-1,1) for b in(-1,1)]); V/=np.linalg.norm(V[0])
Q=24; big=160; yy,xx=np.mgrid[0:big,0:big]; u=(xx-79.5)/76; v=(yy-79.5)/76; rr=u*u+v*v; z=np.sqrt(np.clip(1-rr,0,1)); SPR=[]; D=int(round(2*R))+2
for k in range(Q):
    a=k/Q*2*math.pi; co,si=math.cos(a),math.sin(a); vv=V@(np.array([[co,-si,0],[si,co,0],[0,0,1]])@np.array([[1,0,0],[0,.878,-.479],[0,.479,.878]])).T; m=np.max(u[...,None]*vv[:,0]+v[...,None]*vv[:,1]+z[...,None]*vv[:,2],-1); bl=m>.956; sh=.75+.33*np.clip(-.45*u-.6*v+.66*z,0,1); al=np.clip((1-np.sqrt(rr))*70,0,1); f=lambda q:cv2.resize(q.astype('f4'),(D,D),interpolation=cv2.INTER_AREA); SPR.append((f(al),f(al*sh*(~bl)),f(al*.12*bl)))
COL=[np.array(colorsys.hsv_to_rgb(i/64,.36,1))[::-1]*255 for i in range(64)]; CH={}
def ball(im,x,y,a,h):
    k=(int(a/(2*math.pi)*Q)%Q,int(h*63)%64); q=CH.get(k)
    if q is None: al,w,b=SPR[k[0]]; q=CH[k]=((255-al*255).astype('u2')[...,None],(w[...,None]*COL[k[1]]+b[...,None]*255).clip(0,255).astype('u2'))
    X=int(round(x-D/2)); Y=int(round(y-D/2))
    if X<0 or Y<0 or X+D>W or Y+D>H: return
    p=im[Y:Y+D,X:X+D]; p[:]=np.minimum(255,p*q[0]//255+q[1]).astype('u1')
# ---------- background ----------
k=np.linspace(0,1,H)[:,None,None]; BG=np.broadcast_to(np.array(BG1[0],float)*(1-k)+np.array(BG1[1],float)*k,(H,W,3)).copy(); gx,gy=np.meshgrid(np.arange(W),np.arange(H))
for s in SH: BG+=np.exp(-(((gx-CX)/560)**2+((gy-s['base']+170)/330)**2))[...,None]*np.array([70,60,45])
BG=BG.clip(0,255).astype('u1'); lay=np.zeros_like(BG); DIV=860 if STA else 846; cv2.line(BG,(60,DIV),(W-60,DIV),(150,130,110),3,cv2.LINE_AA)
def P_(p): return np.array([[int(x*16),int(y*16)] for x,y in p],np.int32)
def stand(s,kind):
    F,P,HT,y=s['F'],s['P'],s['HT'],s['base']-s['HT']
    for sd in(-1,1):
        o=np.array([(CX+sd*P,y),(CX+sd*(P+36),y-14),(CX+sd*(P+36),y+HT+16),(CX+sd*F,y+HT+16),(CX+sd*F,y+HT)],np.int32); cv2.fillPoly(BG,[o],{'crowd':(86,66,58),'nest':(70,72,80),'arch':(120,160,190)}[kind],cv2.LINE_AA); x0,x1=sorted((CX+sd*F,CX+sd*(P+36)))
        if kind=='crowd':
            cc=T[s['k']][4]
            for r in range(1,12):
                for q in range(1,30):
                    px=F+(P+36-F)*q/30; py=y+HT*r/12; e=F+(P-F)*(1-(py-y)/HT)
                    if px>e+12 and px<P+28: cv2.circle(BG,(int(CX+sd*px),int(py)),5,cc[0] if (r*7+q*3)%3 else cc[1],-1,cv2.LINE_AA)
            continue
        mk=np.zeros((H,W),'u1'); cv2.fillPoly(mk,[o],255); L=BG.copy()
        if kind=='nest':
            for _ in range(46): cv2.line(L,(int(rg.uniform(x0-60,x1+60)),int(y-20)),(int(rg.uniform(x0-60,x1+60)),int(y+HT+20)),(215,215,225),int(rg.integers(3,8)),cv2.LINE_AA)
        else:
            for r in range(3):
                for X in range(int(x0)+14,int(x1),34): q=int(y+12+r*(HT/3.1)); cv2.ellipse(L,(X,q+16),(11,12),0,180,360,(50,70,90),-1,cv2.LINE_AA); cv2.rectangle(L,(X-11,q+16),(X+11,q+int(HT/3.1)-10),(50,70,90),-1)
        BG[mk>0]=L[mk>0]; cv2.polylines(BG,[o],True,(235,235,240),4,cv2.LINE_AA)
for s in SH:
    k=s['k']; m=s['mask']>0; y1=s['base']
    if STA or k in('nes','col'): BG[m]=(BG[m]*.42).astype('u1'); stand(s,'crowd' if STA else 'nest' if k=='nes' else 'arch')
    else:
        BG[m]=(BG[m]*.30+np.array([20,18,16])).astype('u1'); L=BG.copy(); x0,x1=int(min(p[0] for p in s['poly'])),int(max(p[0] for p in s['poly'])); tp=int(s['top'])
        if k in('emp','pal'):
            for X in range(x0+9,x1,22 if k=='emp' else 30): [cv2.rectangle(L,(X,Y),(X+8,Y+(13 if k=='emp' else 18)),(95,170,205),-1) for Y in range(tp+12,y1-10,26 if k=='emp' else 36)]
        elif k=='vab':
            for X in (.3,.7): cv2.rectangle(L,(int(x0+(x1-x0)*X-42),tp+50),(int(x0+(x1-x0)*X+42),y1),(95,90,85),-1); [cv2.line(L,(int(x0+(x1-x0)*X-42),Y),(int(x0+(x1-x0)*X+42),Y),(55,50,48),3) for Y in range(tp+80,y1,32)]
        elif k=='pyr':
            for j,Y in enumerate(range(tp,y1,34)): cv2.line(L,(x0,Y),(x1,Y),(75,110,145),2); [cv2.line(L,(X+(j%2)*26,Y),(X+(j%2)*26,Y+34),(65,95,125),2) for X in range(x0,x1,52)]
        elif k=='pen':
            for q in (.82,.64,.46,.30): cv2.polylines(L,[np.array([(s['c'][0]+s['R']*q*math.cos(math.radians(90+72*j)),s['c'][1]-s['R']*q*math.sin(math.radians(90+72*j))) for j in range(5)],np.int32)],True,(125,135,150),5,cv2.LINE_AA)
        elif k=='tok':
            for X in range(x0,x1,44): cv2.line(L,(X,tp-10),(int(CX+(X-CX)*.9),y1),(140,135,130),2,cv2.LINE_AA)
        BG[m]=L[m]
    if STA or k in('nes',): cv2.rectangle(BG,(int(CX-s['F']),y1),(int(CX+s['F']),y1+16),(70,170,60),-1)
    p=np.array(s['poly'],np.int32); cv2.polylines(lay,[p],False,(255,245,235),8,cv2.LINE_AA)
    if k=='wem': 
        AY=s['top']; A_=1; pt=[(CX-500+1000*i/60,AY-(205)*math.sin(math.pi*i/60)) for i in range(61)]; p2=[(x,y+16) for x,y in pt]; cv2.polylines(BG,[P_(pt)],False,(250,250,250),6,cv2.LINE_AA,4); cv2.polylines(BG,[P_(p2)],False,(225,225,230),5,cv2.LINE_AA,4)
        for i in range(60): cv2.line(BG,[int(v*16) for v in pt[i]],[int(v*16) for v in (p2[i+1] if i%2 else p2[i])],(215,215,220),2,cv2.LINE_AA,4)
    if k=='emp': cv2.line(BG,(CX+int(s['mouth'])-6,tp),(CX+int(s['mouth'])-6,tp),(0,0,0),1)
gl=cv2.resize(cv2.GaussianBlur(cv2.resize(lay,None,fx=.25,fy=.25),(0,0),6),(W,H)); lay=cv2.add(lay,cv2.convertScaleAbs(gl,alpha=.7))
C_={}
def put(im,t,size,fill,y,scale=1,sw=9,x=None,mw=W-110):
    k=(t,size,fill)
    if k not in C_:
        f=ImageFont.truetype(PB,size)
        while f.getlength(t)>mw and size>20: size-=2; f=ImageFont.truetype(PB,size)
        x0,y0,x1,yb=f.getbbox(t,stroke_width=sw); g=Image.new('RGBA',(int(x1-x0+8),int(yb-y0+8))); ImageDraw.Draw(g).text((4-x0,4-y0),t,font=f,fill=fill,stroke_width=sw,stroke_fill=(16,12,24)); len(C_)>400 and C_.clear(); C_[k]=np.array(g)[...,[2,1,0,3]]
    a=C_[k]; a=a if scale==1 else cv2.resize(a,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA); h,w=a.shape[:2]; X=int((CX if x is None else x)-w/2); X=max(4,min(W-w-4,X)); Y=int(y-h/2); q=im[Y:Y+h,X:X+w]; al=a[:q.shape[0],:q.shape[1],3:].astype('u2'); q[:]=((q*(255-al)+a[:q.shape[0],:q.shape[1],:3]*al)//255).astype('u1')
def cnt(v): return f'{round(v):,}' if STA else f'{round(v)} million'
conf=[(rg.uniform(-480,480),rg.uniform(-900,-250),int(rg.integers(0,64)),rg.uniform(0,6)) for _ in range(120)]
def frame(i):
    t=i/FPS; im=BG.copy(); i=min(i,len(SH[0]['f'])-1)
    for j,s in enumerate(SH):
        for x,y,a,h in s['f'][i]: ball(im,x,y,a,(h*.9+.5*j)%1)
    im=cv2.add(im,lay)
    for s in SH:
        full=t>=s['t']; e=t-s['t']; n=len(s['f'][i]); yl=s['base']+50; k=s['k']; sy=int(s['sy'])
        if t<s['t']-.3: cv2.rectangle(im,(CX-66,sy-30),(CX+66,sy+6),(60,190,250),-1,cv2.LINE_AA); cv2.rectangle(im,(CX-84,sy+2),(CX+84,sy+18),(40,150,225),-1,cv2.LINE_AA)
        u=min(1,max(0,(t-s['t']+.3)/.3))**2
        if u and STA and T[k][5]:
            P=s['P']+36; y=s['top']-14
            for sd in(-1,1):
                off=(1-u)*760; p=[(CX+sd*off,y-58)]+[(CX+sd*(P*i/12+off),y-58*math.cos(math.pi/2*i/12)-6) for i in range(13)]+[(CX+sd*(P+off),y+12),(CX+sd*off,y+12)]; cv2.fillPoly(im,[P_(p)],(190,160,140),cv2.LINE_AA,4); cv2.polylines(im,[P_(p)],True,(255,245,235),6,cv2.LINE_AA,4)
        if u and 'cap' in s: ty,ay=s['cap']; dy=-(1-u)*200; p=[(CX-s['mouth']-5,ty+dy),(CX,ay-4+dy),(CX+s['mouth']+5,ty+dy)]; cv2.fillPoly(im,[P_(p)],(90,205,255),cv2.LINE_AA,4); cv2.polylines(im,[P_(p)],True,(250,245,235),6,cv2.LINE_AA,4)
        if u and k=='emp': X=CX; cv2.line(im,(X,int(s['top'])),(X,int(s['top']-85*u)),(240,235,230),9,cv2.LINE_AA)
        pp=1+.10*math.sin(min(1,max(0,e)/.35)*math.pi); put(im,s['name'],52,(255,255,255),yl,x=CX-245,mw=480)
        put(im,cnt(s['v']) if full else cnt(n/s['N']*s['v']),64 if full else 56,(255,214,64),yl,pp if full else 1,x=CX+275)
        if full:
            put(im,'FULL!',110,(120,255,140),s['base']-(s['base']-s['top'])*.5,pp*(1 if e>.12 else .6+e*3.3))
            if e<2.2:
                for x,v_,h,w in conf:
                    X=CX+x*(.3+e*.8); Y=s['top']-30+v_*e+800*e*e
                    if 0<X<W and 0<Y<H: q=w+e*7; cv2.line(im,(int(X-9*math.cos(q)),int(Y-9*math.sin(q))),(int(X+9*math.cos(q)),int(Y+9*math.sin(q))),tuple(map(float,COL[h])),9,cv2.LINE_AA)
    st,bt=smS['t'],bigS['t']
    if t<st or gap<1.2 and t<bt: put(im,'WHICH HOLDS MORE?' if t>2.6 else nr+' OF THE CUP' if nr!='THE FINAL' else 'THE FINAL!',84,(255,255,255),96)
    elif t<bt: put(im,f"{smS['name']} IS FULL!",80,(255,190,110),96,1+.03*math.sin(t*9))
    else: put(im,f"{bigS['name']} WINS!",88,(120,255,140),96,1+.04*math.sin(t*9))
    yb=1560
    if t<min(6,st): put(im,'COMMENT YOUR PICK',66,(120,235,255),yb,1+.03*math.sin(t*7))
    elif t<9.5: put(im,'one soccer ball for every seat' if STA else 'same speed for both, if both were empty',44,(235,235,240),yb,sw=7)
    elif t<st: put(im,'LAST CHANCE TO PICK',66,(255,140,130),yb,1+.03*math.sin(t*10))
    elif t<bt: put(im,'this one still has room...',48,(235,235,240),yb,sw=7)
    else: put(im,'Camp Nou today, while it is being rebuilt' if 'cam' in(a_,b_) else 'normal game-day seats' if STA else 'sizes as published, if totally empty',44,(235,235,240),yb,sw=7)
    for s in SH:
        e=t-s['t']
        if 0<=e<.4: j=np.random.default_rng(i).normal(0,11*math.exp(-e*8),2); im=cv2.warpAffine(im,np.float32([[1,0,j[0]],[0,1,j[1]]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return im
OUT_=9.2 if NO in(0,3) and not STA else 8.3 if not STA or NO in(1,2) else 7.0
NEXTR=RN.get(len(RR[r_])//2,None); GO=f"{bigS['name']} GOES THROUGH!" if NEXTR else f"{bigS['name']} IS THE CHAMPION!"
OUT=OUT_; NF=int((MAIN+OUT)*FPS); _b0=None
def outro(e):
    global _b0
    p=min(1,max(0,(e-.35)/1.9)); k=1 if p>=1 else p
    if p>=1 and _b0 is not None: im=_b0.copy()
    else:
        im=bracket.draw(c,NO+1,k if k<1 else 1,title=GO,sub=('into the '+NEXTR.lower()) if NEXTR else c['title'].title())
        if p>=1: _b0=im.copy()
    if 2.25<e<4.4:
        for x,v_,h,w in conf:
            f=e-2.25; X=CX+x*(.3+f*.8); Y=420+v_*f+800*f*f
            if 0<X<W and 0<Y<H: q=w+f*7; cv2.line(im,(int(X-9*math.cos(q)),int(Y-9*math.sin(q))),(int(X+9*math.cos(q)),int(Y+9*math.sin(q))),tuple(map(float,COL[h])),9,cv2.LINE_AA)
    if e>3.2 and nxt: put(im,'NEXT MATCH',40,(120,235,255),1800,sw=6); put(im,f'{T[nxt[0]][0]}  v  {T[nxt[1]][0]}',56,(255,255,255),1858,sw=8)
    return im
def full(i):
    t=i/FPS
    if t<MAIN: return frame(i)
    e=t-MAIN; im=outro(e)
    if e<.3: q=e/.3; a=frame(int(MAIN*FPS)); im=cv2.addWeighted(a,1-q,im,q,0)
    return im
if ARG: cv2.imwrite(f'w/{TAG}_s.png',np.hstack([cv2.resize(full(int(float(a)*FPS)),(360,640),interpolation=cv2.INTER_AREA) for a in ARG])); print(TAG,'small full %.1f big full %.1f total %.1f'%(smS['t'],bigS['t'],NF/FPS)); sys.exit()
# ---------- voice ----------
sn=lambda k:T[k][3]; cap=lambda s:s[0].upper()+s[1:]
def say_n(v):
    if STA and v%1000==500: return f'{v//1000} and a half thousand seats'
    if STA: q=round(v/1000) if v%1000 else v//1000; return f'About {q} thousand seats' if v%1000 else f'{q} thousand seats'
    return f'About {round(v)} million soccer balls'
q0=f'{cap(sn(a_))}, or {sn(b_)}? Which one holds more?'; LN=[(.05,q0),(4.6,'Comment your pick now!'),(6.9,'We pour in one soccer ball for every seat.' if STA else 'Both get the same number of soccer balls.')]
if gap>=1.2: LN.append((smS['t']+.1,f'{cap(sn(los))} is full!'+(f' {say_n(smS["v"])}.' if gap>3.9 else '')))
LN.append((bigS['t']+.1,f'{cap(sn(win))} wins! {say_n(bigS["v"])}!'))
LN.append((MAIN+.35,f'{cap(sn(win))} goes through to the {NEXTR.lower().replace("-"," ")}!' if NEXTR and NEXTR!='THE FINAL' else f'{cap(sn(win))} goes through to the final!' if NEXTR else f'{cap(sn(win))} is the champion!'))
if nxt: LN.append((MAIN+3.5,f'Next match: {sn(nxt[0])}, against {sn(nxt[1])}!'))
import voices; cwd=os.getcwd(); os.chdir('/home/claude/fac'); VO=[v for v in json.load(open('voices.json')) if v['id']=='trailer'][0]; import fcntl; LK=open('/tmp/vox.lock','w'); fcntl.flock(LK,fcntl.LOCK_EX); WV=[voices.say(VO,x) for _,x in LN]; LK.close(); os.chdir(cwd)
sr=44100; DUR=NF/FPS; n=int(sr*DUR); M=np.zeros(n+sr*4)
def add(t,x,g=1): k=int(t*sr); M[k:k+len(x)]+=x[:max(0,len(M)-k)]*g
tt=np.arange(int(sr*.3))/sr; pent=[0,2,4,7,9]
for kk in range(int(FILL*11)): t=.4+kk/11+rg.uniform(-.02,.02); a=t/15; q=int(a*11)+int(rg.integers(0,4)); f=196*2**((12*(q//5)+pent[q%5])/12); add(t,np.exp(-tt*20)*(np.sin(2*np.pi*f*tt)+.4*np.sin(2*np.pi*f*2*tt)*np.exp(-tt*35)),.12)
w=rg.normal(0,1,n); b1,a1=sg.butter(2,[300/(sr/2),1600/(sr/2)],'band'); crowd=sg.lfilter(b1,a1,w); ts=np.arange(n)/sr; env=.10+.05*np.sin(2*np.pi*.23*ts)+.10*np.clip(ts/15,0,1); HIT=[s['t'] for s in SH]
for x in HIT+[MAIN+2.2]: env+=.5*np.where(ts>=x,np.exp(-(ts-x)*.95),0)
M[:n]+=crowd*env*.9
for b in range(int((DUR-.5)/.46)):
    q=np.arange(int(sr*.2))/sr; add(b*.46,np.sin(2*np.pi*(54*q+1.4*(1-np.exp(-q*40))))*np.exp(-q*17),.34)
    if b%2: q=np.arange(int(sr*.09))/sr; add(b*.46,rg.normal(0,1,len(q))*np.exp(-q*55),.10)
for x in HIT+[MAIN+2.2]: q=np.arange(int(sr*1.3))/sr; add(x,np.sin(2*np.pi*(42*q+7*(1-np.exp(-q*10))))*np.exp(-q*3.6)+rg.normal(0,1,len(q))*np.exp(-q*15)*.45,.85 if x in HIT else .5)
for k,x in enumerate([0,4,7,12]): q=np.arange(int(sr*.7))/sr; add(MAIN+.4+k*.45,np.sin(2*np.pi*392*2**(x/12)*q)*np.exp(-q*5),.16)
Y=np.zeros(len(M)); end=0
for (t,x),wv in zip(LN,WV):
    wv=sg.resample_poly(wv,sr,voices.SR) if voices.SR!=sr else wv; t=max(t,end+.08); k=int(t*sr); Y[k:k+len(wv)]+=wv; end=t+len(wv)/sr; print('  %.2f-%.2f %s'%(t,end,x))
print(TAG,'total %.1f'%DUR,'LATE' if end>DUR-.1 else 'ok')
d=1-.62*np.clip(np.convolve(np.abs(Y),np.ones(3000)/3000,'same')*14,0,1); o=np.tanh(1.25*(Y*1.3+M*d*.8))[:n]; sf.write(f'w/{TAG}.wav',o/np.abs(o).max()*.89,sr)
fn=f'{TAG}_{a_}_{b_}.mp4'; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',f'w/{TAG}.wav','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','w/tmp_'+fn],stdin=subprocess.PIPE)
for i in range(NF): p.stdin.write(full(i).tobytes())
p.stdin.close(); p.wait()==0 and os.replace('w/tmp_'+fn,fn); print(fn)
