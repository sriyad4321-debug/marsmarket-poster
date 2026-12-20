import numpy as np,cv2,struct,subprocess,sys,colorsys,math,json,soundfile as sf,scipy.signal as sg
from PIL import Image,ImageDraw,ImageFont
W,H,FPS,S,CX=1080,1920,30,16,540; TAG=sys.argv[1]; rg=np.random.default_rng(8)
PB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
def grad(a,b): k=np.linspace(0,1,H)[:,None,None]; return np.broadcast_to(np.array(a,float)*(1-k)+np.array(b,float)*k,(H,W,3)).copy()
def poly(im,p,c,e=None,w=5): q=np.array(p,np.int32); cv2.fillPoly(im,[q],c,cv2.LINE_AA); e and cv2.polylines(im,[q],True,e,w,cv2.LINE_AA)
lid=None; spin=0
if TAG=='canyon':
    r,SW,SP=8.0,640,[540,300]; title=('HOW MANY SOCCER BALLS','FILL THE GRAND CANYON?'); done='GRAND CANYON'; unit='trillion'; val=481; fin='480 TRILLION'; note='each ball here = hundreds of billions of real ones'; nxt='8.3 BILLION PEOPLE: 16 HOURS'; small='volume from the National Park Service'
    BG=grad((200,120,60),(120,190,250)).clip(0,255).astype('u1'); cv2.circle(BG,(850,330),62,(150,225,255),-1,cv2.LINE_AA)
    for _ in range(3): x=int(rg.integers(60,1000)); y=int(rg.integers(300,430)); [cv2.ellipse(BG,(x+d,y),(60,18),0,0,360,(235,225,215),-1,cv2.LINE_AA) for d in(-40,0,45)]
    L=[(20,520),(70,600),(130,612),(165,720),(235,734),(265,850),(330,866),(362,990),(420,1006),(448,1130),(490,1250)]; Rr=[(1060,520),(1015,590),(950,606),(918,716),(842,730),(812,856),(752,872),(716,986),(664,1004),(634,1130),(590,1250)]
    cup=L+Rr[::-1]; BASE=1300; rock=np.zeros((H,W,3),'u1'); cols=[(95,140,205),(70,105,190),(110,160,220),(60,85,165),(85,125,205),(50,75,150),(100,145,215),(62,90,160),(48,66,128)]
    for y in range(500,H):
        rock[y]=cols[int((y-500+7*math.sin(y*.05))/62)%9] if y<1330 else (40,52,96)
    for _ in range(900): x=int(rg.integers(0,W)); y=int(rg.integers(500,1330)); cv2.line(rock,(x,y),(x+int(rg.integers(10,60)),y),tuple(int(v*.82) for v in rock[y,x]),2)
    m=np.zeros((H,W),'u1'); cv2.fillPoly(m,[np.array([(0,520),(20,520)]+L[1:]+Rr[::-1][:-1]+[(1060,520),(W,520),(W,H),(0,H)],np.int32)],255); BG[m>0]=rock[m>0]
    cm=np.zeros((H,W),'u1'); cv2.fillPoly(cm,[np.array(cup,np.int32)],255); BG[cm>0]=(BG[cm>0]*.45+np.array([60,35,40])*.4).astype('u1'); cv2.line(BG,(492,1249),(588,1249),(230,170,70),9,cv2.LINE_AA)
    chan=[(20,0),(1060,0),(1060,525),(20,525)]; out=cup; closed=False; yC,yB=1425,1550
