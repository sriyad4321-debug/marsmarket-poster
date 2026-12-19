"""Reads a finished study, measures each cover picture, prints numbers only. No pictures are kept or shared."""
import os; os.environ["OMP_THREAD_LIMIT"]="1"   # one reader per core, or they fight each other
import json,re,time,cv2,numpy as np,pytesseract
from concurrent.futures import ProcessPoolExecutor
C=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
def words(im):
    """text on the picture: try it as is, and as bright or yellow lettering on its own"""
    best=set(); b=cv2.resize(im,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC); h=cv2.cvtColor(b,cv2.COLOR_BGR2HSV)
    white=((h[...,1]<60)&(h[...,2]>205)); yel=((h[...,0]>18)&(h[...,0]<36)&(h[...,1]>110)&(h[...,2]>190)); g=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY)
    for v in(g,255-(white*255).astype('uint8'),255-((white|yel)*255).astype('uint8')):
        d=pytesseract.image_to_data(v,config='--psm 11',output_type=pytesseract.Output.DICT)
        w=[x.lower() for x,c in zip(d['text'],d['conf']) if float(c)>60 and re.fullmatch(r"[A-Za-z'’.,!?]{4,}",x)]
        if len(w)>len(best): best=set(w)
    return best
def row(r):
    p=f"out/t/{r['id']}.jpg"; f={}
    im=cv2.imread(p) if os.path.exists(p) else None
    if im is not None:
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); cols=np.where(g.max(0)>24)[0]; rows=np.where(g.max(1)>24)[0]
        if len(cols)>40 and len(rows)>40: im=im[rows[0]:rows[-1]+1,cols[0]:cols[-1]+1]
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
        f={'w':im.shape[1],'h':im.shape[0],'text':len(words(im)),'face':len(C.detectMultiScale(cv2.resize(g,None,fx=2,fy=2),1.1,6,minSize=(50,50))),'light':round(float(h[...,2].mean())/255,3),'color':round(float(h[...,1].mean())/255,3)}
    return ('ROW'+json.dumps({k:r[k] for k in('id','area','from','title','views','likes','comments','seconds','subs','at')}|{'tags':r['desc'].count('#')+r['title'].count('#'),'img':f},ensure_ascii=False))
if __name__=='__main__':
    cv2.setNumThreads(1); Y=json.load(open('out/study.json'))['yt']; t0=time.time()
    for r in Y: print('BASE'+json.dumps({k:r[k] for k in('id','area','from','title','views','likes','comments','seconds','subs','at')}|{'tags':r['desc'].count('#')+r['title'].count('#')},ensure_ascii=False),flush=True)
    # hits and ordinary videos in turn, so a short run still compares fairly
    h=[r for r in Y if r['from']=='hit' and os.path.exists(f"out/t/{r['id']}.jpg")]; p=[r for r in Y if r['from']!='hit' and os.path.exists(f"out/t/{r['id']}.jpg")]; L=[r for q in zip(h,p) for r in q]+h[len(p):]+p[len(h):]
    for i in range(0,len(L),16):
        if time.time()-t0>720: print('stopped early',i,'of',len(L)); break
        with ProcessPoolExecutor(4) as x:
            for l in x.map(row,L[i:i+16]): print(l,flush=True)
