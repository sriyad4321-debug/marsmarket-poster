import numpy as np,cv2,struct,subprocess,sys,colorsys,glob,math
from PIL import Image,ImageDraw,ImageFont
from scipy.io import wavfile
W,H,FPS=1080,1920,30; CX,CY,R=540,930,470; BT=float([l for l in open('ev.txt') if l.startswith('burst')][0].split()[1])
d=open('pos.bin','rb').read(); fr=[];o=0
while o<len(d): n=struct.unpack_from('i',d,o)[0]; fr.append(np.frombuffer(d,'f4',n*5,o+4).reshape(n,5)); o+=4+20*n
fp=[p for p in glob.glob('/home/claude/fac/**/*.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/*.ttf',recursive=True)]
pick=[p for k in('Fredoka','Baloo','Poppins-Bold','Lilita','Luckiest','DejaVuSans-Bold') for p in fp if k in p][0]; print(pick)
pal=[tuple(int(255*c) for c in colorsys.hsv_to_rgb(i/256,.78,1))[::-1] for i in range(256)]
yy,xx=np.mgrid[0:H,0:W]; dist=np.hypot(xx-CX,yy-CY); g=np.exp(-(dist/620)**2)[...,None]; BG=(np.array([38,16,14])*(.35+.9*g)).clip(0,255).astype('u1')
def txt(s,size,fill,sw=8):
    f=ImageFont.truetype(pick,size); x0,y0,x1,y1=f.getbbox(s,stroke_width=sw); im=Image.new('RGBA',(x1-x0+8,y1-y0+8)); ImageDraw.Draw(im).text((4-x0,4-y0),s,font=f,fill=fill,stroke_width=sw,stroke_fill=(12,8,20)); a=np.array(im); return a[...,[2,1,0,3]]
cache={}
def put(im,s,size,fill,y,scale=1):
    k=(s,size,fill); a=cache.get(k)
    if a is None: a=cache[k]=txt(s,size,fill)
    if scale!=1: a=cv2.resize(a,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA)
    h,w=a.shape[:2]; x=(W-w)//2; y=int(y-h/2); r=im[y:y+h,x:x+w]; al=a[...,3:].astype('u2'); r[:]=((r*(255-al)+a[...,:3]*al)//255).astype('u1')
rng=np.random.default_rng(3); cr=[]
for a in rng.uniform(0,2*math.pi,16):
    p=[(CX+R*math.cos(a),CY+R*math.sin(a))]; dr=a+rng.choice([-1,1])*1.4
    for _ in range(7): dr+=rng.uniform(-.5,.5); p.append((p[-1][0]+26*math.cos(dr),p[-1][1]+26*math.sin(dr)))
    cr.append(p)
sh=[(a,rng.uniform(700,1700),rng.uniform(-8,8),rng.uniform(.05,.16)) for a in np.linspace(0,2*math.pi,70,endpoint=False)]
def frame(i):
    t=i/FPS; im=BG.copy(); b=fr[i]; br=t>=BT; end=len(fr)/FPS; press=0 if br else max(0,min(1,(t-15)/(BT-15)))
    jx,jy=(rng.normal(0,1+9*press*press,2) if press>0 else (0,0))
    if br: q=math.exp(-(t-BT)*4)*26; jx,jy=rng.normal(0,q+.01,2)
    S=16; P=lambda x,y:(int(round((x+jx)*S)),int(round((y+jy)*S)))
    ring=(1 if not br else max(0,(t-(end-1.6))/1.2))
    if ring>0:
        ring=min(1,ring); c=np.array([255,235,215])*(1-press)+np.array([60,60,255])*press; lay=im
        cv2.circle(lay,P(CX,CY),int((R+6)*S),tuple(float(v)*ring*.35 for v in c),22,cv2.LINE_AA,4); cv2.circle(lay,P(CX,CY),int((R+6)*S),tuple(float(v)*ring for v in c),8,cv2.LINE_AA,4)
        if press>0 and not br:
            for k,p in enumerate(cr):
                m=int(max(0,press*16*1.1-k)*3); 
                if m>0: cv2.polylines(im,[np.array([P(*v) for v in p[:min(8,m+1)]])],False,(255,255,255),4,cv2.LINE_AA,4)
    for x,y,r,h,go in b:
        if y>H+60 or x<-60 or x>W+60 or y<-60: continue
        if go: continue
        c=pal[int(h*255)%256]; p=P(x,y); cv2.circle(im,p,int(r*S),tuple(v*.55 for v in c),-1,cv2.LINE_AA,4); cv2.circle(im,p,int(max(r-1.6,r*.86)*S),c,-1,cv2.LINE_AA,4); cv2.circle(im,P(x-r*.32,y-r*.34),int(r*.24*S),(255,255,255),-1,cv2.LINE_AA,4)
    x,y,r,h,go=b[0]
    if br: r+=(42.5-r)*min(1,(t-BT)/2.5)
    for k in range(1,9):
        if i-k>=0 and (len(fr[i-k])<60): X,Y,_,_,_=fr[i-k][0]; cv2.circle(im,P(X,Y),int(r*(1-k*.1)*S),(20+6*(8-k),70+10*(8-k),90+16*(8-k)),-1,cv2.LINE_AA,4) if k%2==0 else None
    cv2.circle(im,P(x,y),int((r+3)*S),(20,90,170),-1,cv2.LINE_AA,4); cv2.circle(im,P(x,y),int(r*S),(60,205,255),-1,cv2.LINE_AA,4); cv2.circle(im,P(x-r*.3,y-r*.33),int(r*.26*S),(235,255,255),-1,cv2.LINE_AA,4)
    if br:
        u=t-BT
        if u<3:
            for a,v,w,l in sh:
                X=CX+math.cos(a)*(R+v*u); Y=CY+math.sin(a)*(R+v*u)+900*u*u; A=a+math.pi/2+w*u; L=R*l*.5; cv2.line(im,P(X-L*math.cos(A),Y-L*math.sin(A)),P(X+L*math.cos(A),Y+L*math.sin(A)),(255,240,225),9,cv2.LINE_AA,4)
        if u<.22: im=cv2.addWeighted(im,u/.22,np.full_like(im,255),1-u/.22,0)
    # text
    put(im,'HIT THE WALL = MORE BALLS',70,(255,255,255),215)
    n=len(b); left=sum(1 for q in b if -60<q[1]<H+40) if br else n; pop=1
    if not br: put(im,f'{n:,}',150,(255,214,64),355,1+.10*press*abs(math.sin(t*9)))
    elif t-BT<2.6: put(im,f'{n:,}',150,(255,214,64),355)
    if 9<t<15: put(im,'WAIT FOR IT...',88,(120,225,255),1545)
    elif 15<=t<BT: put(im,"IT'S CRACKING!",96,(255,96,96),1545,1+.06*abs(math.sin(t*12)))
    elif br and 2.6<=t-BT: put(im,'ONE LEFT.',100,(255,214,64),1545)
    return im
