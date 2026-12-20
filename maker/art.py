"""MarsMarket art style 2: smooth shaded shapes, bright scenes, soft shadows, moving camera. All drawings are our own."""
from kit import *
def hx(s,a=1): s=s.lstrip('#'); return tuple(int(s[i:i+2],16)/255 for i in(0,2,4))+(a,)
INK=hx('1b1433'); WHT=hx('ffffff'); YEL=hx('ffd23f'); RED=hx('ff4d5e'); GRN=hx('2fd07f'); BLU=hx('3d8bff'); CREAM=hx('fff4dc')
def lite(c,k): return tuple(min(1,v+(1-v)*k) for v in c[:3])+(c[3],) if k>=0 else tuple(v*(1+k) for v in c[:3])+(c[3],)
def lg(x0,y0,x1,y1,*st):
    g=C.LinearGradient(x0,y0,x1,y1); [g.add_color_stop_rgba(i/(len(st)-1),*c) for i,c in enumerate(st)]; return g
def rg(x,y,r,*st,fx=None,fy=None):
    g=C.RadialGradient(x if fx is None else fx,y if fy is None else fy,0,x,y,r); [g.add_color_stop_rgba(i/(len(st)-1),*c) for i,c in enumerate(st)]; return g
# ---- paths (call inside shape)
def P_curve(pts,close=False):
    def f(c):
        n=len(pts); g=(lambda i:pts[i%n]) if close else (lambda i:pts[max(0,min(n-1,i))]); c.move_to(*pts[0])
        for i in range(n if close else n-1):
            a,b,d,e=g(i-1),g(i),g(i+1),g(i+2); c.curve_to(b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6,d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6,*d)
        if close: c.close_path()
    return f
def P_poly(pts,close=True):
    def f(c): c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; close and c.close_path()
    return f
def P_rr(x,y,w,h,r):
    r=min(r,w/2,h/2)
    def f(c):
        for a,b,q in((x+w-r,y+r,-90),(x+w-r,y+h-r,0),(x+r,y+h-r,90),(x+r,y+r,180)): c.arc(a,b,r,math.radians(q),math.radians(q+90))
        c.close_path()
    return f
def P_el(x,y,rx,ry=None,rot=0):
    def f(c): c.save(); c.translate(x,y); c.rotate(rot); c.scale(max(.01,rx),max(.01,ry or rx)); c.arc(0,0,1,0,7); c.restore()
    return f
def shape(k,path,fill,out=INK,lw=11,sh=.22,dx=14,dy=24):
    c=k.c
    if sh: c.save(); c.translate(dx,dy); c.new_path(); path(c); c.set_source_rgba(.07,.04,.18,sh); c.fill(); c.restore()
    c.new_path(); path(c); c.set_source(fill) if not isinstance(fill,tuple) else c.set_source_rgba(*fill)
    if out: c.fill_preserve(); c.set_source_rgba(*out); c.set_line_width(lw); c.stroke()
    else: c.fill()
def stroke(k,path,col,w=12,dash=None,off=0,out=None):
    c=k.c
    if out: c.new_path(); path(c); c.set_source_rgba(*out); c.set_line_width(w+14); c.stroke()
    c.new_path(); path(c); c.set_source_rgba(*col) if isinstance(col,tuple) else c.set_source(col); c.set_line_width(w); c.set_dash(dash or [],off); c.stroke(); c.set_dash([])
def shine(k,path,a=.35): k.c.new_path(); path(k.c); k.c.set_source_rgba(1,1,1,a); k.c.fill()
class clip:
    def __init__(s,k,path): s.k,s.p=k,path
    def __enter__(s): c=s.k.c; c.save(); c.new_path(); s.p(c); c.clip()
    def __exit__(s,*a): s.k.c.restore()
class at:   # move, scale, turn around a point
    def __init__(s,k,x,y,sc=1,rot=0): s.a=(k,x,y,sc,rot)
    def __enter__(s): k,x,y,sc,r=s.a; c=k.c; c.save(); c.translate(x,y); c.rotate(r); c.scale(max(.001,sc),max(.001,sc))
    def __exit__(s,*a): s.a[0].c.restore()
