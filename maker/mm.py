"""MarsMarket video maker. Episode = beats [(spoken line, draw(k,u,d))]. u = seconds into beat, d = beat length.
Usage: python3 epNAME.py s  -> stills;  python3 epNAME.py -> NAME.mp4 + NAME.jpg, then automatic checks."""
import os,sys,json,subprocess
A=os.environ.get('MM_ASR','/home/claude/asr'); sys.path.insert(0,A+'/old')
from kit import *
from art import *
import sherpa_onnx, soundfile as sf, sounds, look
_t=None
SAY={"Levi's":"Lee-vyze"}  # add respellings here when the voice mispronounces a name
def voice(txt,sid=6,speed=1.06):
    global _t
    for a,b in SAY.items(): txt=txt.replace(a,b)
    if _t is None:
        d=A+'/kokoro-multi-lang-v1_0/'; o=sherpa_onnx
        _t=o.OfflineTts(o.OfflineTtsConfig(model=o.OfflineTtsModelConfig(kokoro=o.OfflineTtsKokoroModelConfig(model=d+'model.onnx',voices=d+'voices.bin',tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data',dict_dir=d+'dict',lexicon=d+'lexicon-us-en.txt'),num_threads=2)))
    a=_t.generate(txt,sid=sid,speed=speed); x=np.array(a.samples,dtype=np.float32)
    n=int(len(x)*SR/a.sample_rate); return np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x)
# Own sound effects, made from math: free, no licence needed. Beat = (line, draw, [(seconds into beat, name, volume)])
def _tm(d): return np.arange(int(d*SR))/SR
def _noise(d,lo,hi):
    n=int(d*SR); f=np.fft.rfft(np.random.default_rng(7).normal(size=n)); q=np.fft.rfftfreq(n,1/SR); f[(q<lo)|(q>hi)]=0; x=np.fft.irfft(f,n); return x/np.abs(x).max()
def _tone(f0,f1,d,k=8): t=_tm(d); f=f0+(f1-f0)*t/d; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*k)*np.minimum(1,t*400)
SFX={
 'pop':lambda:_tone(320,980,.11,22), 'whoosh':lambda:_noise(.42,350,3800)*np.sin(np.pi*_tm(.42)/.42)**2,
 'ding':lambda:(_tone(1318,1318,.9,5)+.5*_tone(2637,2637,.9,7)+.2*_tone(3951,3951,.9,9))/1.5,
 'wrong':lambda:np.tanh(3*np.concatenate([_tone(196,190,.16,3),np.zeros(int(.04*SR)),_tone(147,138,.28,5)]))*.6,
 'thud':lambda:_tone(120,42,.28,13)+.25*_noise(.28,60,500)*np.exp(-_tm(.28)*30), 'click':lambda:_noise(.035,1800,7000)*np.exp(-_tm(.035)*120),
 'tick':lambda:np.concatenate([np.pad(_noise(.02,2500,6000)*np.exp(-_tm(.02)*200),(0,int(.23*SR))) for _ in range(4)]),
 'coin':lambda:np.concatenate([_tone(988,988,.07,4),_tone(1319,1319,.45,7)]), 'boing':lambda:np.sin(2*np.pi*np.cumsum(170+120*np.exp(-_tm(.5)*5)*np.sin(2*np.pi*13*_tm(.5)))/SR)*np.exp(-_tm(.5)*6),
 'keys':lambda:np.concatenate([np.pad(_noise(.03,900+200*i,5000)*np.exp(-_tm(.03)*110),(0,int((.07+.03*(i%3))*SR))) for i in range(9)]),
 'air':lambda:_noise(.9,600,2600)*np.sin(np.pi*_tm(.9)/.9)*.7, 'swing':lambda:np.concatenate([_noise(.22,500,5000)*(_tm(.22)/.22)**2,_noise(.05,1500,9000)*np.exp(-_tm(.05)*90)]), 'rise':lambda:_tone(300,900,.35,2)*.6}
SFX.update(sounds.NEW)
VOICES={'Things':3,'Mind':2,'Words':21,'Food':9,'Gaming':16}  # Heart, Bella, Emma, Sarah, Michael: one steady voice per page
def chunks(s):
    w=s.split(); out=[]; cur=[]
    for x in w:
        cur.append(x)
        if len(cur)>=3 or len(' '.join(cur))>=13 or x[-1] in '.,?!': out.append(' '.join(cur)); cur=[]
    if cur:
        if out and len(' '.join(cur))<5: out[-1]+=' '+' '.join(cur)
        else: out.append(' '.join(cur))
    return out
def speak(t,sid):   # a number is a plain voice, a name such as 'giant' comes from voices.json
    if not isinstance(sid,str): return voice(t,sid)
    import voices; return voices.say(next(v for v in json.load(open('voices.json')) if v['id']==sid),t)
def make(name,beats,bpm=112,root=196,gap=.16,tail=.7,page='Things',prog=None,sid=None,style='pluck',key=0,mood='warm'):
    vs=[speak(b[0],VOICES[page] if sid is None else sid) for b in beats]; st=[]; t=.12
    for v in vs: st.append(t); t+=len(v)/SR+gap
    D=round(t+tail,2); st2=[0]+st[1:]; ends=st2[1:]+[D]
    json.dump({'seconds':D,'scenes':[[round(x,2),b[0]] for x,b in zip(st2,beats)]},open(name+'.scenes.json','w'))   # which line is on screen when, for the why tool
    if os.environ.get('SCENES_ONLY'): return
    caps=[]
    for (b,v,s) in zip(beats,vs,st):
        cs=chunks(b[0]); tot=sum(len(c)+2 for c in cs); q=s
        for c in cs: e=q+len(v)/SR*(len(c)+2)/tot; caps.append([q,e,c]); q=e
    for i in range(len(caps)-1): caps[i][1]=caps[i+1][0]
    caps[-1][1]=D
    k=K('Archivo Black')
    def caption(k,t):
        for n,(a,b,c) in enumerate(caps):
            if not(a-.04<=t<b-.04 or (n==len(caps)-1 and t>=a)): continue
            ws=c.strip().upper().split(); tot=sum(len(w)+1 for w in ws); q=a; act=0
            for i,w in enumerate(ws):
                if t>=q: act=i
                q+=(b-a)*(len(w)+1)/tot
            cx=k.c; cx.select_font_face(k.font,0,1); size=118; cx.set_font_size(size); sp=size*.36; wd=[cx.text_extents(w)[4] for w in ws]; full=sum(wd)+sp*(len(ws)-1); f=min(1,960/full); p=.80+.20*pop((t-a+.1)/.2)
            cx.save(); cx.translate(W/2,400); cx.scale(f*p,f*p); x=-full/2
            for i,w in enumerate(ws):   # the word being spoken is yellow and a little bigger
                z=1.10 if i==act else 1; cx.save(); cx.translate(x+wd[i]/2,0); cx.scale(z,z); cx.new_path(); cx.move_to(-wd[i]/2,size*.36); cx.text_path(w); cx.set_source_rgba(*INK); cx.set_line_width(34); cx.stroke_preserve(); cx.set_source_rgba(*(YEL if i==act else WHT)); cx.fill(); cx.restore(); x+=wd[i]+sp
            cx.restore(); return
    def draw(k,t):
        i=max(j for j,s in enumerate(st2) if t>=s-1e-6); u=t-st2[i]; d=ends[i]-st2[i]; cx=k.c; cx.identity_matrix(); cx.set_dash([])
        z=1.0+.045*min(1,u/d)+.10*(1-ease(u/.28)); cx.save(); cx.translate(W/2,1080); cx.scale(z,z); cx.translate(-W/2,-1080)   # camera: punch in on each new line, then a slow push
        beats[i][1](k,u,d); cx.restore()
        look.finish(k.s,t,u,d,mood,[h[0] for h in (beats[i][2] if len(beats[i])>2 else []) if h[1] in('thud','boom','splat','glass','crunch')],i==0,i==len(beats)-1); caption(k,t)
    if len(sys.argv)>1:
        still(name,draw,k,[round(s+(e-s)*.72,2) for s,e in zip(st2,ends)]); print(name,D,'s'); return
    if style=='pluck': music(name+'_m.wav',D,bpm,root,prog or [(0,4,7),(-3,0,4),(5,9,12),(-5,-1,2)],st2)
    else: sf.write(name+'_m.wav',sounds.track(style,D,st2,key),SR)
    m=sf.read(name+'_m.wav')[0]; v=np.zeros(len(m))
    for x,s in zip(vs,st): i=int(s*SR); x=x[:len(v)-i]; v[i:i+len(x)]+=x
    v=v/np.abs(v).max()*.9; env=np.convolve(np.abs(v),np.ones(4410)/4410,'same'); duck=1-.62*np.clip(env*9,0,1)
    fx=np.zeros(len(m))
    for b,s0 in zip(beats,st2):
        for t0,nm,g in (b[2] if len(b)>2 else [(0,'whoosh',.5)]):
            x=SFX[nm](); x=x/np.abs(x).max()*g; i=int((s0+t0)*SR); x=x[:max(0,len(fx)-i)]; fx[i:i+len(x)]+=x
    mix=np.tanh(1.7*(v+m*.3*duck+fx*.42)); sf.write(name+'.wav',mix/np.abs(mix).max()*.89,SR)
    if os.environ.get('SOUND_ONLY'):   # new sound on a finished picture, same length
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',name+'.mp4','-i',name+'.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',name+'.tmp.mp4'],check=True); os.rename(name+'.tmp.mp4',name+'.mp4'); return check(name,' '.join(b[0] for b in beats),D)
    render(name,draw,D,k,name+'.wav'); subprocess.run(['ffmpeg','-y','-loglevel','error','-ss','1.2','-i',name+'.mp4','-frames:v','1','-vf','scale=540:-1','-q:v','4',name+'.jpg'],check=True)
    check(name,' '.join(b[0] for b in beats),D)
def check(name,script,D):
    p=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',name+'.mp4'])); vv=[s for s in p['streams'] if s['codec_type']=='video'][0]; au=[s for s in p['streams'] if s['codec_type']=='audio']
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',name+'.mp4','-ar','16000','-ac','1',name+'_c.wav'],check=True)
    d=A+'/sherpa-onnx-whisper-small.en/small.en-'; r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',num_threads=2)
    x,sr=sf.read(name+'_c.wav',dtype='float32'); q=r.create_stream(); q.accept_waveform(sr,x[:sr*29]); r.decode_stream(q); import re,difflib
    f=lambda z:re.sub('[^a-z0-9 ]','',z.lower()).split(); sim=difflib.SequenceMatcher(None,f(script),f(q.result.text)).ratio()
    ok=(vv['width'],vv['height'])==(1080,1920) and bool(au) and 12<=D<=45 and os.path.getsize(name+'.mp4')<20e6 and (sim>=.8 or D>29)
    print(json.dumps({'name':name,'pass':ok,'seconds':D,'mb':round(os.path.getsize(name+'.mp4')/1e6,2),'voice_match':round(sim,2),'heard':q.result.text}))
