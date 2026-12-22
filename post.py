"""MarsMarket Poster. Posts queued videos to YouTube, Instagram and Threads through their official APIs. No extra packages needed.
queue.json : [{"id","page","app","file","title","text","at"}]   at = ISO time with zone
pages.json : {"base":"https://USER.github.io/REPO/","pages":{"things":{"youtube":"@handle","instagram":"handle","threads":"handle"}}}
Keys come only from GitHub secrets, e.g. YT_THINGS, IG_THINGS, TH_THINGS, YT_CLIENT_ID, YT_CLIENT_SECRET. Never put keys in these files."""
import json,os,sys,time,subprocess,urllib.request,urllib.parse,urllib.error
from datetime import datetime,timezone,timedelta
K=json.loads(os.environ.get('ALL_SECRETS') or '{}'); DRY='--dry' in sys.argv
B=lambda n,d:os.environ.get(n,d)
YT=B('YT_URL','https://www.googleapis.com'); YA=B('YA_URL','https://oauth2.googleapis.com'); IG=B('IG_URL','https://graph.instagram.com'); TH=B('TH_URL','https://graph.threads.net/v1.0'); FB=B('FB_URL','https://graph.facebook.com/v26.0'); IDS={}
WAIT=float(B('WAIT','10'))
class Stop(Exception): pass
def call(url,data=None,head=None,method=None,raw=False):
    if isinstance(data,dict): data=urllib.parse.urlencode(data).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(url,data,head or {},method=method),timeout=300) as r:
            return r if raw else json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e: raise Stop(f'{e.code} '+e.read().decode('utf8','replace')[:300])
    except (urllib.error.URLError,TimeoutError) as e: raise Stop(f'network: {e}')
def key(n):
    if not K.get(n): raise Stop(f'missing secret {n}')
    return K[n].strip()
same=lambda a,b:(a or '').lstrip('@').lower()==(b or '').lstrip('@').lower()!=''
def youtube(q,handle,_):
    t=call(YA+'/token',{'client_id':key('YT_CLIENT_ID'),'client_secret':key('YT_CLIENT_SECRET'),'refresh_token':key('YT_'+q['page'].upper()),'grant_type':'refresh_token'})['access_token']; h={'Authorization':'Bearer '+t}
    me=call(YT+'/youtube/v3/channels?part=snippet&mine=true',head=h).get('items') or [{}]; got=me[0].get('snippet',{}).get('customUrl')
    if not same(got,handle): raise Stop(f'wrong channel: key opens {got}, expected {handle}')
    body=json.dumps({'snippet':{'title':q['title'][:100],'description':q['text'],'categoryId':'27'},'status':{'privacyStatus':'public','selfDeclaredMadeForKids':False}}).encode(); data=open(q['file'],'rb').read()
    r=call(YT+'/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',body,{**h,'Content-Type':'application/json; charset=UTF-8','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':str(len(data))},'POST',raw=True)
    yield 'ready'
    v=call(r.headers['Location'],data,{**h,'Content-Type':'video/mp4'},'PUT'); p=v.get('status',{}).get('privacyStatus')
    note='' if p=='public' else f'YouTube set it to {p}'
    if q.get('thumb') and os.path.isfile(q['thumb']):   # owner, 2026-12-22: cover image for long videos
        try: call(YT+'/upload/youtube/v3/thumbnails/set?videoId='+v['id'],open(q['thumb'],'rb').read(),{**h,'Content-Type':'image/jpeg'},'POST')
        except Exception as x: note=(note+' Cover not set: '+str(x))[:300].strip()
    if q.get('hide'):   # owner, 2026-12-22: after the music-free copy is up, make the old copy with music private (not deleted)
        try: call(YT+'/youtube/v3/videos?part=status',json.dumps({'id':q['hide'],'status':{'privacyStatus':'private','selfDeclaredMadeForKids':False}}).encode(),{**h,'Content-Type':'application/json'},'PUT'); note=(note+' Old copy '+q['hide']+' made private.').strip()
        except Exception as x: note=(note+' Old copy '+q['hide']+' NOT hidden: '+str(x))[:300].strip()
    yield {'link':('https://youtube.com/watch?v=' if q.get('long') else 'https://youtube.com/shorts/')+v['id'],'note':note}
def meta(host,pre,make,publish,field):
    def go(q,handle,url):
        t=key(pre+q['page'].upper()); base=host; who='me'
        if pre=='IG_' and not t.startswith('IG'):   # Meta "Unified login" keys use graph.facebook.com and need the account number from pages.json
            base=FB; who=str(IDS.get(q['page'],{}).get('instagram') or '')
            if not who.isdigit(): raise Stop('add the Instagram account number to pages.json ids')
        me=call(f'{base}/{who}?fields=id,username&access_token='+urllib.parse.quote(t))
        if not same(me.get('username'),handle): raise Stop(f"wrong account: key opens {me.get('username')}, expected {handle}")
        u=me.get('user_id') or me['id']; c=call(f'{base}/{u}/{make}',{'media_type':'REELS' if pre=='IG_' else 'VIDEO','video_url':url,('caption' if pre=='IG_' else 'text'):q['text'],'access_token':t})['id']
        for _ in range(40):
            s=call(f'{base}/{c}?fields={field}&access_token='+urllib.parse.quote(t)).get(field)
            if s=='FINISHED': break
            if s in('ERROR','EXPIRED'): raise Stop(f'video rejected: {s}')
            time.sleep(WAIT)
        else: raise Stop('video took too long to process')
        yield 'ready'
        m=call(f'{base}/{u}/{publish}',{'creation_id':c,'access_token':t})['id']
        try: link=call(f'{base}/{m}?fields=permalink&access_token='+urllib.parse.quote(t)).get('permalink','')
        except Stop: link=''
        yield {'link':link,'note':''}
    return go