elif TAG=='pyramid':
    r,SW,SP=8.4,0,[510,330,540,300,570,330]; title=('HOW MANY SOCCER BALLS','FILL THE GREAT PYRAMID?'); done='GREAT PYRAMID'; unit='million'; val=300; fin='300 MILLION'; note='if it was totally hollow'; nxt='WHAT DO WE FILL NEXT?'; small='at its original size, if it was totally hollow'
    BG=grad((110,50,40),(90,170,250)).clip(0,255).astype('u1')
    for _ in range(70): cv2.circle(BG,(int(rg.integers(0,W)),int(rg.integers(230,700))),int(rg.integers(1,3)),(230,220,210),-1,cv2.LINE_AA)
    cv2.circle(BG,(190,420),55,(210,240,255),-1,cv2.LINE_AA); yy=np.arange(W); 
    for k,(y0,a,c) in enumerate([(1180,24,(90,140,200)),(1240,16,(80,125,190)),(1300,9,(70,112,175))]):
        pts=[(x,int(y0+a*math.sin(x*.006*(k+1)+k))) for x in range(0,W+1,20)]; poly(BG,pts+[(W,H),(0,H)],c)
    base,top,hw=1300,620,62; half=470; slope=(half-hw)/(base-top); out=[(CX-hw,top),(CX-half,base),(CX+half,base),(CX+hw,top)]; chan=[(CX-hw,0),(CX+hw,0),(CX+hw,top+4),(CX-hw,top+4)]
    cm=np.zeros((H,W),'u1'); cv2.fillPoly(cm,[np.array(out,np.int32)],255); BG[cm>0]=(BG[cm>0]*.35).astype('u1')
    for row,y in enumerate(range(top,base,40)):
        h_=hw+(y-top)*slope; cv2.line(BG,(int(CX-h_),y),(int(CX+h_),y),(70,90,120),2)
        for x in range(int(CX-h_)+(row%2)*30+10,int(CX+h_),60): y<base and cv2.line(BG,(x,y),(x,min(base,y+40)),(60,80,108),2)
    BG[cm==0]=BG[cm==0]; lid=[(CX-hw-6,top),(CX,top-int(hw/slope)-6),(CX+hw+6,top)]; lidc=(90,205,255); closed=True; yC,yB=1425,1550
else:
    r,SW=8.0,0; F=[318,462,606,750]; SP=sum([[x,300] for x in F],[]); title=('HOW MANY SOCCER BALLS','FIT IN THE TITANIC?'); done='THE TITANIC'; unit='million'; val=15.13; fin='15 MILLION'; note='poured down all four funnels'; nxt='WHAT DO WE FILL NEXT?'; small='from its official size, if it was totally empty'
    BG=grad((70,30,20),(150,95,60)).clip(0,255).astype('u1')
    for _ in range(90): cv2.circle(BG,(int(rg.integers(0,W)),int(rg.integers(230,800))),int(rg.integers(1,3)),(230,220,210),-1,cv2.LINE_AA)
    hull=[(40,842),(1046,826),(1014,960),(992,1120),(100,1120),(52,1010)]; deck=[(190,838),(205,760),(850,756),(880,832)]; fun=[[(x-27,560),(x-31,764),(x+31,764),(x+27,560)] for x in F]
    cm=np.zeros((H,W),'u1'); [cv2.fillPoly(cm,[np.array(p,np.int32)],255) for p in [hull,deck]+fun]; cm=cv2.morphologyEx(cm,cv2.MORPH_CLOSE,np.ones((7,7),'u1')); BG[cm>0]=(BG[cm>0]*.40).astype('u1')
    for p in fun: f=np.zeros_like(cm); cv2.fillPoly(f,[np.array(p,np.int32)],255); BG[(f>0)]=(BG[f>0]*.5+np.array([40,110,170])*.35).astype('u1'); 
    for y in (878,930,982,1034,1086): 
        for x in range(90,1000,26): cm[y,x]>0 and cv2.circle(BG,(x,y),4,(110,190,220),-1,cv2.LINE_AA)
    for x in (120,960): cv2.line(BG,(x,836),(x,520),(120,150,180),6,cv2.LINE_AA)
    cv2.line(BG,(120,524),(960,524),(140,140,150),2,cv2.LINE_AA)
    sea=BG.copy(); chan=[(F[0]-27,0),(F[0]+27,0),(F[0]+27,566),(F[0]-27,566)]; out=None; closed=False; yC,yB=1425,1550
