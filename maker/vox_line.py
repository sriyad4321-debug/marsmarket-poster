import json,voices,soundfile as sf,subprocess,os,re,difflib,sherpa_onnx
os.makedirs('vox2',exist_ok=True); d=voices.A+'/sherpa-onnx-whisper-small.en/small.en-'; R=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',num_threads=2)
L="How many basketballs fit inside the Empire State Building? Comment your guess before it's full!"; f=lambda z:re.sub('[^a-z0-9 ]','',z.lower()).split()
for v in json.load(open('voices.json')):
    x=voices.say(v,L); sf.write('vox2/t.wav',x,voices.SR); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','vox2/t.wav','-b:a','56k',f"vox2/{v['id']}.mp3"],check=True); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','vox2/t.wav','-ar','16000','vox2/u.wav'],check=True)
    y,s=sf.read('vox2/u.wav',dtype='float32'); q=R.create_stream(); q.accept_waveform(s,y); R.decode_stream(q); m=difflib.SequenceMatcher(None,f(L),f(q.result.text)).ratio(); print(v['id'],round(len(x)/voices.SR,1),round(m,2),'' if m>.95 else q.result.text)
