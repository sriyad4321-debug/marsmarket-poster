import numpy as np,cv2,struct,subprocess,sys,colorsys,math,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30; CX=540; T=[500,760,1020,1220,1300]; HW=[160,210,270,360]; R=7.2; SEC=18.0; SLAM=18.9; ANS=94.386609; S=16
PB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
d=open('fpos.bin','rb').read(); fr=[];o=0
while o<len(d): n=struct.unpack_from('i',d,o)[0]; fr.append(np.frombuffer(d,'f4',n*3,o+4).reshape(n,3)); o+=4+12*n
N=len(fr[-1]); per=ANS*1e6/N; print('balls',N,'each =',round(per)); PER=int(round(per,-3))
pal=[tuple(int(255*c) for c in colorsys.hsv_to_rgb((.04+i/256*.92)%1,.80,1))[::-1] for i in range(256)]
pts=[(CX-HW[0],T[0])]; 
for k in range(4):
    if k: pts.append((CX-HW[k],T[k]))
    pts.append((CX-HW[k],T[k+1]))
P=np.array(pts+[(2*CX-x,y) for x,y in pts[::-1]],np.int32)
yy,xx=np.mgrid[0:H,0:W]; top=np.array([70,30,22.]); bot=np.array([120,58,74.]); k=np.clip(yy/1500,0,1)[...,None]; BG=top*(1-k)+bot*k; BG*=.55+.75*np.exp(-(np.hypot(xx-CX,yy-850)/650)**2)[...,None]; BG=BG.clip(0,255).astype('u1')
rg=np.random.default_rng(4)
for _ in range(90): cv2.circle(BG,(int(rg.integers(0,W)),int(rg.integers(0,700))),int(rg.integers(1,3)),(190,180,175),-1,cv2.LINE_AA)
x=-20
while x<W:
    w=int(rg.integers(60,130)); h=int(rg.integers(160,520)); cv2.rectangle(BG,(x,1300-h),(x+w,1300),(46,24,26),-1)
    for a in range(x+12,x+w-12,20):
        for b in range(1300-h+16,1290,28):
            if rg.random()<.33: cv2.rectangle(BG,(a,b),(a+8,b+12),(70,130,170),-1)
    x+=w+int(rg.integers(2,14))
BG[1300:]=(38,20,22); m=np.zeros((H,W),'u1'); cv2.fillPoly(m,[P],255); BG[m>0]=(BG[m>0]*.35+np.array([60,40,34])*.5).astype('u1')
glass=np.zeros((H,W,3),'u1'); 
for X in range(CX-360,CX+361,30): cv2.line(glass,(X,500),(X,1300),(60,52,46),2)
for Y in range(530,1300,34): cv2.line(glass,(180,Y),(900,Y),(44,38,34),2)
glass[m==0]=0
edge=np.zeros((H,W,3),'u1'); op=np.array(pts[:]+[(2*CX-x,y) for x,y in pts[::-1]],np.int32); cv2.polylines(edge,[op],False,(255,240,225),9,cv2.LINE_AA); gl=cv2.GaussianBlur(cv2.resize(edge,None,fx=.25,fy=.25),(0,0),6); gl=cv2.resize(gl,(W,H))
edge=cv2.add(edge,cv2.convertScaleAbs(gl,alpha=.8))
def spire(im,dy,tilt):
    q=[(-160,0),(-160,-22),(-118,-22),(-118,-62),(-84,-62),(-84,-100),(-44,-100),(-44,-160),(-24,-178),(-7,-196),(-4,-292),(4,-292),(7,-196),(24,-178),(44,-160),(44,-100),(84,-100),(84,-62),(118,-62),(118,-22),(160,-22),(160,0)]
    c,s=math.cos(tilt),math.sin(tilt); A=np.array([((CX+a*c-b*s+tilt*960)*S,(500+dy+a*s+b*c)*S) for a,b in q],np.int32); cv2.fillPoly(im,[A],(150,120,104),cv2.LINE_AA,4); cv2.polylines(im,[A],True,(255,240,225),7,cv2.LINE_AA,4)