if TAG!='titanic': c2=cm.copy(); cv2.fillPoly(c2,[np.array(chan,np.int32)],255)
else:
    c2=cm.copy(); [cv2.rectangle(c2,(x-27,0),(x+27,566),255,-1) for x in F]
lay=np.zeros((H,W,3),'u1'); cs,_=cv2.findContours(cm,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(lay,cs,-1,(250,245,235),7,cv2.LINE_AA)
if TAG=='canyon': lay[:530]=0
if TAG=='pyramid': lay[:top+6,CX-hw+3:CX+hw-3]=0
if TAG=='titanic':
    for x in F: lay[548:572,x-23:x+23]=0
gl=cv2.resize(cv2.GaussianBlur(cv2.resize(lay,None,fx=.25,fy=.25),(0,0),6),(W,H)); lay=cv2.add(lay,cv2.convertScaleAbs(gl,alpha=.6))
q=cv2.resize(c2,(540,960),interpolation=cv2.INTER_AREA); q=(q>127).astype('u1'); d=2*(cv2.distanceTransform(q,cv2.DIST_L2,5)-cv2.distanceTransform(1-q,cv2.DIST_L2,5)); d[0:3]=np.maximum(d[0:3],0); cv2.GaussianBlur(d.astype('f4'),(0,0),.8).tofile(TAG+'_f.bin')
area=(cm>0).sum(); G=dict(canyon=.815,pyramid=.885,titanic=.80)[TAG]; N=int(G*area/(math.pi*r*r)); FILL=17.6; SLAM=18.6; TOT=dict(canyon=28.2,pyramid=23.6,titanic=23.6)[TAG]
print(TAG,'balls',N,subprocess.check_output(['./pour',TAG+'_f.bin',TAG+'_p.bin',str(r),str(N),str(N/FILL),str(TOT),str(SW),str(len(SP)//2)]+[str(x) for x in SP],text=True).strip())
raw=open(TAG+'_p.bin','rb').read(); fr=[];o=0
while o<len(raw): n=struct.unpack_from('i',raw,o)[0]; fr.append(np.frombuffer(raw,'f4',n*4,o+4).reshape(n,4)); o+=4+16*n
ph=(1+5**.5)/2; V=np.array([(0,a,b*ph) for a in(-1,1) for b in(-1,1)]+[(a,b*ph,0) for a in(-1,1) for b in(-1,1)]+[(a*ph,0,b) for a in(-1,1) for b in(-1,1)]); V/=np.linalg.norm(V[0])
Q=16; big=160; yy,xx=np.mgrid[0:big,0:big]; u=(xx-79.5)/76; v=(yy-79.5)/76; rr=u*u+v*v; z=np.sqrt(np.clip(1-rr,0,1)); SPR=[]; D=int(round(2*r))+2
for k in range(Q):
    a=k/Q*2*math.pi; c,s=math.cos(a),math.sin(a); vv=V@(np.array([[c,-s,0],[s,c,0],[0,0,1]])@np.array([[1,0,0],[0,.878,-.479],[0,.479,.878]])).T; mm=np.max(u[...,None]*vv[:,0]+v[...,None]*vv[:,1]+z[...,None]*vv[:,2],-1); bl=mm>.958; sh=.76+.32*np.clip(-.45*u-.6*v+.66*z,0,1); al=np.clip((1-np.sqrt(rr))*70,0,1); f=lambda q:cv2.resize(q.astype('f4'),(D,D),interpolation=cv2.INTER_AREA); SPR.append((f(al),f(al*sh*(~bl)),f(al*.12*bl)))
COL=[np.array(colorsys.hsv_to_rgb(i/64,.40,1))[::-1]*255 for i in range(64)]; CH={}
def ball(im,x,y,a,h):
    k=(int(a/(2*math.pi)*Q)%Q,int(h*63)%64); q=CH.get(k)
    if q is None: al,w,b=SPR[k[0]]; q=CH[k]=((255-al*255).astype('u2')[...,None],(w[...,None]*COL[k[1]]+b[...,None]*255).clip(0,255).astype('u2'))
    X=int(round(x-D/2)); Y=int(round(y-D/2))
    if X<0 or Y<0 or X+D>W or Y+D>H: return
    q0=im[Y:Y+D,X:X+D]; q0[:]=np.minimum(255,q0*q[0]//255+q[1]).astype('u1')
C={}
def put(im,s,size,fill,y,scale=1,sw=9):
    k=(s,size,fill)
    if k not in C:
        f=ImageFont.truetype(PB,size); a0,b0,a1,b1=f.getbbox(s,stroke_width=sw); g=Image.new('RGBA',(a1-a0+8,b1-b0+8)); ImageDraw.Draw(g).text((4-a0,4-b0),s,font=f,fill=fill,stroke_width=sw,stroke_fill=(20,12,26)); len(C)>300 and C.clear(); C[k]=np.array(g)[...,[2,1,0,3]]
    a=C[k]
    if a.shape[1]*scale>W-16: scale=(W-16)/a.shape[1]
    if scale!=1: a=cv2.resize(a,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA)
    h,w=a.shape[:2]; x=(W-w)//2; y=int(y-h/2); q=im[y:y+h,x:x+w]; al=a[...,3:].astype('u2'); q[:]=((q*(255-al)+a[...,:3]*al)//255).astype('u1')
conf=[(rg.uniform(-480,480),rg.uniform(-1200,-350),int(rg.integers(0,64)),rg.uniform(0,6)) for _ in range(140)]; cy0=dict(canyon=520,pyramid=600,titanic=760)[TAG]
def frame(i):
    t=i/FPS; im=BG.copy(); b=fr[i]
    for x,y,a,h in b: ball(im,x,y,a,(.02+h*.93)%1)
    im=cv2.add(im,lay); full=t>=SLAM; e=t-SLAM
    if TAG=='titanic':   # the sea, in front
        pts=[(x,1010+7*math.sin(x*.016+t*2.1)+4*math.sin(x*.041-t*1.6)) for x in range(0,W+1,12)]; o=im.copy(); cv2.fillPoly(o,[np.array([(int(a*S),int(b_*S)) for a,b_ in pts]+[(W*S,H*S),(0,H*S)],np.int32)],(120,70,20),cv2.LINE_AA,4); al=np.where(cm>0,.22,.80)[...,None]; im[990:]=(im[990:]*(1-al[990:])+o[990:]*al[990:]).astype('u1'); cv2.polylines(im,[np.array([(int(a*S),int(b_*S)) for a,b_ in pts],np.int32)],False,(235,205,170),4,cv2.LINE_AA,4)
    if lid:
        k=min(1,max(0,(t-SLAM+.3)/.3))**2; dy=(-70+7*math.sin(t*2.2))*(1-k); dx=235*(1-k); th=.35*(1-k); c,s=math.cos(th),math.sin(th); L_=[((CX+dx+(a-CX)*c-(b_-top)*s)*S,(top+dy+(a-CX)*s+(b_-top)*c)*S) for a,b_ in lid]; q=np.array(L_,np.int32); cv2.fillPoly(im,[q],lidc,cv2.LINE_AA,4); cv2.polylines(im,[q],True,(250,245,235),6,cv2.LINE_AA,4)
    if not full: put(im,title[0],70,(255,255,255),112); put(im,title[1],70,(255,255,255),196)
    else: put(im,done,92,(255,255,255),145)
    cur=len(b)/N*val
    if full: put(im,fin,150,(255,214,64),yC,1+.08*math.sin(min(1,e/.35)*math.pi))
    else: put(im,(f'{cur:.1f} ' if val<100 else f'{int(cur)} ')+unit,104,(255,214,64),yC)
    if t<6: put(im,'COMMENT YOUR GUESS',66,(120,235,255),yB,1+.03*math.sin(t*7))
    elif t<13.5: put(im,note,42,(240,240,240),yB,sw=8)
    elif not full: put(im,'LAST CHANCE TO GUESS',66,(255,140,130),yB,1+.03*math.sin(t*10))
    elif e<2.5: put(im,small,42,(240,240,240),yB,sw=8)
    else: put(im,nxt,64,(120,235,255),yB)
    if full:
        for x,v_,h,w in conf:
            X=CX+x*(.25+e); Y=cy0+v_*e+850*e*e
            if 0<X<W and 0<Y<H: q=w+e*7; cv2.line(im,(int(X-9*math.cos(q)),int(Y-9*math.sin(q))),(int(X+9*math.cos(q)),int(Y+9*math.sin(q))),tuple(map(float,COL[h])),9,cv2.LINE_AA)
        if e<.5: j=rg.normal(0,13*math.exp(-e*8),2); im=cv2.warpAffine(im,np.float32([[1,0,j[0]],[0,1,j[1]]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return im
if len(sys.argv)>2: cv2.imwrite(TAG+'_s.png',np.hstack([cv2.resize(frame(int(float(a)*FPS)),(285,507),interpolation=cv2.INTER_AREA) for a in sys.argv[2:]])); sys.exit()
sr=44100; n=int(sr*len(fr)/FPS); M=np.zeros(n+sr*4); tt=np.arange(int(sr*.32))/sr; pent=dict(canyon=[0,2,4,7,9],pyramid=[0,1,4,5,7],titanic=[0,2,3,7,8])[TAG]; root=dict(canyon=196,pyramid=208,titanic=185)[TAG]
def add(t,x,g=1): k=int(t*sr); M[k:k+len(x)]+=x[:max(0,len(M)-k)]*g
for k in range(int(FILL*12)):
    t=.35+k/12+rg.uniform(-.015,.015); a=t/18; s=int(a*13)+int(rg.integers(0,4)); f=root*2**((12*(s//5)+pent[s%5])/12); add(t,np.exp(-tt*17)*(np.sin(2*np.pi*f*tt)+.35*np.sin(2*np.pi*f*3*tt)*np.exp(-tt*32)),.13)
w=rg.normal(0,1,n); ts=np.arange(n)/sr; M[:n]+=np.convolve(w,np.ones(9)/9,'same')*.08*np.clip(ts*4,0,1)*(ts<FILL+.6)
if TAG!='pyramid': b1,a1=sg.butter(2,(500 if TAG=='titanic' else 800)/(sr/2)); M[:n]+=sg.lfilter(b1,a1,w)*(.16+.12*np.sin(2*np.pi*.17*ts))
for b in range(int(SLAM/.5)): q=np.arange(int(sr*.22))/sr; add(b*.5,np.sin(2*np.pi*(52*q+1.4*(1-np.exp(-q*40))))*np.exp(-q*16),.32)
q=np.arange(int(sr*.3))/sr; add(SLAM-.3,rg.normal(0,1,len(q))*(q/.3)**2,.22); q=np.arange(int(sr*1.6))/sr; add(SLAM,np.sin(2*np.pi*(40*q+7*(1-np.exp(-q*10))))*np.exp(-q*3.4)+rg.normal(0,1,len(q))*np.exp(-q*14)*.5,.9)
for k,s in enumerate([0,4,7,12,16]): q=np.arange(int(sr*.9))/sr; add(SLAM+.1+k*.07,np.sin(2*np.pi*523*2**(s/12)*q)*np.exp(-q*4),.15)
VT=[.05,3.35,9.35,18.95,21.75]; Y=np.zeros(len(M))
for i,t in enumerate(VT): x,s0=sf.read(f'{TAG}_{i}.wav'); x=sg.resample_poly(x,sr,s0) if s0!=sr else x; k=int(t*sr); Y[k:k+len(x)]+=x
dk=1-.62*np.clip(np.convolve(np.abs(Y),np.ones(3000)/3000,'same')*14,0,1); o=np.tanh(1.25*(Y*1.3+M*dk*.8))[:n]; sf.write(TAG+'_mix.wav',o/np.abs(o).max()*.89,sr)
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',TAG+'_mix.wav','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',TAG+'.mp4'],stdin=subprocess.PIPE)
for i in range(len(fr)): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait()
