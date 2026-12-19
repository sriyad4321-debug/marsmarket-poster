"""MarsMarket study: hits compared with ordinary videos. Official YouTube and Instagram APIs only, read only. Started by hand."""
import json,os,re,urllib.request,concurrent.futures as cf
from datetime import datetime,timezone,timedelta
import post as M, scout as S
os.makedirs('out/t',exist_ok=True); now=datetime.now(timezone.utc); f=lambda d:(now-timedelta(days=d)).strftime('%Y-%m-%dT%H:%M:%SZ')
def yt():
    h={'Authorization':'Bearer '+S.token()}; got={}; errs=[]
    for a in S.AREAS:
        for kind,o in(('hit','viewCount'),('plain','date')):
            try:
                # same topic and same days for both groups, so age and subject cannot explain the gap
                for it in M.call(M.YT+'/youtube/v3/search?'+S.Q({'part':'snippet','type':'video','q':a+' #shorts','videoDuration':'short','order':o,'publishedAfter':f(7),'publishedBefore':f(3),'regionCode':'US','relevanceLanguage':'en','safeSearch':'strict','maxResults':50}),head=h).get('items',[]): got.setdefault(it['id']['videoId'],(a,kind))
            except M.Stop as e: errs.append(f'{a} {kind}: {e}'[:140])
    ids=list(got); rows=[]
    for i in range(0,len(ids),50):
        for v in M.call(M.YT+'/youtube/v3/videos?'+S.Q({'part':'snippet,statistics,contentDetails','id':','.join(ids[i:i+50])}),head=h).get('items',[]):
            s,t=v['snippet'],v['statistics']; d=S.secs(v['contentDetails'].get('duration')); lang=(s.get('defaultAudioLanguage') or s.get('defaultLanguage') or 'en')[:2]
            if not 0<d<=180 or lang!='en' or not S.english(s['title']): continue
            rows.append({'id':v['id'],'area':got[v['id']][0],'from':got[v['id']][1],'title':s['title'],'desc':s.get('description','')[:300],'cid':s['channelId'],'views':int(t.get('viewCount',0)),'likes':int(t['likeCount']) if 'likeCount' in t else None,'comments':int(t['commentCount']) if 'commentCount' in t else None,'seconds':d,'at':s['publishedAt'],'thumb':(s['thumbnails'].get('high') or s['thumbnails']['default'])['url']})
    subs={}; c=list({r['cid'] for r in rows})
    for i in range(0,len(c),50):
        for x in M.call(M.YT+'/youtube/v3/channels?'+S.Q({'part':'statistics','id':','.join(c[i:i+50])}),head=h).get('items',[]): subs[x['id']]=int(x['statistics'].get('subscriberCount',0))
    for r in rows: r['subs']=subs.get(r.pop('cid'),0)
    return rows,errs
H='nasa natgeo zackdfilms howstuffworks science sciencealert scienceofficial discovery smithsonianmagazine history bbcearth bbcnews ladbible unilad 9gag buzzfeedtasty tasty foodinsider insider techinsider wired theverge ted kurzgesagt_official mentalfloss didyouknowfacts factsweird facts 5.min.crafts brightside.official thedodo'.split()
def ig():
    P=json.load(open('pages.json')); me=P['ids']['things']['instagram']; t=M.key('IG_THINGS'); out={}; errs=[]
    for u in H:
        for extra in(',view_count',''):
            try:
                b=M.call(f"{M.FB}/{me}?"+S.Q({'fields':f'business_discovery.username({u}){{username,followers_count,media.limit(60){{caption,like_count,comments_count,media_type,media_product_type,permalink,timestamp{extra}}}}}','access_token':t}))['business_discovery']
                out[u]={'followers':b.get('followers_count'),'media':b.get('media',{}).get('data',[])}; break
            except M.Stop as e: last=str(e)
        else: errs.append((u,re.sub(r'access_token=\S+','',last)[:160]))
    return out,errs
R={'checked':now.isoformat()}
for n,g in(('yt',yt),('ig',ig)):
    try: R[n],R[n+'_errors']=g()
    except Exception as e: R[n]=None; R[n+'_errors']=str(e)[:200]
json.dump(R,open('out/study.json','w'),ensure_ascii=False)
Y=R['yt'] or []; hits=sorted([r for r in Y if r['from']=='hit'],key=lambda r:-r['views'])[:120]; plain=[r for r in Y if r['from']=='plain'][:120]
def get(r):
    try: open(f"out/t/{r['id']}.jpg",'wb').write(urllib.request.urlopen(r['thumb'],timeout=30).read())
    except Exception: pass
with cf.ThreadPoolExecutor(8) as x: list(x.map(get,hits+plain))
print(len(Y),'youtube',R['yt_errors'],'| instagram',len(R['ig'] or {}),R['ig_errors'],'| pictures',len(os.listdir('out/t')))
