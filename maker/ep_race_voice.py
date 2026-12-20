import json,voices,soundfile as sf
V={v['id']:v for v in json.load(open('voices.json'))}
L=["Which stadium fills up with soccer balls first?","Wembley, or Dallas? Comment now!","Both get the same number of balls.","Dallas is full! Three hundred forty million balls!","Wembley took four hundred sixty million!","Which stadiums should race next?"]
for i,t in enumerate(L): x=voices.say(V['trailer'],t); sf.write(f'sim/r{i}.wav',x,voices.SR); print(i,round(len(x)/voices.SR,2),t)
