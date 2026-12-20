import json,voices,soundfile as sf,numpy as np
V={v['id']:v for v in json.load(open('voices.json'))}
L=["How many basketballs fit inside the Empire State Building?","Comment your guess before it's full!","Forty seven million! And it's only half full.","Last chance to guess!","About ninety four million basketballs!","Which place should we fill next?"]
for i,t in enumerate(L):
    x=voices.say(V['hype'],t); sf.write(f'sim/v{i}.wav',x,voices.SR); print(i,round(len(x)/voices.SR,2),t)
