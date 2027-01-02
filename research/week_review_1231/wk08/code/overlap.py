"""WK-08 item 2: parent / Workbench-copy overlap, Live (journal run 1), sessions 2026-12-28..2026-12-31.
Entry = a submitted signal; identical = same session, symbol, side and decision bar (signals.info bar_time; the
minute of ts when bar_time is missing). Educational only - not financial advice."""
import json, re, sys
import pandas as pd
import res
LAB={"primary":"H","testing":"G","testing2":"A","explore1":"B","livelab":"C","testingd":"D","testinge":"E","testingf":"F","gen":"Gen","graveyard":"GY"}
D0,D1=sys.argv[1],sys.argv[2]
s=pd.concat([res.sig(a,D0,D1) for a in res.A])
s=s[s.status=="submitted"].copy()
def bt(r):
    try: b=json.loads(r['info'] or '{}').get('bar_time')
    except ValueError: b=None
    return str(b) if b else pd.Timestamp(r['ts']).strftime('%H%M')
s['bar']=s.apply(bt,axis=1)
s['key']=s.day+'|'+s.symbol+'|'+s.side.astype(str)+'|'+s.bar
s['sa']=s.strategy+' @'+s.account.map(LAB)
ent={k:set(g.key) for k,g in s.groupby('sa')}
lots={k:len(g) for k,g in s.groupby('sa')}
rows=[]
for c in sorted(ent):
    cid=c.split(' @')[0]
    m=re.match(r'^(.*)-WB\d+$',cid)
    if not m: continue
    for p in sorted(ent):
        pid=p.split(' @')[0]
        if pid!=m.group(1): continue
        inter=ent[c]&ent[p]
        days=sorted({k[:10] for k in inter})
        rows.append(dict(parent=p,copy=c,parent_entries=len(ent[p]),copy_entries=len(ent[c]),identical=len(inter),
             share_of_copy=round(len(inter)/len(ent[c]),3),share_of_parent=round(len(inter)/len(ent[p]),3),
             jaccard=round(len(inter)/len(ent[c]|ent[p]),3),same_account=p.split('@')[1]==c.split('@')[1],days_overlapping=len(days)))
o=pd.DataFrame(rows).sort_values(['share_of_copy','identical'],ascending=False)
o.to_csv(sys.argv[3],index=False)
print(o.to_string(index=False))
wb=[k for k in ent if re.search(r'-WB\d+ @',k)]
print('WB copies with entries:',len(wb),' with a live parent:',o['copy'].nunique())