if len(sys.argv)>1:
    s=[cv2.resize(frame(int(float(a)*FPS)),(270,480),interpolation=cv2.INTER_AREA) for a in sys.argv[1:]]; cv2.imwrite('sheet.png',np.hstack(s)); sys.exit()
sr=44100; T=len(fr)/FPS; A=np.zeros(int(sr*(T+1))); tt=np.arange(int(sr*.5))/sr; pent=[0,3,5,7,10]
def tone(f,dec,v): return v*np.exp(-tt*dec)*(np.sin(2*np.pi*f*tt)+.35*np.sin(2*np.pi*f*2.76*tt)*np.exp(-tt*18))
def add(t,s): k=int(t*sr); e=min(len(A),k+len(s)); A[k:e]+=s[:e-k]
last=-1
for l in open('ev.txt'):
    k,t,n=l.split(); t=float(t); n=int(n)
    if k=='burst' or t-last<.028: continue
    last=t; lv=math.log2(n+1); s=int(lv*2+rng.integers(0,3)); f=196*2**((12*(s//5)+pent[s%5])/12); add(t,tone(min(f,2600),11,.34 if n<60 else .20))
N=len(A); ts=np.arange(N)/sr; w=rng.normal(0,1,N)
low=np.convolve(w,np.ones(220)/220,'same')*6; env=np.clip((ts-13)/(BT-13),0,1)**2*(ts<BT); A+=low*env*.5+.22*env*np.sin(2*np.pi*(45*ts+np.clip(ts-13,0,None)**2*2.2))
for k in range(26): t=15+(BT-15)*(1-(1-k/26)**1.6); m=int(sr*.06); add(t,rng.normal(0,1,m)*np.exp(-np.arange(m)/sr*90)*(.2+.4*k/26))
m=int(sr*2.2); q=np.arange(m)/sr; add(BT,1.1*np.sin(2*np.pi*(38*q+60*(1-np.exp(-q*9))/9*1.0))*np.exp(-q*2.6)+rng.normal(0,1,m)*np.exp(-q*5)*.55)
for _ in range(90): add(BT+.02+rng.exponential(.45),tone(rng.uniform(1800,5200),14,.10))
for _ in range(220): add(BT+.5+rng.uniform(0,2.2),tone(rng.uniform(400,1400),40,.06))
for k,n in enumerate([0,3,5,7,12]): add(BT+2.6+k*.11,tone(392*2**(n/12),6,.28))
A=np.tanh(A*.9)[:int(sr*T)]; A/=np.abs(A).max()*1.08; wavfile.write('a.wav',sr,(A*32767).astype('i2'))
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','a.wav','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','ring1.mp4'],stdin=subprocess.PIPE)
for i in range(len(fr)): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait()
