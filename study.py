"""Reads public comments on a list of Shorts through the official YouTube API. No names, no accounts, nothing saved to the repository."""
import json,re,os,post as M,scout as S
os.makedirs('out/t',exist_ok=True); h={'Authorization':'Bearer '+S.token()}; n=bad=0
for v,kind in json.load(open('ids.json')):
    try: d=M.call(M.YT+'/youtube/v3/commentThreads?'+S.Q({'part':'snippet','videoId':v,'order':'relevance','maxResults':25,'textFormat':'plainText'}),head=h)
    except M.Stop as e:
        bad+=1
        if bad<3: print('COMERR',str(e)[:250])
        if bad>4 and not n: break
        continue
    n+=1; print('COM'+json.dumps({'id':v,'from':kind,'c':[[re.sub(r'@\S+|https?://\S+','',c['snippet']['topLevelComment']['snippet']['textDisplay'])[:140],c['snippet']['topLevelComment']['snippet']['likeCount']] for c in d.get('items',[])]},ensure_ascii=False),flush=True)
print('COMDONE',n,'read',bad,'not'); json.dump({'yt':[]},open('out/study.json','w'))
