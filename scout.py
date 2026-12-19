"""MarsMarket Scout: what is taking off on YouTube Shorts right now, and how our own posts are doing. Official APIs only, read only."""
import json,os,re,urllib.parse
from datetime import datetime,timezone,timedelta
import post as M
AREAS=['science facts','history facts','food','gaming','tech gadgets','psychology','animals','money','sports','how its made','life hacks','space','mystery','satisfying','did you know','travel']
Q=urllib.parse.urlencode
def secs(d):
    m=re.fullmatch(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?',d or ''); a=[int(x or 0) for x in m.groups()] if m else [0]*4; return a[0]*86400+a[1]*3600+a[2]*60+a[3]
def token(page='THINGS'): return M.call(M.YA+'/token',{'client_id':M.key('YT_CLIENT_ID'),'client_secret':M.key('YT_CLIENT_SECRET'),'refresh_token':M.key('YT_'+page),'grant_type':'refresh_token'})['access_token']
def english(s): 
    l=[c for c in s if c.isalpha()]; return len(l)>=6 and sum(c.isascii() for c in l)/len(l)>.95
def trends(h,now):
    found={}; errs=[]; since=(now-timedelta(hours=72)).strftime('%Y-%m-%dT%H:%M:%SZ')
    for a in AREAS:
        try:
            for it in M.call(M.YT+'/youtube/v3/search?'+Q({'part':'snippet','type':'video','q':a+' #shorts','videoDuration':'short','order':'viewCount','publishedAfter':since,'regionCode':'US','relevanceLanguage':'en','safeSearch':'strict','maxResults':50}),head=h).get('items',[]): found.setdefault(it['id']['videoId'],a)
        except M.Stop as e: errs.append(f'{a}: {e}'[:160])
    ids=list(found); rows=[]
    for i in range(0,len(ids),50):
        for v in M.call(M.YT+'/youtube/v3/videos?'+Q({'part':'snippet,statistics,contentDetails','id':','.join(ids[i:i+50])}),head=h).get('items',[]):
            s,t=v['snippet'],v['statistics']; d=secs(v['contentDetails'].get('duration')); lang=(s.get('defaultAudioLanguage') or s.get('defaultLanguage') or 'en')[:2]
            if not 0<d<=180 or lang!='en' or not english(s['title']): continue
            age=max(1,(now-datetime.fromisoformat(s['publishedAt'].replace('Z','+00:00'))).total_seconds()/3600); n=int(t.get('viewCount',0))
            rows.append({'id':v['id'],'area':found[v['id']],'title':s['title'],'channel':s['channelTitle'],'cid':s['channelId'],'views':n,'likes':int(t.get('likeCount',0)),'comments':int(t.get('commentCount',0)),'seconds':d,'hours':round(age,1),'per_hour':round(n/age),'tags':s.get('tags',[])[:8]})
    subs={}; c=list({r['cid'] for r in rows})
    for i in range(0,len(c),50):
        for x in M.call(M.YT+'/youtube/v3/channels?'+Q({'part':'statistics','id':','.join(c[i:i+50])}),head=h).get('items',[]): subs[x['id']]=int(x['statistics'].get('subscriberCount',0))
    for r in rows: r['subs']=subs.get(r.pop('cid'),0); r['reach']=round(r['views']/max(1000,r['subs']),1)   # views compared with channel size
    rows.sort(key=lambda r:-r['per_hour']); small=sorted([r for r in rows if r['subs']<100000 and r['views']>=20000],key=lambda r:-r['reach'])
    return {'checked':now.isoformat(timespec='seconds'),'window_hours':72,'videos_compared':len(rows),'searches':len(AREAS),'errors':errs,'fastest':rows[:60],'small_channel_breakouts':small[:30]}
def own(h,now):
    log=json.load(open('log.json')); P=json.load(open('pages.json')); out={'checked':now.isoformat(timespec='seconds'),'posts':{}}
    y={v['link'].rsplit('/',1)[-1]:k for k,v in log.items() if v['app']=='youtube' and v['state']=='posted' and v.get('link')}
    if y:
        for v in M.call(M.YT+'/youtube/v3/videos?'+Q({'part':'statistics,status','id':','.join(list(y)[-50:])}),head=h).get('items',[]):
            t=v['statistics']; out['posts'][y[v['id']]]={'views':int(t.get('viewCount',0)),'likes':int(t.get('likeCount',0)),'comments':int(t.get('commentCount',0)),'privacy':v['status']['privacyStatus']}
    links={v['link']:k for k,v in log.items() if v['app']=='instagram' and v.get('link')}
    for page,i in P.get('ids',{}).items():
        try:
            t=M.key('IG_'+page.upper()); base=M.IG if t.startswith('IG') else M.FB
            try: out.setdefault('instagram_can_post',{})[page]=bool(M.call(f"{base}/{i['instagram']}/content_publishing_limit?"+Q({'fields':'config,quota_usage','access_token':t})).get('data'))   # needs the posting permission, posts nothing
            except M.Stop as e: out.setdefault('instagram_can_post',{})[page]=re.sub(r'access_token=\S+','',str(e))[:200]
            for m in M.call(f"{base}/{i['instagram']}/media?"+Q({'fields':'id,permalink,like_count,comments_count','limit':50,'access_token':t})).get('data',[]):
                k=links.get(m.get('permalink'))
                if not k: continue
                r={'likes':m.get('like_count'),'comments':m.get('comments_count')}
                try: r['views']=M.call(f"{base}/{m['id']}/insights?"+Q({'metric':'views','access_token':t}))['data'][0]['values'][0]['value']
                except (M.Stop,KeyError,IndexError) as e: r['views_error']=re.sub(r'access_token=\S+','',str(e))[:260]
                out['posts'][k]=r
        except M.Stop as e: out['instagram_error']=str(e)[:160]
    tk={v['link'].split('?')[0].rsplit('/',1)[-1]:k for k,v in log.items() if v['app']=='tiktok' and v['state']=='posted' and v.get('link')}
    if tk:
        try:   # Buffer refreshes these about once a day
            for o in M.buffer('query{account{organizations{id}}}',{})['account']['organizations']:
                q='query($in:PostsInput!){posts(first:50,input:$in){edges{node{externalLink channelService metricsUpdatedAt metrics{type value}}}}}'
                for e in M.buffer(q,{'in':{'organizationId':o['id'],'filter':{'status':['sent']}}})['posts']['edges']:
                    n=e['node']; k=tk.get((n.get('externalLink') or '').split('?')[0].rsplit('/',1)[-1])
                    if not k: continue
                    u=n.get('metricsUpdatedAt')
                    if not u or datetime.fromisoformat(u.replace('Z','+00:00'))-datetime.fromisoformat(log[k]['at'])<timedelta(hours=1): out['posts'][k]={'waiting':'first count not in yet'}; continue   # zeros from the moment of posting are not real
                    m={x['type']:x['value'] for x in n.get('metrics') or []}; out['posts'][k]={a:int(m[b]) for a,b in (('views','views'),('likes','reactions'),('comments','comments'),('shares','shares')) if m.get(b) is not None}|{'updated':n.get('metricsUpdatedAt')}
        except Exception as e: out['tiktok_error']=str(e)[:200]
    out['v']=4
    return out
def fresh(f,hours,now):
    try: return now-datetime.fromisoformat(json.load(open(f))['checked'])<timedelta(hours=hours)
    except Exception: return False
def run():
    now=datetime.now(timezone.utc); a,b=fresh('trends.json',5.5,now),(fresh('stats.json',3,now) and json.load(open('stats.json')).get('v')==4)
    if a and b: return
    h={'Authorization':'Bearer '+token()}; done=[]
    for skip,f,fn in((a,'trends.json',trends),(b,'stats.json',own)):
        if skip: continue
        try: r=fn(h,now); json.dump(r,open(f,'w'),indent=1,ensure_ascii=False); done.append(f); print(f,'saved',r.get('videos_compared',len(r.get('posts',[]))),r.get('errors',''))
        except Exception as e: print(f,'failed',str(e)[:200])
    if done: M.commit(done,'trend and results check')
