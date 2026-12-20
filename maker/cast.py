"""The MarsMarket stick guy. man(k,x,y,size,face,arm angle,holding,clock,lean,arm2)"""
from mm import *
def man(k,x,y,s=1,face='ok',arm=0,hold=None,t=0,lean=0,arm2=None,step=0,ink=None):
    wob=lambda i:4*math.sin(math.floor(t*8)*2.1+i); L=lambda p,c=None,w=22: stroke(k,p,ink or INK,w,out=INK if ink else None)
    with at(k,x,y,s,lean):
        for q in(-1,1): st=step*q*40*math.sin(t*14); L(P_curve([(0,40),(q*45+wob(1)+st,140),(q*80+st,270)]))
        L(P_curve([(0,-190),(wob(2),-80),(0,40)]))
        def limb(a): ax,ay=150*math.cos(a),-140+150*math.sin(a); L(P_curve([(0,-140),(ax*.5,ay*.5-80),(ax,ay)])); return ax,ay
        if arm2 is None: L(P_curve([(0,-140),(-80,-80+wob(3)),(-120,0)]))
        else: limb(arm2)
        ax,ay=limb(arm)
        if hold:
            with at(k,ax,ay,1,arm+(1.25 if hold=='club' else .2)):
                if hold=='club': shape(k,P_rr(-30,-9,330,18,9),hx('c9cfe0'),lw=8,sh=0); shape(k,P_rr(-34,-14,110,28,12),hx('3a3f66'),lw=8,sh=0); shape(k,P_curve([(285,-14),(350,-20),(366,34),(300,60),(280,20)],True),hx('9aa3bd'),lw=9,sh=0)
        shape(k,P_el(0,-300,122),lg(0,-420,0,-180,WHT,hx('dfe4f5')),lw=18,sh=.18)
        eye=lambda q,r,p=0: (shape(k,P_el(q*44,-322,r),WHT,lw=9,sh=0),shape(k,P_el(q*44+p,-320,r*.42),INK,out=None,sh=0))
        if face=='ok': [shape(k,P_el(q*40,-320,13),INK,out=None,sh=0) for q in(-1,1)]; stroke(k,P_curve([(-45,-270),(0,-242),(45,-270)]),INK,13)
        if face=='proud': [stroke(k,P_curve([(q*44-24,-318),(q*44,-340),(q*44+24,-318)]),INK,13) for q in(-1,1)]; shape(k,P_curve([(-50,-282),(0,-272),(50,-282),(0,-222)],True),hx('a3243f'),lw=9,sh=0)
        if face=='wow': [eye(q,36) for q in(-1,1)]; shape(k,P_el(0,-238,24,34),INK,out=None,sh=0)
        if face=='sad': [eye(q,28,-4) for q in(-1,1)]; stroke(k,P_curve([(-42,-238),(0,-262),(42,-238)]),INK,13); [stroke(k,P_poly([(q*70,-382),(q*28,-368)],False),INK,12) for q in(-1,1)]
        if face=='side': [eye(q,30,14) for q in(-1,1)]; stroke(k,P_poly([(-34,-250),(34,-254)],False),INK,13)
        if face=='cool': shape(k,P_poly([(-98,-352),(98,-352),(82,-300),(20,-296),(0,-330),(-20,-296),(-82,-300)]),INK,out=None,sh=0); stroke(k,P_curve([(-40,-255),(10,-238),(50,-268)]),INK,13)
        if face=='shut': [stroke(k,P_curve([(q*44-28,-322),(q*44,-304),(q*44+28,-322)]),INK,13) for q in(-1,1)]; stroke(k,P_poly([(-26,-250),(26,-250)],False),INK,13)
