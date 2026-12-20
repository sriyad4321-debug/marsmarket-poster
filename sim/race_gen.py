import numpy as np,cv2,struct,subprocess,sys,colorsys,math,soundfile as sf,scipy.signal as sg
from PIL import Image,ImageDraw,ImageFont
C_=__import__('json').load(open('races.json'))[sys.argv[1]]; TAG=sys.argv[1]; sys.argv=sys.argv[:1]+sys.argv[2:]
W,H,FPS,S=1080,1920,30,16; CX=540; R=11.6; HT=340
PB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
def load(p):
    d=open(p,'rb').read(); r=[];o=0
    while o<len(d): n=struct.unpack_from('i',d,o)[0]; r.append(np.frombuffer(d,'f4',n*4,o+4).reshape(n,4)); o+=4+16*n
    return r
A=[dict(s,hue=.5*i,f=load(f'{TAG}_{i}.bin')) for i,s in enumerate(C_['S'])]; BIG=max(A,key=lambda s:s['t']); SM=min(A,key=lambda s:s['t']); VT=C_['vt']
NF=len(A[0]['f']); rg=np.random.default_rng(6)
# soccer ball sprites: a real truncated-icosahedron pattern, turned to 24 angles
ph=(1+5**.5)/2; V=np.array([(0,a,b*ph) for a in(-1,1) for b in(-1,1)]+[(a,b*ph,0) for a in(-1,1) for b in(-1,1)]+[(a*ph,0,b) for a in(-1,1) for b in(-1,1)]); V/=np.linalg.norm(V[0])
Q=24; big=160; yy,xx=np.mgrid[0:big,0:big]; u=(xx-big/2+.5)/(big/2-4); v=(yy-big/2+.5)/(big/2-4); rr=u*u+v*v; z=np.sqrt(np.clip(1-rr,0,1)); SP=[]
D=int(round(2*R))+2
for k in range(Q):
    a=k/Q*2*math.pi; c,s=math.cos(a),math.sin(a); Z=np.array([[c,-s,0],[s,c,0],[0,0,1]]); X=np.array([[1,0,0],[0,math.cos(.5),-math.sin(.5)],[0,math.sin(.5),math.cos(.5)]]); vv=V@(Z@X).T
    m=np.max(u[...,None]*vv[:,0]+v[...,None]*vv[:,1]+z[...,None]*vv[:,2],-1); bl=(m>.955); sh=.74+.34*np.clip(-.45*u-.6*v+.66*z,0,1); al=np.clip((1-np.sqrt(rr))*70,0,1)
    f=lambda q:cv2.resize(q.astype('f4'),(D,D),interpolation=cv2.INTER_AREA); SP.append((f(al),f(al*sh*(~bl)),f(al*(.12*bl))))
