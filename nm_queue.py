# Queue music-free copies (owner, Dec 22): new videos first, then reposts that hide the old copy with music.
# Usage: python3 nm_queue.py NAME=PATH ...   (NAME = the file name the old queue used, v/NAME.mp4)
import json, sys, shutil, datetime as d, os
CAP = 6            # most uploads a channel gets per day (Mr. WhatIf and Mr. Evolution were blocked after 10)
GAP = 3            # hours between two uploads on the same channel
Q = json.load(open('queue.json')); H = json.load(open('held.json')); L = json.load(open('log.json'))
now = d.datetime.now(d.timezone.utc)
def at(q): return d.datetime.fromisoformat(q['at'].replace('Z', '+00:00'))
def free(page):
    t = (now + d.timedelta(minutes=40)).replace(minute=30, second=0, microsecond=0)
    mine = [at(q) for q in Q if q['page'] == page and q['app'] == 'youtube' and at(q) > now - d.timedelta(hours=24)]
    while True:
        day = [x for x in mine if x.date() == t.date()]
        if len(day) < CAP and all(abs((x - t).total_seconds()) >= GAP * 3600 for x in mine): return t
        t += d.timedelta(hours=1)
added = []
pairs = [a.split('=', 1) for a in sys.argv[1:]]
olds = Q + H
for name, path in pairs:
    src = f'v/{name}.mp4'
    rows = [q for q in olds if q['file'] == src and q['app'] == 'youtube' and not q.get('long')]
    if not rows: print('no old entry for', name); continue
    seen = set()
    for q in rows:
        if q['page'] in seen: continue
        seen.add(q['page'])
        nid = q['id'] + '-nm'
        if any(x['id'] == nid for x in Q) or any(x.get('id') == nid for x in (H if isinstance(H, list) else H.values())) or nid in L: continue   # held or done: never re-add
        dst = f'v/{name}_nm.mp4'
        if not os.path.exists(dst): shutil.copy(path, dst)
        e = {k: v for k, v in q.items() if k in ('page', 'app', 'title', 'text')}
        e.update(id=nid, file=dst, at=free(q['page']).strftime('%Y-%m-%dT%H:%M:%SZ'))
        st = L.get(q['id'], {})
        link = st.get('link', '') if st.get('state') == 'posted' else ''
        if link: e['hide'] = link.rstrip('/').split('/')[-1].split('=')[-1]
        Q.append(e); added.append((e['at'], e['page'], nid, 'repost' if link else 'new'))
json.dump(Q, open('queue.json', 'w'), indent=1)
for a in sorted(added): print(*a)
print(len(added), 'queued')
