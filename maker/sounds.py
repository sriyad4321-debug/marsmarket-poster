"""More music and sound effects, all made from math: free, no licence needed.
music styles: pluck (old one), sneaky, lofi, chip, epic, bounce, tense, dreamy. Use make(..., style='sneaky'). Never the same style two videos in a row."""
import numpy as np
SR=44100
T=lambda d:np.arange(int(d*SR))/SR
def noise(d,lo,hi,seed=7):
    n=int(d*SR); f=np.fft.rfft(np.random.default_rng(seed).normal(size=n)); q=np.fft.rfftfreq(n,1/SR); f[(q<lo)|(q>hi)]=0; x=np.fft.irfft(f,n); return x/(np.abs(x).max()+1e-9)
def sweep(f0,f1,d,k=6,h=0,wob=0):
    t=T(d); f=f0*(f1/f0)**(t/d)*(1+wob*np.sin(2*np.pi*7*t)); p=2*np.pi*np.cumsum(f)/SR; return (np.sin(p)+h*np.sin(2*p)+h*.5*np.sin(3*p))*np.exp(-t*k)*np.minimum(1,t*300)
def seq(*xs): return np.concatenate(xs)
def gap(d): return np.zeros(int(d*SR))
def mixx(*xs):
    n=max(map(len,xs)); o=np.zeros(n)
    for x in xs: o[:len(x)]+=x
    return o
NEW={
 'boom':lambda:mixx(sweep(95,28,1.1,3.2,.2),noise(1.1,30,300)*np.exp(-T(1.1)*6)*.6),
 'riser':lambda:mixx(noise(1.2,400,6000)*(T(1.2)/1.2)**2.5*.7,sweep(180,1400,1.2,0,.3)*(T(1.2)/1.2)**2*.5),
 'glass':lambda:mixx(*[np.pad(sweep(f,f*.98,.5,11)*g,(int(o*SR),0)) for f,g,o in((3100,1,0),(4300,.8,.03),(5200,.7,.06),(2500,.6,.09),(6100,.5,.12),(3700,.5,.17),(4900,.4,.24))],noise(.12,3000,12000)*np.exp(-T(.12)*40)),
 'splat':lambda:mixx(noise(.25,150,1600)*np.exp(-T(.25)*22),sweep(260,60,.22,14)*.8),
 'squeak':lambda:seq(sweep(900,1700,.09,2,.3),sweep(1700,1100,.12,6,.3)),
 'slide_up':lambda:sweep(260,1500,.45,1.2,.15), 'slide_down':lambda:sweep(1400,170,.6,1.2,.15),
 'sad':lambda:seq(*[sweep(f,f*.97,d,2.2,.5,.012) for f,d in((311,.22),(294,.22),(277,.22),(261,.75))]),
 'tada':lambda:seq(mixx(*[sweep(f,f,.12,4,.5) for f in(392,494,587)])/3,gap(.03),mixx(*[sweep(f,f,.9,2.6,.5,.004) for f in(523,659,784,1047)])/4),
 'heartbeat':lambda:seq(sweep(70,45,.16,14),gap(.1),sweep(62,40,.2,13)*.8), 'zap':lambda:np.sign(sweep(1800,120,.28,5))*.5*np.exp(-T(.28)*6)+noise(.28,2000,9000)*np.exp(-T(.28)*12)*.4,
 'bubble':lambda:seq(*[np.pad(sweep(f,f*2.1,.06,16),(0,int(.05*SR))) for f in(420,560,380,700)]), 'crunch':lambda:seq(*[np.pad(noise(.04,600+300*i,7000,i)*np.exp(-T(.04)*60),(0,int(.022*SR))) for i in range(6)]),
 'magic':lambda:mixx(*[np.pad(sweep(f,f,.7,6),(int(i*.055*SR),0))*.8 for i,f in enumerate((1047,1319,1568,2093,2637,3136))]), 'scratch':lambda:seq(noise(.09,500,4000)*np.linspace(.2,1,int(.09*SR)),noise(.14,300,2600)*np.linspace(1,.1,int(.14*SR))),
 'gulp':lambda:seq(sweep(180,420,.09,4,.3),gap(.03),sweep(500,130,.16,9,.3)), 'splash':lambda:noise(.7,500,7500)*np.exp(-T(.7)*6)*np.minimum(1,T(.7)*60), 'metal':lambda:mixx(*[sweep(f,f,.8,5+i)*.6 for i,f in enumerate((523,1187,1846,2711,3542))]),
 'camera':lambda:seq(noise(.025,1500,9000)*np.exp(-T(.025)*90),gap(.05),noise(.04,900,7000)*np.exp(-T(.04)*70)), 'typewriter':lambda:seq(*[np.pad(noise(.02,1500,8000,i)*np.exp(-T(.02)*160),(0,int((.06+.02*(i%2))*SR))) for i in range(6)],sweep(2100,2100,.3,9)*.6),
 'question':lambda:seq(sweep(440,470,.12,3,.3),gap(.04),sweep(620,820,.25,5,.3)), 'spring':lambda:np.sin(2*np.pi*np.cumsum(240+500*T(.7)+160*np.sin(2*np.pi*22*T(.7))*np.exp(-T(.7)*4))/SR)*np.exp(-T(.7)*5)}
def low(x,fc):   # gentle low pass, gives warmth
    f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(f/(1+(q/fc)**4)**.5,len(x))
