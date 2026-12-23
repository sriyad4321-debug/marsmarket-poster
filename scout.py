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
PER_RUN,PER_DAY=4,88   # YouTube allows 100 searches a day, the rest is kept free
def market(h,now):
    """Round the clock watch: each run refreshes the topics that were checked longest ago, and remembers how fast each video is growing."""
    try: old=json.load(open('trends.json'))
    except Exception: old={}
    day=now.strftime('%Y-%m-%d'); used=old.get('used',{}); used=used if used.get('day')==day else {'day':day,'n':0}
    seen=old.get('area_checked',{}); rows={r['id']:r for r in old.get('rows',[]) if r.get('area') in AREAS}; errs=[]
    todo=sorted(AREAS,key=lambda a:seen.get(a,''))[:max(0,min(len(AREAS) if not seen else PER_RUN,PER_DAY-used['n']))]
    found={}; since=(now-timedelta(hours=72)).strftime('%Y-%m-%dT%H:%M:%SZ')
    for a in todo:
        used['n']+=1
        try:
            for it in M.call(M.YT+'/youtube/v3/search?'+Q({'part':'snippet','type':'video','q':a+' #shorts','videoDuration':'short','order':'viewCount','publishedAfter':since,'regionCode':'US','relevanceLanguage':'en','safeSearch':'strict','maxResults':50}),head=h).get('items',[]): found.setdefault(it['id']['videoId'],a)
            seen[a]=now.isoformat(timespec='seconds')
        except M.Stop as e: errs.append(f'{a}: {e}'[:160])
    ids=list({**{i:r['area'] for i,r in rows.items()},**found}); area={**{i:r['area'] for i,r in rows.items()},**found}; new={}; cid={}
    for i in range(0,len(ids),50):
        for v in M.call(M.YT+'/youtube/v3/videos?'+Q({'part':'snippet,statistics,contentDetails','id':','.join(ids[i:i+50])}),head=h).get('items',[]):
            s,t=v['snippet'],v['statistics']; d=secs(v['contentDetails'].get('duration')); lang=(s.get('defaultAudioLanguage') or s.get('defaultLanguage') or 'en')[:2]
            if not 0<d<=180 or lang!='en' or not english(s['title']): continue
            age=max(1,(now-datetime.fromisoformat(s['publishedAt'].replace('Z','+00:00'))).total_seconds()/3600)
            if age>96: continue
            n=int(t.get('viewCount',0)); r={'id':v['id'],'area':area[v['id']],'title':s['title'],'channel':s['channelTitle'],'views':n,'likes':int(t.get('likeCount',0)),'comments':int(t.get('commentCount',0)),'seconds':d,'hours':round(age,1),'per_hour':round(n/age),'tags':s.get('tags',[])[:8],'at':now.isoformat(timespec='seconds')}
            p=rows.get(v['id'])
            if p and p.get('at'):
                gap=(now-datetime.fromisoformat(p['at'])).total_seconds()/3600
                if gap>=.75: r['now_per_hour']=round(max(0,n-p['views'])/gap)   # real growth between two checks
                else: r={**r,'at':p['at'],**({'now_per_hour':p['now_per_hour']} if 'now_per_hour' in p else {})}; r['views']=p['views']
                r['subs']=p.get('subs',0)
            else: cid[v['id']]=s['channelId']
            new[v['id']]=r
    subs={}; c=list(set(cid.values()))
    for i in range(0,len(c),50):
        for x in M.call(M.YT+'/youtube/v3/channels?'+Q({'part':'statistics','id':','.join(c[i:i+50])}),head=h).get('items',[]): subs[x['id']]=int(x['statistics'].get('subscriberCount',0))
    for i,r in new.items():
        if i in cid: r['subs']=subs.get(cid[i],0)
        r['reach']=round(r['views']/max(1000,r['subs']),1)   # views compared with channel size
    R=sorted(new.values(),key=lambda r:-r['per_hour']); keep=R[:400]
    small=sorted([r for r in R if r['subs']<100000 and r['views']>=20000],key=lambda r:-r['reach']); hot=sorted([r for r in R if r.get('now_per_hour')],key=lambda r:-r['now_per_hour'])
    mid=lambda x:sorted(x)[len(x)//2] if x else 0
    areas={a:{'videos':len(x),'middle_per_hour':mid([r['per_hour'] for r in x]),'small_channel_hits':sum(r['subs']<100000 and r['views']>=100000 for r in x)} for a in AREAS for x in [[r for r in R if r['area']==a]]}
    return {'checked':now.isoformat(timespec='seconds'),'window_hours':96,'videos_compared':len(R),'searches':len(todo),'searched':todo,'used':used,'errors':errs,'area_checked':seen,'areas':areas,'fastest':R[:60],'growing_now':hot[:40],'small_channel_breakouts':small[:30],'rows':keep}
def own(h,now):
    log=json.load(open('log.json')); P=json.load(open('pages.json')); out={'checked':now.isoformat(timespec='seconds'),'posts':{}}
    y={v['link'].rsplit('/',1)[-1]:k for k,v in log.items() if v['app']=='youtube' and v['state']=='posted' and v.get('link')}
    if y:
        ids=list(y); items=[]
        for i in range(0,len(ids),50): items+=M.call(M.YT+'/youtube/v3/videos?'+Q({'part':'statistics,status,contentDetails','id':','.join(ids[i:i+50])}),head=h).get('items',[])   # every post, 50 per call (was only the last 50)
        for v in items:
            t=v['statistics']; out['posts'][y[v['id']]]={'views':int(t.get('viewCount',0)),'likes':int(t.get('likeCount',0)),'comments':int(t.get('commentCount',0)),'privacy':v['status']['privacyStatus'],'upload':v['status'].get('uploadStatus'),**{a:v['status'][a] for a in('rejectionReason','failureReason') if v['status'].get(a)},**({'blocked':v['contentDetails']['regionRestriction']} if v['contentDetails'].get('regionRestriction') else {})}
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
                for x in ('views','reach','ig_reels_avg_watch_time','reels_skip_rate','shares','saved','reposts'):   # one by one, so one refused number never hides the rest
                    try:
                        d=M.call(f"{base}/{m['id']}/insights?"+Q({'metric':x,'access_token':t})).get('data') or [{}]; n=(d[0].get('values') or [{}])[0].get('value',d[0].get('total_value',{}).get('value'))
                        if n is not None: r[{'ig_reels_avg_watch_time':'watch_raw','reels_skip_rate':'skip_rate'}.get(x,x)]=n
                    except M.Stop as e: r.setdefault('refused',{})[x]=re.sub(r'access_token=\S+','',str(e))[:160]
                out['posts'][k]=r
        except M.Stop as e: out['instagram_error']=str(e)[:160]
    tk={v['link'].split('?')[0].rsplit('/',1)[-1]:k for k,v in log.items() if v['app']=='tiktok' and v['state']=='posted' and v.get('link')}
    if tk:
        try:   # Buffer refreshes these about once a day
            for o in M.buffer('query{account{organizations{id}}}',{})['account']['organizations']:
                q='query($in:PostsInput!){posts(first:50,input:$in){edges{node{externalLink channelService metricsUpdatedAt metrics{type value unit}}}}}'
                for e in M.buffer(q,{'in':{'organizationId':o['id'],'filter':{'status':['sent']}}})['posts']['edges']:
                    n=e['node']; k=tk.get((n.get('externalLink') or '').split('?')[0].rsplit('/',1)[-1])
                    if not k: continue
                    u=n.get('metricsUpdatedAt')
                    if not u or datetime.fromisoformat(u.replace('Z','+00:00'))-datetime.fromisoformat(log[k]['at'])<timedelta(hours=1): out['posts'][k]={'waiting':'first count not in yet'}; continue   # zeros from the moment of posting are not real
                    m={x['type']:x['value'] for x in n.get('metrics') or []}; out['posts'][k]={a:int(m[b]) for a,b in (('views','views'),('likes','reactions'),('comments','comments'),('shares','shares')) if m.get(b) is not None}|{'updated':n.get('metricsUpdatedAt'),'raw':{x['type']:[x['value'],x.get('unit')] for x in n.get('metrics') or []}}
        except Exception as e: out['tiktok_error']=str(e)[:200]
    out['followers']={}
    try: out['followers']['youtube']=int(M.call(M.YT+'/youtube/v3/channels?'+Q({'part':'statistics','mine':'true'}),head=h)['items'][0]['statistics'].get('subscriberCount',0))
    except Exception as e: print('subscribers not read',str(e)[:120])
    for page,i in P.get('ids',{}).items():
        try: t=M.key('IG_'+page.upper()); out['followers']['instagram']=M.call(f"{M.IG if t.startswith('IG') else M.FB}/{i['instagram']}?"+Q({'fields':'followers_count','access_token':t}))['followers_count']
        except Exception as e: print('followers not read',re.sub(r'access_token=\S+','',str(e))[:120])
    try: analytics(h,log,out)
    except Exception as e: out['youtube_watch_error']=re.sub(r'ya29\S+','',str(e))[:260]
    out['v']=8
    return out
def analytics(h,log,out):
    """How long people keep watching on YouTube. Needs the read-only analytics permission. Google fills this in a day or more later."""
    YA='https://youtubeanalytics.googleapis.com/v2/reports?'; end=datetime.now(timezone.utc).strftime('%Y-%m-%d')
    for k,v in log.items():
        if v['app']!='youtube' or v['state']!='posted' or k not in out['posts']: continue
        i=v['link'].rsplit('/',1)[-1]; b={'ids':'channel==MINE','startDate':v['at'][:10],'endDate':end,'filters':'video=='+i}; r=M.call(YA+Q({**b,'metrics':'views,engagedViews,averageViewDuration,averageViewPercentage,shares,subscribersGained'}),head=h)
        if r.get('rows'): out['posts'][k]['watch']=dict(zip([c['name'] for c in r['columnHeaders']],r['rows'][0]))
        c=M.call(YA+Q({**b,'metrics':'audienceWatchRatio,relativeRetentionPerformance','dimensions':'elapsedVideoTimeRatio'}),head=h)
        if c.get('rows'): out['posts'][k]['curve']=[[round(x,3) for x in q] for q in c['rows']]
    out['youtube_watch_ok']=True
def fresh(f,hours,now):
    try: return now-datetime.fromisoformat(json.load(open(f))['checked'])<timedelta(hours=hours)
    except Exception: return False
def totals(st):
    t={'youtube':None,'instagram':None,'tiktok':None}
    for k,p in st['posts'].items():
        a=next((x for x in ('youtube','instagram','tiktok') if x in k.split('-')),k.rsplit('-',1)[1])   # ids can end in -nm
        if p.get('views') is not None: t[a]=(t.get(a) or 0)+p['views']
    return t
def growth(now):
    """Total views per app over time, one point per check, for the graph in MarsMarket."""
    try: g=json.load(open('growth.json'))
    except Exception: g={'points':[]}
    st=json.load(open('stats.json')); t=totals(st); g['points'].append([st['checked'][:16]+'Z',t['youtube'],t['instagram'],t['tiktok']]); p=g['points']
    if len(p)>300:   # keep every point of the last 4 days, then one a day
        cut=(now-timedelta(days=4)).strftime('%Y-%m-%dT%H:%MZ'); day={x[0][:10]:x for x in p if x[0]<cut}; p=[day[d] for d in sorted(day)]+[x for x in p if x[0]>=cut]
    g['points']=p; g['followers']=st.get('followers',{}); json.dump(g,open('growth.json','w')); return ['growth.json']
def connections(now):
    """Read only: which channel does each YouTube key open? Writes no keys."""
    out={}
    for page,a in P_pages().items():
        if not a.get('youtube'): continue
        try:
            t=token(page.upper()); me=(M.call(M.YT+'/youtube/v3/channels?'+Q({'part':'snippet,statistics','mine':'true'}),head={'Authorization':'Bearer '+t}).get('items') or [{}])[0]; got=me.get('snippet',{}).get('customUrl')
            out[page]={'ok':M.same(got,a['youtube']),'opens':got,'expected':a['youtube'],'subscribers':me.get('statistics',{}).get('subscriberCount')}
        except Exception as e: out[page]={'ok':False,'expected':a['youtube'],'problem':re.sub(r'\S{40,}','...',str(e))[:160]}
    try: old=json.load(open('connections.json'))
    except Exception: old=None
    print('connections',out)
    if out!=old: json.dump(out,open('connections.json','w'),indent=1); return ['connections.json']
    return []
def P_pages(): return json.load(open('pages.json'))['pages']
def run():
    now=datetime.now(timezone.utc); h={'Authorization':'Bearer '+token()}; done=[]
    old=fresh('stats.json',.9,now) and json.load(open('stats.json')).get('v')==8
    for skip,f,fn in((fresh('trends.json',.9,now),'trends.json',market),(old,'stats.json',own)):
        if skip: continue
        try: r=fn(h,now); json.dump(r,open(f,'w'),indent=1,ensure_ascii=False); done.append(f); print(f,'saved',r.get('videos_compared',len(r.get('posts',[]))),r.get('errors',''))
        except Exception as e: print(f,'failed',str(e)[:200])
    if 'stats.json' in done:
        try: done+=growth(now)
        except Exception as e: print('growth skipped:',str(e)[:200])
        try: import why; done+=why.run(now)
        except Exception as e: print('why skipped:',str(e)[:200])
    try: done+=connections(now)
    except Exception as e: print('connections skipped',str(e)[:120])
    if done: M.commit(done,'market and results check')
