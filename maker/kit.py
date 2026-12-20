import cairocffi as C, math, random, subprocess, sys, os, numpy as np, wave
W,H,F=1080,1920,30
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(x):
    x=max(0,min(1,x)); return 1+2.2*(x-1)**3+1.2*(x-1)**2 if x>0 else 0
class K:
    def __init__(s,font): s.s=C.ImageSurface(C.FORMAT_RGB24,W,H); s.c=C.Context(s.s); s.font=font; s.t=0; s.c.set_line_cap(1); s.c.set_line_join(1); s.n=0
    def bg(s,col): s.c.identity_matrix(); s.c.set_source_rgb(*col); s.c.paint(); s.n=0
    def j(s,a=3):
        s.n+=1; r=random.Random(s.n*7919+int(s.t*7)); return r.uniform(-a,a),r.uniform(-a,a)
    def line(s,pts,col,w=12,fill=None,close=False,a=3):
        c=s.c; p=[]
        for i in range(len(pts)-1+(1 if close else 0)):
            x0,y0=pts[i]; x1,y1=pts[(i+1)%len(pts)]; n=max(1,int(math.hypot(x1-x0,y1-y0)/90))
            for k in range(n):
                dx,dy=s.j(a); p.append((x0+(x1-x0)*k/n+dx,y0+(y1-y0)*k/n+dy))
        if not close: p.append(pts[-1])
        c.new_path(); c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]
        if close: c.close_path()
        if fill: c.set_source_rgba(*fill); c.fill_preserve()
        c.set_source_rgba(*col); c.set_line_width(w); c.stroke() if w else c.new_path()
    def circ(s,x,y,r,col,w=12,fill=None,ry=None):
        n=14 if r<30 else 44; s.line([(x+r*math.cos(i*2*math.pi/n),y+(ry or r)*math.sin(i*2*math.pi/n)) for i in range(n)],col,w,fill,True,2 if r<30 else 1.2)
    def text(s,txt,x,y,size,col,sc=1,font=None,al=1,maxw=920):
        if sc<=.01: return
        c=s.c; c.select_font_face(font or s.font,0,1); c.set_font_size(size); e=c.text_extents(txt)
        k=min(1,maxw/e[2]) ; c.save(); c.translate(x,y); c.scale(sc*k,sc*k); c.move_to(-e[2]/2-e[0],size*.35); c.set_source_rgba(*col,al); c.show_text(txt); c.restore()
    def lines(s,ls,y,size,col,t0,gap=1.18,hi=None,hc=None,font=None):
        for i,l in enumerate(ls):
            p=(s.t-t0-i*.12)/.28
            if p>0: s.text(l,W/2,y+i*size*gap,size,hc if hi and i in hi else col,pop(p),font)
    def man(s,x,y,h,col,phase=None,arms=None,w=13,fill=(1,1,1,1)):
        # y = feet
        r=h*.15; hip=y-h*.38; neck=y-h*.70
        s.circ(x,neck-r,r,col,w,fill); s.line([(x,neck),(x,hip)],col,w)
        if phase is None: L=[(-.13,0),(.13,0)]; b=[0,0]
        else: L=[(.2*math.sin(phase),0),(-.2*math.sin(phase),0)]
        for dx,_ in L: s.line([(x,hip),(x+dx*h*.6,y-h*.19),(x+dx*h,y)],col,w)
        A=arms or [(-.17,.2),(.17,.2)]
        for ax,ay in A: s.line([(x,neck+h*.06),(x+ax*h*.9,neck+ay*h*.6+h*.03),(x+ax*h*1.25,neck+ay*h)],col,w)
def render(name,draw,dur,kit,audio):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r',str(F),'-i','-','-i',audio,'-c:v','libx264','-preset','fast','-crf','20','-profile:v','high','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(dur),'-movflags','+faststart',name+'.tmp.mp4'],stdin=subprocess.PIPE)
    for i in range(int(dur*F)):
        kit.t=i/F; draw(kit,kit.t); kit.s.flush(); p.stdin.write(bytes(kit.s.get_data()))
    p.stdin.close(); assert p.wait()==0; os.rename(name+'.tmp.mp4',name+'.mp4')
def still(name,draw,kit,ts):
    for t in ts: kit.t=t; draw(kit,t); kit.s.write_to_png(f'{name}_{t}.png')
SR=44100
def music(fn,dur,bpm,root,prog,cuts,extra=None,swing=0):
    n=int(dur*SR); m=np.zeros(n+SR*2); rng=np.random.default_rng(1)
    def add(t,x,g):
        i=int(t*SR)
        if 0<=i<n: m[i:i+len(x)]+=x[:len(m)-i]*g
    f=lambda k:root*2**(k/12)
    def pluck(fr,d=.45): t=np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*fr*t)+.35*np.sin(4*np.pi*fr*t)+.12*np.sin(6*np.pi*fr*t))*np.exp(-t*9)*np.minimum(1,t*300)
    def kick(): t=np.arange(int(.22*SR))/SR; return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*28))))*np.exp(-t*16)
    hat=lambda:(lambda t:np.diff(rng.normal(size=len(t)+1))*np.exp(-t*90))(np.arange(int(.06*SR))/SR)
    b=60/bpm; arp=[0,2,1,2,3,2,1,2]; k=0; t=0
    while t<dur:
        ch=prog[(k//8)%len(prog)]; sw=swing*b/2 if k%2 else 0
        add(t+sw,pluck(f(ch[arp[k%8]%len(ch)]+12*(arp[k%8]//len(ch)))),.17)
        if k%4==0: add(t,kick(),.5); add(t,pluck(f(ch[0]-12),.6),.28)
        add(t+sw,hat(),.035 if k%2 else .018); k+=1; t=k*b/2
    for c in cuts:
        tt=np.arange(int(.12*SR))/SR; add(c,np.sin(2*np.pi*(380*tt+2600*tt*tt))*np.exp(-tt*26),.4)
    for e,x,g in (extra or []): add(e,x,g)
    m=m[:n]; fd=int(.15*SR); m[-fd:]*=np.linspace(1,0,fd); m=np.tanh(m*1.1); m=m/np.abs(m).max()*.8
    w=wave.open(fn,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*32767).astype('<i2').tobytes()); w.close()
