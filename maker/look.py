"""Finish for every frame: warm light on the subject, soft glow, darker edges, fine grain, shake on hits and a fast blur between scenes. Captions are drawn after this, so they stay sharp.
make(..., mood='warm') is the default. Moods: warm (dark room, one warm light), cold (night, blue light), bright (daylight, gentle)."""
import cv2,numpy as np,math
W,H=1080,1920
MOOD={'warm':((1.05,1.0,.90),(.40,.36,.50),.34),'cold':((.94,1.0,1.08),(.30,.38,.58),.30),'bright':((1.02,1.01,.98),(.74,.72,.80),.18)}   # light colour, shadow colour (r,g,b), glow
_c={}
def _light(mood,cx,cy):
    k=(mood,round(cx/40),round(cy/40))
    if k not in _c:
        w,h=W//8,H//8; y,x=np.mgrid[0:h,0:w].astype(np.float32); r=np.sqrt(((x*8-cx)/760)**2+((y*8-cy)/980)**2); m=np.clip(1.12-r,0,1); m=(m*m*(3-2*m))[...,None]
        L,S,_=MOOD[mood]; a=np.float32(S[::-1])*(1-m)+np.float32(L[::-1])*m*1.10; a=np.clip(a,0,1.25); big=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC); big[300:520]=big[300:520]
        if len(_c)>60: _c.clear()
        _c[k]=np.clip(np.dstack([big,np.ones((H,W),np.float32)])*128,0,255).astype(np.uint8)
    return _c[k]
_g=[np.random.default_rng(i).normal(0,1.3,(H//2,W//2)).astype(np.float32) for i in range(4)]
_g=[cv2.resize(g,(W,H),interpolation=cv2.INTER_NEAREST) for g in _g]; GP=[cv2.merge([np.clip(g,0,255).astype(np.uint8)]*4) for g in _g]; GN=[cv2.merge([np.clip(-g,0,255).astype(np.uint8)]*4) for g in _g]
def finish(s,t,u,d,mood='warm',hits=(),first=False,last=False):
    """s: cairo surface. u seconds into the scene, d its length, hits: seconds of loud impacts in this scene"""
    s.flush(); a=np.ndarray((H,W,4),np.uint8,bytearray(0) if False else s.get_data()); f=a.copy()
    sway=40*math.sin(t*.7); f=cv2.multiply(f,_light(mood,W/2+sway,1120),scale=1/128)
    q=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA); hot=cv2.subtract(q,(190,190,190,0)); hot=cv2.GaussianBlur(hot,(0,0),14); f=cv2.addWeighted(f,1,cv2.resize(hot,(W,H)),MOOD[mood][2]*2.0,0)
    sh=sum(math.exp(-(u-h)*9)*(u>=h) for h in hits); 
    if sh>.03:
        dx,dy=26*sh*math.sin(u*71),22*sh*math.cos(u*83); f=cv2.warpAffine(f,np.float32([[1.03,0,dx-.015*W],[0,1.03,dy-.015*H]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    z=0 if first else max(0,1-u/.10); z=max(z,0 if last else max(0,1-(d-u)/.07))   # quick sideways blur hides the cut
    if z>.05: n=int(150*z)|1; f=cv2.resize(cv2.blur(cv2.resize(f,(W//2,H//2),interpolation=cv2.INTER_AREA),(max(1,n//2),1)),(W,H))
    i=int(t*12)%4; f=cv2.subtract(cv2.add(f,GP[i]),GN[i]); a[:]=f; s.mark_dirty()
