import json
from ep_season_voice import lines
P=["Pick one, and comment now!","Both get the same number of balls.","Last chance to pick!"]
S={
'nest':["Wembley, or the Bird's Nest? Which fills with soccer balls first?","Comment your pick now!","Both get the same number of balls.","The Bird's Nest is full! Three hundred forty six million!","Wembley took four hundred sixty million!","Which stadiums should race next?"],
'nola':["The Superdome, or Dallas Stadium? Which fills with soccer balls first?","Comment your pick now!","Both get the same number of balls.","Dallas is full!","The Superdome took four hundred eight million!","Which stadiums should race next?"],
'texas':["Dallas, or Houston? Which Texas stadium fills with soccer balls first?","Comment your pick now!","Both get the same number of balls.","Houston is full!","Dallas took three hundred forty million!","Which stadiums should race next?"],
'rome':["The Colosseum, or Wembley? Which fills with soccer balls first?","Pick one!","The Colosseum is full! One hundred fifty two million!","And Wembley was only a third full!","It takes three Colosseums to fill one Wembley!","Which old place should we fill next?"],
'canyon':["How many soccer balls would fill the Grand Canyon?","Comment your guess before it's full!","Two hundred forty trillion! And it's only half full.","Four hundred eighty trillion soccer balls!","If every person on Earth threw in one ball every second, it would still take about sixteen hours!"],
'pyramid':["How many soccer balls would fill the Great Pyramid?","Comment your guess before it's full!","One hundred fifty million! And it's only half full.","About three hundred million soccer balls!","What should we fill next?"],
'titanic':["How many soccer balls would fit inside the Titanic?","Comment your guess before it's full!","Seven and a half million! And it's only half full.","Just over fifteen million soccer balls!","What should we fill next?"],
}
D={k:lines(k+'_',v) for k,v in S.items()}; json.dump(D,open('sim/season_voice.json','w'))
for k,v in D.items(): print(k,[round(x,1) for x in v])
