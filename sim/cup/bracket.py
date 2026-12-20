import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from cups import *
W,H=1080,1920; FB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'; FM='/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
EU=(70,130,255); US=(255,84,84); GOLD=(255,206,64)
def font(p,s): return ImageFont.truetype(p,s)
def fit(d,s,w,mx,p=FB):
    while mx>10 and d.textlength(s,font=font(p,mx))>w: mx-=1
    return font(p,mx)
def layout(c):
    n=len(c['seed']); top,bot=300,1720
    if n==16: X=[(24,276),(340,232),(612,212),(864,196)]; bh=66
    else: X=[(34,372),(440,300),(776,270)]; bh=104
    ys=[top+(bot-top)*(i+.5)/n for i in range(n)]; g=12 if n==16 else 26
    ys=[y+(g if i%2==0 else -g)*.5 for i,y in enumerate(ys)]; Y=[ys]
    while len(Y[-1])>2: Y.append([(Y[-1][i]+Y[-1][i+1])/2 for i in range(0,len(Y[-1]),2)])
    return X,Y,bh
def col(c,k,i,r):
    if c is CUP['stadium']: return EU if c['T'][k][2]=='EU' else US
    return EU if c['seed'].index(k)<4 else US
def base():
    k=np.linspace(0,1,H)[:,None,None]; a=np.broadcast_to(np.array([16,20,52])*(1-k)+np.array([40,14,48])*k,(H,W,3)).copy(); gx,gy=np.meshgrid(np.arange(W),np.arange(H)); a+=np.exp(-(((gx-900)/420)**2+((gy-1010)/420)**2))[...,None]*np.array([60,46,10]); return a.clip(0,255).astype('u1')