COL=[np.array(colorsys.hsv_to_rgb(i/64,.34,1))[::-1]*255 for i in range(64)]; CH={}
def ball(im,x,y,a,h):
    k=(int(a/(2*math.pi)*Q)%Q,int(h*63)%64); q=CH.get(k)
    if q is None: al,w,b=SP[k[0]]; q=CH[k]=((255-al*255).astype('u2')[...,None],(w[...,None]*COL[k[1]]+b[...,None]*255).clip(0,255).astype('u2'))
    X=int(round(x-D/2)); Y=int(round(y-D/2)); 
    if X<0 or Y<0 or X+D>W or Y+D>H: return
    r=im[Y:Y+D,X:X+D]; r[:]=np.minimum(255,r*q[0]//255+q[1]).astype('u1')
BG=np.zeros((H,W,3),'f4'); k=np.clip(np.arange(H)/H,0,1)[:,None,None]; BG[:]=np.array(C_['bg'][0],float)*(1-k)+np.array(C_['bg'][1],float)*k
gx,gy=np.meshgrid(np.arange(W),np.arange(H))
for s in A: BG+=np.exp(-(((gx-CX)/560)**2+((gy-s['y']-150)/330)**2))[...,None]*np.array([70,60,45])
BG=BG.clip(0,255).astype('u1'); cv2.line(BG,(60,905),(W-60,905),(150,130,110),3,cv2.LINE_AA)
lay=np.zeros_like(BG)
def T(x,y): return (int(x*S),int(y*S))
for s in A:
    HT=s['HT']; y,F,P=s['y'],s['F'],s['P']; inn=np.array([(CX-P,y),(CX-F,y+HT),(CX+F,y+HT),(CX+P,y)],np.int32); m=np.zeros((H,W),'u1'); cv2.fillPoly(m,[inn],255); BG[m>0]=(BG[m>0]*.42).astype('u1')
    kind=s.get('kind','crowd')
    for sd in(-1,1):   # stands
        o=np.array([(CX+sd*P,y),(CX+sd*(P+36),y-14),(CX+sd*(P+36),y+HT+16),(CX+sd*F,y+HT+16),(CX+sd*F,y+HT)],np.int32); cv2.fillPoly(BG,[o],{'crowd':(86,66,58),'nest':(70,72,80),'arch':(120,160,190)}[kind],cv2.LINE_AA)
        if kind!='crowd':
            mk=np.zeros((H,W),'u1'); cv2.fillPoly(mk,[o],255); L=BG.copy(); x0,x1=min(CX+sd*F,CX+sd*(P+36)),max(CX+sd*F,CX+sd*(P+36))
            if kind=='nest':
                for _ in range(46): cv2.line(L,(int(rg.uniform(x0-60,x1+60)),y-20),(int(rg.uniform(x0-60,x1+60)),y+HT+20),(215,215,225),int(rg.integers(3,8)),cv2.LINE_AA)
            else:
                for r in range(3):
                    for X in range(int(x0)+14,int(x1),34): q=int(y+12+r*(HT/3.1)); cv2.ellipse(L,(X,q+20),(11,14),0,180,360,(50,70,90),-1,cv2.LINE_AA); cv2.rectangle(L,(X-11,q+20),(X+11,q+int(HT/3.1)-12),(50,70,90),-1)
            BG[mk>0]=L[mk>0]; cv2.polylines(BG,[o],True,(235,235,240),4,cv2.LINE_AA); continue
        for r in range(1,12):
            for c in range(1,30):
                px=F+(P+36-F)*c/30; py=y+HT*r/12; e=F+(P-F)*(1-(py-y)/HT)
                if px>e+12 and px<P+28: cv2.circle(BG,(int(CX+sd*px),int(py)),4,[(80,80,230),(235,225,220),(220,150,70),(90,210,250)][(r*7+c*3)%4],-1,cv2.LINE_AA)
    cv2.rectangle(BG,(CX-F,y+HT),(CX+F,y+HT+16),(70,170,60),-1)
    cv2.polylines(lay,[inn],False,(255,245,235),8,cv2.LINE_AA)
gl=cv2.resize(cv2.GaussianBlur(cv2.resize(lay,None,fx=.25,fy=.25),(0,0),6),(W,H)); lay=cv2.add(lay,cv2.convertScaleAbs(gl,alpha=.7))
# Wembley arch behind the pour
for sA in [q for q in A if q.get('arch')]:
  AY=sA['y']
  pt=[(CX-500+1000*i/60,AY-212*math.sin(math.pi*i/60)) for i in range(61)]; p2=[(x,y+16) for x,y in pt]; cv2.polylines(BG,[np.array([T(*q) for q in pt])],False,(250,250,250),6,cv2.LINE_AA,4); cv2.polylines(BG,[np.array([T(*q) for q in p2])],False,(225,225,230),5,cv2.LINE_AA,4)
  for i in range(60): cv2.line(BG,T(*pt[i]),T(*p2[i+1]) if i%2 else T(*p2[i]),(215,215,220),2,cv2.LINE_AA,4)
C={}
def put(im,s,size,fill,y,scale=1,sw=9,x=None):
    k=(s,size,fill)
    if k not in C:
        f=ImageFont.truetype(PB,size); a0,b0,a1,b1=f.getbbox(s,stroke_width=sw); g=Image.new('RGBA',(a1-a0+8,b1-b0+8)); ImageDraw.Draw(g).text((4-a0,4-b0),s,font=f,fill=fill,stroke_width=sw,stroke_fill=(16,12,24)); q=np.array(g)[...,[2,1,0,3]]
        if len(C)>300: C.clear()
        C[k]=q
    a=C[k]; a=a if scale==1 else cv2.resize(a,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA); h,w=a.shape[:2]; X=int((CX if x is None else x)-w/2); X=max(4,min(W-w-4,X)); Y=int(y-h/2); r=im[Y:Y+h,X:X+w]; al=a[...,3:].astype('u2'); r[:]=((r*(255-al)+a[...,:3]*al)//255).astype('u1')
def roof(im,s,t):
    if s.get('kind','crowd')!='crowd': return
    u=t-(s['t']-.3); 
    if u<=0: return
    k=min(1,u/.3)**2; P=s['P']+36; y=s['y']-14-(1-k)*0
    for sd in(-1,1):
        off=(1-k)*760; pts=[(CX+sd*(0+off),y-66)]+[(CX+sd*(P*i/12+off),y-66*math.cos(math.pi/2*i/12)-6) for i in range(13)]+[(CX+sd*(P+off),y+12),(CX+sd*off,y+12)]
        q=np.array([T(*p) for p in pts]); cv2.fillPoly(im,[q],(190,160,140),cv2.LINE_AA,4); cv2.polylines(im,[q],True,(255,245,235),6,cv2.LINE_AA,4)
conf=[(rg.uniform(-480,480),rg.uniform(-900,-250),rg.integers(0,64),rg.uniform(0,6)) for _ in range(110)]
def frame(i):
    t=i/FPS; im=BG.copy()
    for s in A:
        b=s['f'][i]; y0=s['y']
        for x,y,a,h in b: ball(im,CX+x,y0+y,a,(h*.9+s['hue'])%1)
    im=cv2.add(im,lay)
    for s in A:
        y=s['y']-118-20; 
        if t<s['t']-.3: cv2.rectangle(im,(CX-66,y-26),(CX+66,y+10),(60,190,250),-1,cv2.LINE_AA); cv2.rectangle(im,(CX-84,y+6),(CX+84,y+22),(40,150,225),-1,cv2.LINE_AA)
        roof(im,s,t); n=len(s['f'][i]); full=t>=s['t']; e=t-s['t']; HT=s['HT']; yl=s['y']+HT+54
        if not full: put(im,s['n'],s.get('fs',54),(255,255,255),yl,x=CX-(250 if s is A[0] else 250)); put(im,f"{int(n/len(s['f'][-1])*s['val'])} million",58,(255,214,64),yl,x=CX+270)
        else: 
            pp=1+.10*math.sin(min(1,e/.35)*math.pi); put(im,s['n'],s.get('fs',54),(255,255,255),yl,x=CX-250); put(im,s['fin'],66,(255,214,64),yl,pp,x=CX+255)
            put(im,'FULL!',120,(120,255,140),s['y']+HT*.45,pp*(1 if e>.12 else .6+e*3.3))
        if full and e<2.2:
            for x,v,h,w in conf:
                X=CX+x*(.3+e*.8); Y=s['y']-30+v*e+800*e*e
                if 0<X<W and 0<Y<H: q=w+e*7; cv2.line(im,(int(X-9*math.cos(q)),int(Y-9*math.sin(q))),(int(X+9*math.cos(q)),int(Y+9*math.sin(q))),tuple(map(float,COL[h])),9,cv2.LINE_AA)
    if t<SM['t']: put(im,'WHICH FILLS FIRST?',84,(255,255,255),118)
    elif t<BIG['t']-.2: put(im,SM['win'],C_.get('wf',88),(120,255,140),118,1+.04*math.sin(t*9))
    else: put(im,BIG['more'],C_.get('mf',74),(255,255,255),118)
    if t<min(6.2,SM['t']): put(im,'COMMENT YOUR PICK',66,(120,235,255),1555,1+.03*math.sin(t*7))
    elif t<min(10.5,SM['t']): put(im,'same speed for both',48,(235,235,240),1555,sw=7)
    elif t<SM['t']: put(im,'LAST CHANCE TO PICK',66,(255,140,130),1555,1+.03*math.sin(t*10))
    elif t>20.9: put(im,'WHO RACES NEXT?',66,(120,235,255),1555)
    else: put(im,'if both were totally empty inside',44,(235,235,240),1555,sw=7)
    for s in A:
        e=t-s['t']
        if 0<=e<.4: j=rg.normal(0,11*math.exp(-e*8),2); im=cv2.warpAffine(im,np.float32([[1,0,j[0]],[0,1,j[1]]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return im
if len(sys.argv)>1: cv2.imwrite(TAG+'_s.png',np.hstack([cv2.resize(frame(int(float(a)*FPS)),(380,676),interpolation=cv2.INTER_AREA) for a in sys.argv[1:]])); sys.exit()
sr=44100; DUR=NF/FPS; n=int(sr*DUR); M=np.zeros(n+sr*4)
def add(t,x,g=1): k=int(t*sr); M[k:k+len(x)]+=x[:max(0,len(M)-k)]*g
tt=np.arange(int(sr*.3))/sr; pent=[0,2,4,7,9]
for kk in range(int(17.6*11)):   # ball knocks rise as they fill
    t=.4+kk/11+rg.uniform(-.02,.02); a=t/18; s=int(a*11)+int(rg.integers(0,4)); f=196*2**((12*(s//5)+pent[s%5])/12); add(t,np.exp(-tt*20)*(np.sin(2*np.pi*f*tt)+.4*np.sin(2*np.pi*f*2*tt)*np.exp(-tt*35)),.12)
w=rg.normal(0,1,n); b1,a1=sg.butter(2,[300/(sr/2),1600/(sr/2)],'band'); crowd=sg.lfilter(b1,a1,w); ts=np.arange(n)/sr; env=.10+.05*np.sin(2*np.pi*.23*ts)+.10*np.clip(ts/18,0,1)
for s in A: env+=.55*np.where(ts>=s['t'],np.exp(-(ts-s['t'])*.95),0)
M[:n]+=crowd*env*.9
for b in range(int(18.2/.46)):
    q=np.arange(int(sr*.2))/sr; add(b*.46,np.sin(2*np.pi*(54*q+1.4*(1-np.exp(-q*40))))*np.exp(-q*17),.34)
    if b%2: q=np.arange(int(sr*.09))/sr; add(b*.46,rg.normal(0,1,len(q))*np.exp(-q*55),.10)
for s in A:
    q=np.arange(int(sr*1.3))/sr; add(s['t'],np.sin(2*np.pi*(42*q+7*(1-np.exp(-q*10))))*np.exp(-q*3.6)+rg.normal(0,1,len(q))*np.exp(-q*15)*.45,.85)
    q=np.arange(int(sr*.5))/sr; add(s['t']+.12,np.sin(2*np.pi*2350*q+6*np.sin(2*np.pi*38*q))*np.exp(-q*5),.13)
Y=np.zeros(len(M))
for i,t in enumerate(VT): x,s0=sf.read(f'{TAG}_{i}.wav'); x=sg.resample_poly(x,sr,s0) if s0!=sr else x; k=int(t*sr); Y[k:k+len(x)]+=x
d=1-.62*np.clip(np.convolve(np.abs(Y),np.ones(3000)/3000,'same')*14,0,1); o=np.tanh(1.25*(Y*1.3+M*d*.8))[:n]; sf.write(TAG+'_mix.wav',o/np.abs(o).max()*.89,sr)
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',TAG+'_mix.wav','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',TAG+'.mp4'],stdin=subprocess.PIPE)
for i in range(NF): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait()