# ---- backgrounds
PAL={'blue':('2f6bff','7fd0ff'),'teal':('0fa3a3','9af0d0'),'purple':('6a3df0','c9a0ff'),'orange':('ff7a2f','ffd27a'),'pink':('f0467f','ffb3c7'),'green':('1fa85b','b9f27c'),'night':('1a1b5e','5a4fd0'),'yellow':('ffb31f','fff08a')}
def back(k,t,pal='blue',rays=True,floor=True):
    a,b=(hx(x) for x in PAL[pal]); c=k.c; c.set_source(rg(W/2,1050,1250,b,lite(a,.15),a)); c.paint()
    if rays:
        for i in range(12):
            q=i*math.pi/6+t*.10; c.new_path(); c.move_to(W/2,1050); c.arc(W/2,1050,1700,q,q+math.pi/12); c.close_path(); c.set_source_rgba(1,1,1,.07); c.fill()
    r=random.Random(5)
    for i in range(16):
        x=r.uniform(0,W); y=(r.uniform(0,H)-t*r.uniform(18,50))%H; s=r.uniform(5,16); c.new_path(); c.arc(x+12*math.sin(t+i),y,s,0,7); c.set_source_rgba(1,1,1,.20); c.fill()
    if floor: c.save(); c.translate(W/2,1660); c.scale(1,.2); c.new_path(); c.arc(0,0,700,0,7); c.set_source(rg(0,0,700,(.07,.04,.18,.34),(.07,.04,.18,0))); c.fill(); c.restore()
# ---- reusable props
def ring(k,x,y,r,u,col=YEL,w=16):
    p=ease(u/.35)
    if p>0: f=lambda c:c.arc(x,y,r+8*math.sin(u*7),-1.5,-1.5+6.3*p); stroke(k,f,col,w,out=INK)
def arrow(k,x0,y0,x1,y1,u,col=YEL,w=26):
    p=ease(u/.3)
    if p<=0: return
    b=14*math.sin(u*8); a=math.atan2(y1-y0,x1-x0); x1-=b*math.cos(a); y1-=b*math.sin(a); xe,ye=x0+(x1-x0)*p,y0+(y1-y0)*p
    with at(k,xe,ye,1,a): L=math.hypot(xe-x0,ye-y0); shape(k,P_poly([(-L,-w/2),(-62,-w/2),(-62,-w*1.5),(0,0),(-62,w*1.5),(-62,w/2),(-L,w/2)]),col,lw=10,dx=8,dy=14)
def cross(k,x,y,s,u):
    p=pop(u/.25)
    if p>0:
        with at(k,x,y,p):
            for r in(.785,-.785):
                with at(k,0,0,1,r): shape(k,P_rr(-s,-s*.17,2*s,s*.34,s*.1),RED,lw=10)
def tag(k,txt,x,y,size,u,bgc=YEL,fg=INK,rot=-.05):
    p=pop(u/.25)
    if p<=0: return
    k.c.select_font_face(k.font,0,1); k.c.set_font_size(size); w=k.c.text_extents(txt)[2]+size*.9
    with at(k,x,y,p,rot): shape(k,P_rr(-w/2,-size*.8,w,size*1.6,size*.4),bgc,lw=10); k.text(txt,0,0,size,fg[:3],maxw=2000)
def coin(k,x,y,r,rot=0):
    with at(k,x,y,1,rot):
        shape(k,P_el(0,0,r),rg(0,0,r,hx('fff3b0'),hx('ffc928'),hx('e89a0c'),fx=-r*.4,fy=-r*.4),lw=9); stroke(k,P_el(0,0,r*.74),hx('b87408'),5); k.text('$',0,0,r*1.05,hx('a86500')[:3])