def draw(c,done=0,anim=None,title=None,sub=None,seeds=True):
    """done = matches already decided; anim = 0..1 progress of the newest result (match number done)"""
    im=Image.fromarray(base()); d=ImageDraw.Draw(im,'RGBA'); X,Y,bh=layout(c); R=rounds(c); O=order(c); dec=set(O[:done]); cur=O[done-1] if anim is not None and done else None; n=len(c['seed'])
    f=fit(d,title or c['title'],W-80,92); d.text((W/2,112),title or c['title'],font=f,fill=(255,255,255),anchor='mm'); s=sub or c['sub']; d.text((W/2,194),s,font=fit(d,s,W-120,40,FM),fill=(190,200,235),anchor='mm')
    if n==16: d.text((28,256),'EUROPE',font=font(FB,32),fill=EU,anchor='lm'); d.text((28,1764),'AMERICA (NFL)',font=font(FB,32),fill=US,anchor='lm')
    known={(0,i):k for i,k in enumerate(c['seed'])}
    for (r,i) in dec: 
        if (r,i)!=cur or (anim or 0)>=1: known[(r+1,i)]=R[r][i][2]
    last=len(R)
    # lines
    for r in range(len(Y)-1):
        for i in range(0,len(Y[r]),2):
            x0=X[r][0]+X[r][1]; x1=X[r+1][0]; m=(x0+x1)/2; w=known.get((r+1,i//2))
            for j in(0,1): 
                on=w is not None and known.get((r,i+j))==w; yy=Y[r][i+j]; cc=GOLD if on else (110,120,165); ww=6 if on else 3
                d.line([(x0,yy),(m,yy),(m,Y[r+1][i//2])],fill=cc,width=ww)
            d.line([(m,Y[r+1][i//2]),(x1,Y[r+1][i//2])],fill=GOLD if w else (110,120,165),width=6 if w else 3)
    r=len(Y)-1; cx=X[r][0]+X[r][1]/2; cy=(Y[r][0]+Y[r][1])/2; d.line([(cx,Y[r][0]),(cx,Y[r][1])],fill=(150,130,70),width=4)
    shown={k for (r,i) in dec for k in R[r][i][:2]}
    def box(x,y,w,k,cc,alpha=255,out=False,val=False,q='',glow=0):
        b=[x,y-bh/2,x+w,y+bh/2]
        if glow: d.rounded_rectangle([b[0]-8*glow,b[1]-8*glow,b[2]+8*glow,b[3]+8*glow],18,outline=GOLD+(255,),width=6)
        if k is None: d.rounded_rectangle(b,14,fill=(34,38,80),outline=(96,106,155),width=3); d.text((x+w/2,y),q,font=font(FB,30),fill=(120,130,180),anchor='mm'); return
        a=lambda u:tuple(int(v*(.38 if out else 1)+(26 if out else 0)) for v in u); d.rounded_rectangle(b,14,fill=a(tuple(int(v*.42) for v in cc)),outline=a(cc),width=4)
        nm=c['T'][k][0]
        if val:
            v=c['val'](k); t=f'{v:,.0f} seats' if n==16 else f'{v:.0f} million'; t=t if (seeds=='all' or k in shown) else (c['T'][k][2] if n!=16 else '')
            d.text((x+w/2,y-bh*.17 if t else y),nm,font=fit(d,nm,w-24,30 if n==16 else 36),fill=a((255,255,255)),anchor='mm'); t and d.text((x+w/2,y+bh*.26),t,font=font(FM,20 if n==16 else 27),fill=a((215,222,250)),anchor='mm')
        else: d.text((x+w/2,y),nm,font=fit(d,nm,w-20,28 if n==16 else 34),fill=a((255,255,255)),anchor='mm')
    lost={R[r][i][0] if R[r][i][2]==R[r][i][1] else R[r][i][1] for (r,i) in dec if (r,i)!=cur or (anim or 0)>=.5}
    for r in range(len(Y)):
        for i,y in enumerate(Y[r]):
            k=known.get((r,i)); lostat=k in lost and (r+1,i//2) not in known|{} or (k in lost)
            hot=cur and r==cur[0] and i//2==cur[1]
            box(X[r][0],y,X[r][1],k,col(c,k,i,r) if k else None,out=bool(k and lostat and not (known.get((r+1,i//2))==k)),val=r==0,q='?',glow=1 if hot and anim<1 and k==R[cur[0]][cur[1]][2] else 0)
    ch=known.get((last,0)); cw=250 if n==16 else 290; b=[min(cx-cw/2,W-cw-16),cy-70,min(cx-cw/2,W-cw-16)+cw,cy+70]; d.rounded_rectangle(b,22,fill=(92,70,12),outline=GOLD,width=6); mx=(b[0]+b[2])/2
    d.text((mx,cy-30),'CHAMPION',font=font(FB,30),fill=GOLD,anchor='mm'); nm=c['T'][ch][0] if ch else '?'; d.text((mx,cy+24),nm,font=fit(d,nm,cw-30,46),fill=(255,255,255),anchor='mm')
    if cur and anim<1:
        r,i=cur; w=R[r][i][2]; src=[j for j in(0,1) if known.get((r,2*i+j))==w][0]; p=max(0,min(1,(anim-.12)/.75)); p=p*p*(3-2*p)
        x0,y0,w0=X[r][0],Y[r][2*i+src],X[r][1]
        x1,y1,w1=(X[r+1][0],Y[r+1][i],X[r+1][1]) if r+1<len(Y) else (b[0],cy,cw)
        box(x0+(x1-x0)*p,y0+(y1-y0)*p,w0+(w1-w0)*p,w,col(c,w,0,0),glow=1)
    return np.array(im)[...,::-1].copy()
if __name__=='__main__':
    for n,c in CUP.items(): cv2.imwrite(f'{n}_cup_bracket.png',draw(c,0)); cv2.imwrite(f'{n}_cup_answers.png',draw(c,99,sub='SECRET: the real answers, for you only')); cv2.imwrite(f'{n}_mid.png',draw(c,3,.5))
