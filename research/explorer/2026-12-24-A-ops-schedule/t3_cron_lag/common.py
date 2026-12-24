"""T3 shared: slots from the cron lines live on the default branch, scheduled runs, and the matching rules."""
import json,bisect,collections,datetime as dt,os
HERE=os.path.dirname(os.path.abspath(__file__))
RAW="/tmp/claude-0/-home-user-MCF/97712e3b-2813-5d1c-a216-a305a07e7acf/scratchpad/raw/"
U=dt.timezone.utc; ET=dt.timezone(dt.timedelta(hours=-5)); H=3600
NM={"options_watch":"options-watch"}
def ts(*a): return int(dt.datetime(*a,tzinfo=U).timestamp())
T0=ts(2026,11,1); T1=ts(2026,12,24,5)          # slots 11-01 .. 12-23 ET days
def rng(s):
    o=[]
    for p in s.split(","):
        st=1
        if "/" in p: p,st=p.split("/"); st=int(st)
        a,b=(p.split("-")+[p])[:2] if "-" in p else (p,p)
        o+=range(int(a),int(b)+1,st)
    return set(o)
def expand(c,a,b):
    m,h,_,_,w=c.split(); w=rng(w); o=[]
    d=a-a%86400
    while d<b:
        if dt.datetime.fromtimestamp(d,U).isoweekday()%7 in w:
            o+=[d+x*H+y*60 for x in rng(h) for y in rng(m) if a<=d+x*H+y*60<b]
        d+=86400
    return sorted(o)
def load():
    hist=json.load(open(HERE+"/cron_history.json")); S={}     # (workflow,line)->slots
    for f,v in hist.items():
        for i,x in enumerate(v):
            a=max(T0,x["from_utc"]); b=v[i+1]["from_utc"] if i+1<len(v) else T1
            b=min(b,T1)
            for c in x["cron"]:
                if a<b:
                    c2=c.replace("13-20","13-21") if f=="watchdog" else c
                    S.setdefault((NM.get(f,f),c2),[]).extend(expand(c,a,b))  # the 13-20 -> 13-21 edit (11-11) stays one line
    R=[]
    for r in json.load(open(RAW+"runs.json")):
        if r["event"]=="schedule":
            R.append(dict(id=r["id"],wf=r["name"],t=int(dt.datetime.strptime(r["created_at"],"%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=U).timestamp()),concl=r["conclusion"]))
    return S,sorted(R,key=lambda r:r["t"])
def e(t): return dt.datetime.fromtimestamp(t,ET)
def day(t): return e(t).date().isoformat()
def match(S,R):
    """adds to each run: near = nearest earlier slot (any line of the workflow);
    est = one-pending-fire-per-line model: a line holds ONE waiting fire; oldest waiting fire goes first; after it lands the
    line waits for its first slot after the landing time (slots in between are swallowed)."""
    W=collections.defaultdict(list)
    for (w,c),s in S.items(): W[w].append((c,s))
    for r in R:
        al=sorted({x for c,s in W[r["wf"]] for x in s}); i=bisect.bisect_right(al,r["t"])-1
        r["near"]=al[i] if i>=0 else None
    left={}
    for w,L in W.items():
        ptr={c:0 for c,_ in L}; D=dict(L)
        for r in [r for r in R if r["wf"]==w]:
            cand=[(D[c][ptr[c]],c) for c in ptr if ptr[c]<len(D[c]) and D[c][ptr[c]]<=r["t"]]
            if not cand: r["est"]=None; r["line"]=None; continue
            s,c=min(cand); r["est"]=s; r["line"]=c; ptr[c]=bisect.bisect_right(D[c],r["t"])
        left[w]={c:(e(D[c][ptr[c]]).isoformat() if ptr[c]<len(D[c]) else None) for c in ptr}
    return left