def buffer(query,var):
    d=call(B('BF_URL','https://api.buffer.com'),json.dumps({'query':query,'variables':var}).encode(),{'Content-Type':'application/json','Authorization':'Bearer '+key('BUFFER_KEY')},'POST')
    if d.get('errors'): raise Stop('buffer: '+str(d['errors'][0].get('message'))[:200])
    return d['data']
def tiktok(q,handle,url):   # through Buffer, an approved TikTok partner
    found=[c for o in buffer('query{account{organizations{id}}}',{})['account']['organizations'] for c in buffer('query($org:OrganizationId!){channels(input:{organizationId:$org}){id name service isDisconnected isLocked}}',{'org':o['id']})['channels'] if c['service']=='tiktok']
    ok=[c for c in found if same(c['name'],handle)]
    if not ok: raise Stop(f"wrong account: Buffer has {[c['name'] for c in found]}, expected {handle}")
    if ok[0]['isDisconnected'] or ok[0]['isLocked']: raise Stop('TikTok needs reconnecting in Buffer')
    yield 'ready'
    r=buffer('mutation($in:CreatePostInput!){createPost(input:$in){__typename ... on PostActionSuccess{post{id}} ... on MutationError{message}}}',{'in':{'channelId':ok[0]['id'],'text':q['text'],'schedulingType':'automatic','mode':'shareNow','assets':[{'video':{'url':url}}],'metadata':{'tiktok':{'isAiGenerated':True}}}})['createPost']
    if 'post' not in r: raise Stop(f"Buffer refused it: {r.get('message')}")
    for _ in range(40):
        p=buffer('query($in:PostInput!){post(input:$in){status externalLink error{message}}}',{'in':{'id':r['post']['id']}})['post']
        if p['status']=='sent': break
        if p['status']=='error': raise Stop('TikTok refused it: '+str((p.get('error') or {}).get('message')))
        time.sleep(WAIT)
    else: raise Stop('Buffer is still sending it')
    yield {'link':p.get('externalLink') or '','note':''}
SEND={'tiktok':tiktok,'youtube':youtube,'instagram':meta(IG,'IG_','media','media_publish','status_code'),'threads':meta(TH,'TH_','threads','threads_publish','status')}
def save(log):
    json.dump(log,open('log.json','w'),indent=1); commit(['log.json'],'posting log')
def commit(files,msg):
    if os.environ.get('GITHUB_ACTIONS'):
        for c in(['git','add',*files],['git','commit','-qm',msg],['git','pull','-q','--rebase'],['git','push','-q']): subprocess.run(c,check=c[1]!='commit')
def main():
    queue=json.load(open('queue.json')); P=json.load(open('pages.json')); IDS.update(P.get('ids',{})); log=json.load(open('log.json')) if os.path.exists('log.json') else {}; now=datetime.now(timezone.utc); used={}
    for k,v in log.items():
        if v['state'] in('posted','sending'): used[(v['page'],v['app'],v['at'][:10])]=used.get((v['page'],v['app'],v['at'][:10]),0)+1
        if v['state']=='sending': v['state']='check'; v['note']='Stopped while sending. Look at the app before trying again.'; save(log)
    for q in sorted(queue,key=lambda q:q['at']):
        at=datetime.fromisoformat(q['at']); old=log.get(q['id'],{})
        if old.get('state') in('posted','check','failed') or at>now: continue
        e={'page':q['page'],'app':q['app'],'at':now.isoformat(timespec='seconds'),'title':q['title']}; day=(q['page'],q['app'],e['at'][:10])
        if now-at>timedelta(hours=24): log[q['id']]={**e,'state':'failed','note':'More than a day late, not posted'}; save(log); continue
        if used.get(day,0)>=24:   # owner, 2026-12-21: one video an hour (was 9 a day)
            print('daily limit',q['id']); continue
        handle=P['pages'].get(q['page'],{}).get(q['app'])
        try:
            if not handle: raise Stop('this page has no username in pages.json')
            if q['app'] not in SEND: raise Stop('this app is not supported here')
            if q.get('src') and not os.path.isfile(q['file']):   # big files live in a GitHub release, fetched only when due
                os.makedirs(os.path.dirname(q['file']) or '.',exist_ok=True); urllib.request.urlretrieve(q['src'],q['file'])
            if not os.path.isfile(q['file']): raise Stop('video file missing')
            if DRY: print('would post',q['id'],'to',handle); continue
            g=SEND[q['app']](q,handle,P['base'].rstrip('/')+'/'+q['file']); next(g)
            log[q['id']]={**e,'state':'sending','note':''}; save(log)   # saved first, so a crash can never cause a double post
            try: r=next(g); log[q['id']]={**e,'state':'posted',**r}; used[day]=used.get(day,0)+1
            except Exception as x: log[q['id']]={**e,'state':'check','note':f'Unsure if it went out: {x}'[:300]}
        except Exception as x:
            n=old.get('tries',0)+1; log[q['id']]={**e,'state':'failed' if n>=3 else 'retry','tries':n,'note':str(x)[:300]}
        save(log); print(q['id'],log[q['id']]['state'],log[q['id']].get('note',''))
if __name__=='__main__':
    main()
    if not DRY and '--no-scout' not in sys.argv:
        try: import scout; scout.run()
        except Exception as e: print('scout skipped:',str(e)[:200])
