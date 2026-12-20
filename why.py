"""Why did a video do well or badly? Compares each post with our own other posts on the same app. Says what the numbers show, never why people felt it.
Numbers: skip = left in the first 3 seconds (Instagram). kept = average watch time / video length. love = likes, shares, saves and comments per 1,000 views."""
import json,os,statistics as S
from datetime import datetime,timedelta
L=lambda f,d:json.load(open(f)) if os.path.exists(f) else d
def seconds(raw,length):   # Instagram does not name the unit, so accept it only when it can be one of the two
    if raw is None or not length: return None
    return round(raw/1000,2) if raw>length*4 else round(float(raw),2)
def measure(k,p,v,hrs):
    n=p.get('views'); m={'hours':round(hrs,1),'views':n}; D=(v or {}).get('seconds'); raw=p.get('raw',{})
    if not n: return m
    app=k.rsplit('-',1)[1]; w=None
    if app=='instagram': w=seconds(p.get('watch_raw'),D); m['skip']=p.get('skip_rate')
    if app=='tiktok' and raw.get('averageTimeWatched',[0])[0]: w=raw['averageTimeWatched'][0]
    if app=='youtube' and p.get('watch'): w=p['watch'].get('averageViewDuration'); e=p['watch'].get('engagedViews'); t=p['watch'].get('views'); m['skip']=round(100*(1-e/t),1) if e is not None and t else None
    z=L('studio.json',{}).get(k,{})   # read by hand from YouTube Studio or TikTok Studio
    if z.get('swiped') is not None: m['skip']=z['swiped']
    if w and D: m['watch']=w; m['kept']=round(100*w/D,1)
    m['love']=round(1000*sum(p.get(x) or 0 for x in('likes','comments','shares','saved'))/n,1)
    return {a:b for a,b in m.items() if b is not None}
def drop(curve,v):
    """Biggest fall in the viewers' curve after the first 5%, and the scene on screen at that second."""
    if not curve or not v or len(curve)<20: return None
    D=v['seconds']; c=[(r[0]*D,r[1]) for r in curve]; i=max(range(5,len(c)-5),key=lambda i:c[i-3][1]-c[min(i+3,len(c)-1)][1]); t=c[i][0]
    s=next((s for s in reversed(v.get('scenes',[])) if t>=s[0]),None); return {'second':round(t,1),'lost':round(100*(c[i-3][1]-c[min(i+3,len(c)-1)][1]),1),'scene':s[1] if s else ''}
def run(now):
    st=L('stats.json',{}); log=L('log.json',{}); V0=L('scenes.json',{}); V={k:V0.get(k) or V0.get(k.rsplit('-',1)[0]) for k in log}; H=L('history.json',{}); out={}
    age=lambda k:(now-datetime.fromisoformat(log[k]['at'])).total_seconds()/3600
    for k,p in st.get('posts',{}).items():
        if k not in log or p.get('views') is None: continue
        h=H.setdefault(k,[]); a=round(age(k),1)
        if a<=24*30 and (not h or a-h[-1][0]>=(.8 if a<48 else 6)): h.append([a,p['views']])
        out[k]={'app':log[k]['app'],'video':k.rsplit('-',1)[0],'m':measure(k,p,V.get(k),a)}
        d=drop(p.get('curve'),V.get(k))
        if d: out[k]['drop']=d
    def at(k,t):   # views at the same age, so old and new videos are compared fairly
        h=[x for x in H.get(k,[])]; b=[x for x in h if x[0]<=t]; a=[x for x in h if x[0]>=t]
        if not a or a[0][0]-t>6: return None
        if not b: return None if a[0][0]-t>2 else a[0][1]
        (x,y),(X,Y)=b[-1],a[0]; return y if X==x else round(y+(Y-y)*(t-x)/(X-x))
    for k,o in out.items():
        m=o['m']; mates=[q for q in out if q!=k and out[q]['app']==o['app']]; say=[]; T=next((t for t in(48,24,12,6,3) if at(k,t) is not None and sum(at(q,t) is not None for q in mates)>=3),None)
        if T: x=at(k,T); mid=S.median([at(q,T) for q in mates if at(q,T) is not None]); o['views_at']={'hours':T,'this':x,'middle':mid}; o['level']='above' if x>1.5*mid else 'below' if x<mid/1.5 else 'normal'
        cmp={}
        for f,bad in(('skip',1),('kept',-1),('love',-1)):
            a=[out[q]['m'][f] for q in mates if out[q]['m'].get(f) is not None and out[q]['m'].get('views',0)>=100]
            if m.get(f) is None or len(a)<3 or m.get('views',0)<100: continue
            mid=S.median(a)
            if f=='love' and m['views']*max(mid,m[f])/1000<5: continue   # one or two likes prove nothing
            cmp[f]={'this':m[f],'middle':round(mid,1),'gap':round(bad*(m[f]-mid)/max(mid,1),2)}   # above 0 is worse than our middle
        o['compare']=cmp; worst=max((f for f in cmp if f!='love'),key=lambda f:cmp[f]['gap'],default=None); best=min(cmp,key=lambda f:cmp[f]['gap'],default=None)
        if worst and cmp[worst]['gap']>.12: o['weak']=worst
        if best and cmp[best]['gap']<-.12: o['strong']=best
        if not worst and cmp.get('love',{}).get('gap',0)>.3: o['weak']='love'
        o['early']=m['hours']<48
    json.dump({'checked':now.isoformat(timespec='seconds'),'posts':out},open('why.json','w'),indent=1,ensure_ascii=False); json.dump(H,open('history.json','w')); print('why.json saved',len(out)); return ['why.json','history.json']