C={}
def put(im,s,size,fill,y,scale=1,sw=9):
    k=(s,size,fill)
    if k not in C:
        f=ImageFont.truetype(PB,size); a0,b0,a1,b1=f.getbbox(s,stroke_width=sw); g=Image.new('RGBA',(a1-a0+8,b1-b0+8)); ImageDraw.Draw(g).text((4-a0,4-b0),s,font=f,fill=fill,stroke_width=sw,stroke_fill=(20,10,26)); C[k]=np.array(g)[...,[2,1,0,3]]
        if len(C)>400: C.pop(next(iter(C)))
    a=C.get(k); a=a if scale==1 else cv2.resize(a,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA)
    h,w=a.shape[:2]; x=max(0,(W-w)//2); a=a[:,:W]; w=a.shape[1]; y=int(y-h/2); r=im[y:y+h,x:x+w]; al=a[...,3:].astype('u2'); r[:]=((r*(255-al)+a[...,:3]*al)//255).astype('u1')
pp=lambda u:1 if u>.35 else (1+.10*math.sin(min(1,u/.35)*math.pi))*min(1,.4+u*5)
conf=[(rg.uniform(-420,420),rg.uniform(-1500,-500),rg.uniform(0,255),rg.uniform(0,6)) for _ in range(140)]
def frame(i):
    t=i/FPS; b=fr[i]; im=BG.copy()
    for x,y,h in b:
        c=pal[int(h*255)%256]; q=(int(x*S),int(y*S)); cv2.circle(im,q,int(R*S),tuple(v*.5 for v in c),-1,cv2.LINE_AA,4); cv2.circle(im,q,int((R-1.1)*S),c,-1,cv2.LINE_AA,4); cv2.circle(im,(int((x-2.3)*S),int((y-2.5)*S)),int(1.7*S),(255,255,255),-1,cv2.LINE_AA,4)
    im=cv2.add(cv2.add(im,cv2.convertScaleAbs(glass,alpha=.35)),edge)
    if t<SLAM:
        u=max(0,(t-(SLAM-.28))/.28); L=u*u; dy=(-34+8*math.sin(t*2.2))*(1-L); tl=.34*(1-L); spire(im,dy,tl) if u==0 or True else 0
    else: spire(im,-10*math.exp(-(t-SLAM)*9)*abs(math.cos((t-SLAM)*20)),0)
    a=min(1,len(b)/N); val=ANS*a; done=t>=SLAM
    if not done:
        put(im,'HOW MANY BASKETBALLS',70,(255,255,255),120); put(im,'FIT INSIDE?',70,(255,255,255),200)
    else: put(im,'EMPIRE STATE BUILDING',70,(255,255,255),140)
    if done: put(im,'94 MILLION',150,(255,214,64),1440,pp(t-SLAM)) 
    else: put(im,f'{int(val*1e6//1000*1000):,}',104,(255,214,64),1425)
    if t<5.4: put(im,'COMMENT YOUR GUESS',66,(120,235,255),1560,1+.03*math.sin(t*7))
    elif 14.2<t<SLAM: put(im,'LAST CHANCE TO GUESS',66,(255,120,120),1560,1+.04*math.sin(t*10))
    elif t>21.2: put(im,'WHAT DO WE FILL NEXT?',66,(120,235,255),1560)
    if done and t>19.6 and t<=21.2: put(im,'if it was totally empty inside',44,(230,230,240),1560,sw=6)
    if not done and 5.4<=t<=14.2: put(im,f'1 ball here = about {PER:,} real ones',42,(225,225,235),1550,sw=6)
    if done:
        u=t-SLAM
        for x,v,h,w in conf:
            X=CX+x*(.25+u*1.0)*1.1; Y=470+v*u+900*u*u
            if 0<X<W and 0<Y<H: s=9; A=w+u*7; cv2.line(im,(int(X-s*math.cos(A)),int(Y-s*math.sin(A))),(int(X+s*math.cos(A)),int(Y+s*math.sin(A))),pal[int(h)],9,cv2.LINE_AA)
        if u<.5: j=rg.normal(0,14*math.exp(-u*8),2); im=cv2.warpAffine(im,np.float32([[1,0,j[0]],[0,1,j[1]]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    return im
if len(sys.argv)>1: cv2.imwrite('sheet.png',np.hstack([cv2.resize(frame(int(float(a)*FPS)),(300,533),interpolation=cv2.INTER_AREA) for a in sys.argv[1:]])); sys.exit()
sr=44100; D=len(fr)/FPS; n=int(sr*D); A=np.zeros(n+sr*3); tt=np.arange(int(sr*.35))/sr; pent=[0,2,4,7,9]
def add(t,s,g=1): k=int(t*sr); A[k:k+len(s)]+=s[:max(0,len(A)-k)]*g
for k in range(int(SEC*13)):
    t=.12+k/13+rg.uniform(-.015,.015); a=t/SEC; s=int(a*13)+int(rg.integers(0,4)); f=220*2**((12*(s//5)+pent[s%5])/12); add(t,np.exp(-tt*16)*(np.sin(2*np.pi*f*tt)+.3*np.sin(2*np.pi*f*3*tt)*np.exp(-tt*30)),.13)
w=rg.normal(0,1,n); r=np.convolve(w,np.ones(9)/9,'same'); ts=np.arange(n)/sr; A[:n]+=r*.09*np.clip(ts*4,0,1)*(ts<SEC+.3)
for b in range(int(SLAM/.5)):   # soft pulse
    q=np.arange(int(sr*.22))/sr; add(b*.5,np.sin(2*np.pi*(52*q+18*(1-np.exp(-q*40))/40*3))*np.exp(-q*16),.32)
q=np.arange(int(sr*.28))/sr; add(SLAM-.28,np.convolve(rg.normal(0,1,len(q)),np.ones(5)/5,'same')*(q/.28)**2,.5)
q=np.arange(int(sr*1.6))/sr; add(SLAM,np.sin(2*np.pi*(40*q+70*(1-np.exp(-q*10))/10))*np.exp(-q*3.4)+rg.normal(0,1,len(q))*np.exp(-q*14)*.5,.95)
for k,s in enumerate([0,4,7,12,16]): add(SLAM+.1+k*.07,np.interp(np.arange(int(sr*.9)),np.arange(int(sr*.9)),np.sin(2*np.pi*523*2**(s/12)*np.arange(int(sr*.9))/sr)*np.exp(-np.arange(int(sr*.9))/sr*4)),.16)
vt=[.05,3.15,9.0,14.3,19.3,21.5]; V=np.zeros(len(A)); import scipy.signal as sg
for i,t in enumerate(vt):
    x,s0=sf.read(f'v{i}.wav'); x=sg.resample_poly(x,sr,s0) if s0!=sr else x; k=int(t*sr); V[k:k+len(x)]+=x
env=np.convolve(np.abs(V),np.ones(3000)/3000,'same'); duck=1-.62*np.clip(env*14,0,1); out=np.tanh(1.25*(V*1.25+A*duck*.8))[:n]; out=out/np.abs(out).max()*.89; sf.write('fa.wav',out,sr)
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i','fa.wav','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','empire.mp4'],stdin=subprocess.PIPE)
for i in range(len(fr)): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait()