def watch(k,x,y,r,t,chain=True):
    if chain: stroke(k,P_curve([(x,y-r*1.45),(x+r*.7,y-r*2.2),(x+r*1.9,y-r*2.0),(x+r*2.6,y-r*2.7)]),hx('ffc928'),r*.12,[1,r*.2],out=INK)
    stroke(k,P_el(x,y-r*1.28,r*.2),hx('ffc928'),r*.1,out=INK); shape(k,P_rr(x-r*.13,y-r*1.16,r*.26,r*.24,6),hx('e89a0c'),lw=8)
    shape(k,P_el(x,y,r),rg(x,y,r,hx('fff3b0'),hx('ffc928'),hx('d98a08'),fx=x-r*.4,fy=y-r*.5),lw=11); shape(k,P_el(x,y,r*.8),rg(x,y,r*.8,WHT,CREAM,hx('eadfc0')),out=hx('a86500'),lw=6,sh=0)
    for i in range(12):
        a=i*math.pi/6; l=.62 if i%3==0 else .68; stroke(k,P_poly([(x+r*l*math.cos(a),y+r*l*math.sin(a)),(x+r*.74*math.cos(a),y+r*.74*math.sin(a))],False),INK,r*(.06 if i%3==0 else .03))
    for q,l,w,col in((t*.5-1.2,.4,.085,INK),(t*3,.6,.05,INK),(t*9,.64,.02,RED)): stroke(k,P_poly([(x,y),(x+r*l*math.cos(q),y+r*l*math.sin(q))],False),col,r*w)
    shape(k,P_el(x,y,r*.06),INK,out=None,sh=0)
    with clip(k,P_el(x,y,r*.8)): shine(k,P_poly([(x-r,y-r*.1),(x+r*.1,y-r),(x+r*.45,y-r),(x-r,y+r*.35)]),.28)
_F=[(math.sqrt(max(0,1-(1-2*(i+.5)/170)**2))*math.cos(i*2.39996),1-2*(i+.5)/170,math.sqrt(max(0,1-(1-2*(i+.5)/170)**2))*math.sin(i*2.39996)) for i in range(170)]
def golfball(k,x,y,r,rot=0,dim=True,sh=.22):
    shape(k,P_el(x,y,r),rg(x,y,r,WHT,hx('eef1fb'),hx('a9b3d6'),fx=x-r*.4,fy=y-r*.45),lw=max(6,r*.045),sh=sh)
    if dim:
        a,b=math.cos(rot),math.sin(rot); q=r*.083
        for X,Y,Z in _F:
            px,pz=X*a+Z*b,Z*a-X*b
            if pz<.16: continue
            with at(k,x+px*r*.95,y+Y*r*.95,1,math.atan2(Y,px)): shape(k,P_el(0,0,max(1,q*pz),q),(.50,.56,.76,.62),out=None,sh=0); shape(k,P_el(q*.16,q*.1,max(1,q*pz*.74),q*.74),(.80,.84,.95,.9),out=None,sh=0)
    shine(k,P_el(x-r*.38,y-r*.48,r*.22,r*.13,-.6),.8)
_D=None
def denim():
    global _D
    if _D is None:
        s=C.ImageSurface(C.FORMAT_ARGB32,12,12); c=C.Context(s); c.set_line_width(2.2)
        for o in(-12,0,12): c.move_to(o,12); c.line_to(o+12,0); c.set_source_rgba(1,1,1,.10); c.stroke(); c.move_to(o+6,12); c.line_to(o+18,0); c.set_source_rgba(0,0,.2,.10); c.stroke()
        _D=C.SurfacePattern(s); _D.set_extend(C.EXTEND_REPEAT)
    return _D
def cloth(k,path,a='4f86d9',b='274f9c',y0=600,y1=1600,**kw):
    shape(k,path,lg(0,y0,0,y1,hx(a),hx(b)),**kw)
    with clip(k,path): k.c.set_source(denim()); k.c.paint()
def stitch(k,path,w=7): stroke(k,path,hx('ffb340'),w,[20,13])
