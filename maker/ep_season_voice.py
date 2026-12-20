import json,voices,soundfile as sf,sys
V={v['id']:v for v in json.load(open('voices.json'))}
def lines(tag,L,vid='trailer'):
    r=[]
    for i,t in enumerate(L): x=voices.say(V[vid],t); sf.write(f'sim/{tag}{i}.wav',x,voices.SR); r.append(len(x)/voices.SR)
    return r
