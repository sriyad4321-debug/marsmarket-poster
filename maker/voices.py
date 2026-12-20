"""The voice collection: every English voice in the free kit, plus our own character versions."""
import os,json,subprocess,re,difflib,numpy as np,soundfile as sf
from mm import voice,SR,A; import sherpa_onnx
N='Alloy Aoede Bella Heart Jessica Kore Nicole Nova River Sarah Sky Adam Echo Eric Fenrir Liam Michael Onyx Puck Santa Alice Emma Isabella Lily Daniel Fable George Lewis'.split()
K=lambda i:'American woman' if i<11 else 'American man' if i<20 else 'British woman' if i<24 else 'British man'
L="Bro hit a perfectly smooth golf ball. It flew about half as far!"
os.makedirs('vox',exist_ok=True); V=[dict(id=n.lower(),name=n,kind=K(i),sid=i,speed=1.08,fx='') for i,n in enumerate(N)]
p=lambda s:f"asetrate={SR}*{s},aresample={SR},atempo={1/s:.4f}"   # pitch moves, timing stays
V+=[dict(id='giant',name='The Giant',kind='Character',sid=17,speed=1.0,fx=p(.80)),dict(id='tiny',name='Tiny Guy',kind='Character',sid=18,speed=1.05,fx=p(1.38)),dict(id='hype',name='Hype Man',kind='Character',sid=14,speed=1.28,fx=p(1.05)),dict(id='trailer',name='Movie Trailer',kind='Character',sid=11,speed=.92,fx=p(.84)+',aecho=0.8:0.7:60:0.25'),dict(id='radio',name='Old Radio',kind='Character',sid=26,speed=1.05,fx='highpass=f=420,lowpass=f=2900,acompressor'),dict(id='robot',name='Friendly Robot',kind='Character',sid=0,speed=1.0,fx='aecho=0.8:0.88:12:0.5,'+p(.94)),dict(id='auntie',name='British Auntie',kind='Character',sid=20,speed=1.0,fx=p(1.10)),dict(id='whisper',name='Secret Whisper',kind='Character',sid=6,speed=.98,fx='highpass=f=160')]
def pitch(x):
    o=[]
    for i in range(0,len(x)-2048,1024):
        w=x[i:i+2048]; 
        if np.abs(w).mean()<.02: continue
        a=np.correlate(w,w,'full')[2047:]; lo,hi=int(SR/420),int(SR/65); j=lo+int(np.argmax(a[lo:hi])); 
        if a[j]>.45*a[0]: o.append(SR/j)
    return round(float(np.median(o))) if o else None
os.makedirs('vox',exist_ok=True)
def say(v,t): 
    x=voice(t,v['sid'],v['speed']); sf.write('vox/t.wav',x,SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','vox/t.wav','-af',(v['fx']+',' if v['fx'] else '')+'loudnorm=I=-16:TP=-1.5','-ar',str(SR),'-ac','1','vox/o.wav'],check=True); return sf.read('vox/o.wav',dtype='float32')[0]
if __name__=='__main__':
    d=A+'/sherpa-onnx-whisper-small.en/small.en-'; R=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',num_threads=2); f=lambda z:re.sub('[^a-z0-9 ]','',z.lower()).split()
    reel=[]
    for n,v in enumerate(V,1):
        x=say(v,L); sf.write('vox/o.wav',x,SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','vox/o.wav','-b:a','64k',f"vox/{v['id']}.mp3"],check=True); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','vox/o.wav','-ar','16000','vox/c.wav'],check=True); y=sf.read('vox/c.wav',dtype='float32')[0]; q=R.create_stream(); q.accept_waveform(16000,y); R.decode_stream(q)
        v.update(clear=round(100*difflib.SequenceMatcher(None,f(L),f(q.result.text)).ratio()),wpm=round(len(L.split())/(len(x)/SR)*60),hz=pitch(x)); print(v['name'],v['kind'],v['clear'],v['wpm'],v['hz'],'|',q.result.text if v['clear']<95 else ''); reel+=[voice(f"{n}. {v['name']}.",3,1.15),np.zeros(int(.15*SR)),x,np.zeros(int(.45*SR))]
    sf.write('vox/reel.wav',np.concatenate(reel),SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','vox/reel.wav','-b:a','96k','voice_collection.mp3'],check=True); json.dump(V,open('voices.json','w'),indent=1)