#        bpm  scale chords                                  swing
STYLE={'sneaky':(104,[(0,3,7),(0,3,8),(-2,2,5),(-5,-1,2)],.35),'lofi':(82,[(0,3,7,10),(-4,0,3,7),(5,8,12,15),(-2,2,5,9)],.3),'chip':(138,[(0,4,7),(5,9,12),(7,11,14),(0,4,7)],0),'epic':(96,[(0,3,7),(-4,0,3),(-9,-5,-2),(-2,2,5)],0),
 'bounce':(122,[(0,4,7),(-3,0,4),(5,9,12),(7,11,14)],.2),'tense':(100,[(0,3,6),(0,3,6),(1,4,7),(-1,2,5)],0),'dreamy':(76,[(0,4,7,11),(-3,0,4,7),(5,9,12,16),(2,5,9,12)],0)}
def track(style,dur,cuts,key=0):
    bpm,ch,sw=STYLE[style]; n=int(dur*SR); m=np.zeros(n+SR*4); root=196*2**(key/12); b=60/bpm; rng=np.random.default_rng(3); F=lambda k:root*2**(k/12)
    def add(t,x,g):
        i=int(t*SR)
        if 0<=i<n: m[i:i+len(x)]+=x[:len(m)-i]*g
    def key_(f,d,k,h=(1,.3,.1),a=200): t=T(d); return sum(g*np.sin(2*np.pi*f*(j+1)*t) for j,g in enumerate(h))*np.exp(-t*k)*np.minimum(1,t*a)
    def pad(f,d,soft=900): t=T(d); e=np.minimum(1,t*2.2)*np.minimum(1,(d-t)*2.2); x=sum(2*((f*q*t)%1)-1 for q in(.997,1,1.004)); return low(x,soft)*e/3
    def square(f,d,k=7): t=T(d); return np.sign(np.sin(2*np.pi*f*t))*np.exp(-t*k)*.5
    kick=sweep(150,44,.24,14); snare=mixx(noise(.18,900,7000)*np.exp(-T(.18)*24),sweep(220,160,.12,22)*.6); hat=noise(.05,6000,15000)*np.exp(-T(.05)*80); shaker=noise(.07,4000,11000)*np.sin(np.pi*T(.07)/.07); tom=sweep(120,62,.5,6)
    bar=0; t0=0
    while t0<dur:
        c=ch[bar%len(ch)]; S=lambda i:t0+(i+(sw if i%2 else 0))*b/2   # 8 steps a bar
        if style=='sneaky':
            for i,k in((0,0),(2,2),(3,1),(5,2),(6,0)): add(S(i),key_(F(c[k%3]),.3,13,(1,.6,.35,.2)),.2)
            for i in(0,3,4,6): add(S(i),key_(F(c[0]-24),.35,8,(1,.5,.2)),.42)
            for i in range(8): add(S(i),hat,.05 if i%2 else .025)
            add(S(2),snare,.12); add(S(6),snare,.14)
        elif style=='lofi':
            for k in c: add(S(0),key_(F(k),2.2,1.6,(1,.25,.06),60),.11); add(S(5),key_(F(k),1.2,2.4,(1,.25,.06),60),.07)
            for i in(0,3,4): add(S(i),kick,.5)
            for i in(2,6): add(S(i),low(snare,3000),.26)
            for i in range(8): add(S(i),hat,.03)
            add(S(0),key_(F(c[0]-24),1,2.2,(1,.2)),.4)
        elif style=='chip':
            for i in range(16): add(t0+i*b/4,square(F(c[i%3]+12*(i%6>2)+12),.12),.09)
            for i in(0,2,4,6): add(S(i),square(F(c[0]-12),.2),.15); add(S(i),kick,.4)
            for i in(2,6): add(S(i),snare,.2)
        elif style=='epic':
            for k in c: add(t0,pad(F(k-12),4*b+.3),.22); add(t0,pad(F(k),4*b+.3,1500),.1)
            for i in(0,3,6): add(S(i),tom,.65)
            add(t0,kick,.6)
            for i in range(8): add(S(i),key_(F(c[i%3]+12),.22,14,(1,.5,.3)),.1)
        elif style=='bounce':
            for i in(1,3,5,7):
                for k in c: add(S(i),key_(F(k+12),.16,20,(1,.4,.2)),.11)
            for i in(0,4): add(S(i),key_(F(c[0]-12),.35,7,(1,.6,.2)),.4); add(S(i),kick,.5)
            for i in(2,6): add(S(i),noise(.09,900,5000)*np.exp(-T(.09)*45),.22)
            mel=[4,2,0,2,4,4,4,2]; add(S(bar*3%8),key_(F(c[mel[bar%8]%3]+24),.5,8,(1,.2)),.12)
        elif style=='tense':
            add(t0,pad(F(c[0]-24),4*b+.2,420),.4)
            for i in range(8): add(S(i),key_(F(c[i%3]),.14,24,(1,.5,.4,.2)),.15)
            for i in(0,1,4,5): add(S(i),sweep(66,44,.18,14),.5)
        elif style=='dreamy':
            for k in c: add(t0,pad(F(k),4*b+.6,700),.13)
            for i in range(8): add(S(i),key_(F(c[i%4]+12),1.2,3.2,(1,.12,.04)),.13)
            add(t0,key_(F(c[0]-24),2,1.4,(1,.1)),.35); [add(S(i),shaker,.03) for i in range(8)]
        t0+=4*b; bar+=1
    m=m[:n]; fd=int(.25*SR); m[-fd:]*=np.linspace(1,0,fd); m=np.tanh(m*1.2/ (np.abs(m).max()+1e-9)); return m/np.abs(m).max()*.8
if __name__=='__main__':   # one listening file of everything
    import soundfile as sf
    out=[]
    for s in STYLE: out+=[track(s,9,[]),gap(.5)]
    sf.write('music_collection.wav',np.concatenate(out),SR); out=[]
    for k,f in NEW.items(): x=f(); out+=[x/np.abs(x).max()*.8,gap(.55)]
    sf.write('sound_collection.wav',np.concatenate(out),SR); print(len(STYLE),len(NEW))
