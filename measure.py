"""Reads a finished study, measures each cover picture, prints numbers only. No pictures are kept or shared."""
import json,os,cv2,numpy as np,pytesseract
S=json.load(open('out/study.json')); C=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
for r in S['yt']:
    p=f"out/t/{r['id']}.jpg"; f={}
    im=cv2.imread(p) if os.path.exists(p) else None
    if im is not None:
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); cols=np.where(g.max(0)>24)[0]; rows=np.where(g.max(1)>24)[0]
        if len(cols)>40 and len(rows)>40: im=im[rows[0]:rows[-1]+1,cols[0]:cols[-1]+1]
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); big=cv2.resize(g,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
        d=pytesseract.image_to_data(big,config='--psm 11',output_type=pytesseract.Output.DICT); words=[w for w,c in zip(d['text'],d['conf']) if float(c)>70 and sum(x.isalpha() for x in w)>=3]
        f={'w':im.shape[1],'h':im.shape[0],'text':len(words),'face':len(C.detectMultiScale(cv2.resize(g,None,fx=2,fy=2),1.1,6,minSize=(50,50))),'light':round(float(h[...,2].mean())/255,3),'color':round(float(h[...,1].mean())/255,3)}
    print('ROW'+json.dumps({k:r[k] for k in('id','area','from','title','views','likes','comments','seconds','subs','at')}|{'tags':r['desc'].count('#')+r['title'].count('#'),'img':f},ensure_ascii=False))
