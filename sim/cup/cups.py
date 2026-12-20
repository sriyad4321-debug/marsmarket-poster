# the two cups. Real numbers only; the place that holds more goes through.
B=.64/(.69**3/(6*3.14159265**2))/1e6   # million soccer balls per cubic metre (69 cm around, 64% packed)
F3=.0283168466
ST=dict( # name, seats, side, short spoken name, crowd colours (BGR), roof
 wem=('WEMBLEY',90000,'EU','Wembley',[(60,60,225),(245,245,245)],0), cam=('CAMP NOU',62652,'EU','Camp Nou',[(150,60,20),(60,30,170)],0),
 ber=('BERNABÉU',83186,'EU','the Bernabéu',[(250,250,250),(200,160,120)],1), old=('OLD TRAFFORD',74158,'EU','Old Trafford',[(40,40,215),(240,240,240)],0),
 dor=('DORTMUND',81365,'EU','Dortmund',[(0,220,255),(30,30,30)],0), all=('ALLIANZ ARENA',75024,'EU','the Allianz Arena',[(50,40,210),(245,245,245)],0),
 san=('SAN SIRO',75817,'EU','San Siro',[(40,40,210),(190,90,20)],0), tot=('TOTTENHAM',62850,'EU','Tottenham',[(240,240,240),(90,40,20)],0),
 met=('METLIFE',82500,'US','MetLife Stadium',[(150,60,20),(80,120,30)],0), sol=('SOLDIER FIELD',62500,'US','Soldier Field',[(70,35,15),(20,90,230)],0),
 att=('AT&T STADIUM',80000,'US','A T and T Stadium',[(120,60,20),(200,195,190)],1), sof=('SOFI STADIUM',70000,'US','So-Fi Stadium',[(190,90,20),(40,200,250)],1),
 lam=('LAMBEAU FIELD',81441,'US','Lambeau Field',[(50,90,30),(40,190,250)],0), arr=('ARROWHEAD',76416,'US','Arrowhead',[(50,30,210),(40,190,250)],0),
 mil=('MILE HIGH',76125,'US','Mile High',[(20,90,240),(90,40,20)],0), sup=('SUPERDOME',73208,'US','the Superdome',[(130,190,215),(30,30,30)],1))
BD=dict( # name, cubic metres
 vab=('NASA BUILDING',129428000*F3,'USA',"NASA's rocket building"), col=('COLOSSEUM',1.32e6,'ITALY','the Colosseum'),
 pyr=('GREAT PYRAMID',2.6e6,'EGYPT','the Great Pyramid'), emp=('EMPIRE STATE',37e6*F3,'USA','the Empire State Building'),
 nes=("BIRD'S NEST",3.0e6,'CHINA',"the Bird's Nest"), tok=('TOKYO DOME',1.24e6,'JAPAN','the Tokyo Dome'),
 pal=('PALACE OF PARLIAMENT',2.55e6,'ROMANIA','the Palace of Parliament'), pen=('THE PENTAGON',77015000*F3,'USA','the Pentagon'))
CUP=dict(stadium=dict(title='STADIUM CUP',sub='one soccer ball for every seat',T=ST,seed='wem cam ber old dor all san tot met sol att sof lam arr mil sup'.split(),val=lambda k:ST[k][1]),
 building=dict(title='WORLD BUILDING CUP',sub='how many soccer balls fill it?',T=BD,seed='vab col pyr emp nes tok pal pen'.split(),val=lambda k:BD[k][1]*B))
def rounds(c):  # list of rounds; each a list of (a,b,winner)
    s=c['seed']; R=[]
    while len(s)>1: r=[(s[i],s[i+1],max(s[i],s[i+1],key=c['val'])) for i in range(0,len(s),2)]; R.append(r); s=[m[2] for m in r]
    return R
def order(c):  # playing order: one half, then the other half, in turn
    o=[]
    for r,ms in enumerate(rounds(c)):
        h=len(ms)//2; idx=[x for p in zip(range(h),range(h,2*h)) for x in p] if h else [0]; o+=[(r,i) for i in idx]
    return o
RN={8:'LAST 16',4:'QUARTER-FINALS',2:'SEMI-FINALS',1:'THE FINAL'}
if __name__=='__main__':
    for n,c in CUP.items():
        print(n)
        for r,ms in enumerate(rounds(c)): print(' ',RN[len(ms)],[(a,round(c['val'](a)),b,round(c['val'](b)),'->',w) for a,b,w in ms])
