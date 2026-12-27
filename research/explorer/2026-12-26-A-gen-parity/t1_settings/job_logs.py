"""T1/B1: job-log lines (GET only) that show seats built, load failures, halts, shock, kill, cache. Educational only — not financial advice."""
import json,os,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
S=os.environ.get("A11_S","/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad"); H=os.path.dirname(os.path.abspath(__file__))
gh=lambda p: subprocess.run(['gh','api',p],capture_output=True,text=True).stdout
runs=sorted({j['run'] for j in json.load(open(S+'/t1s/jobs.json')) if (j['steps'].get('Trade') or [None])[0]=='success'})
ids=[]
for r in runs:
    p=1
    while True:
        d=json.loads(gh(f'repos/misiti15/MCF/actions/runs/{r}/jobs?per_page=100&page={p}'))['jobs']
        ids+=[(j['id'],r,j['name'].split('(')[1].rstrip(')')) for j in d if '(' in j['name'] and any(s['name']=='Trade' and s['conclusion']=='success' for s in j['steps'])]
        if len(d)<100: break
        p+=1
ids=[i for i in ids if i[2]!='graveyard']; print(len(ids),'jobs')
RX=re.compile(r"setups snapshot|setups frozen|setup .* skipped - module|module failed|: \d+ symbols, until|SHOCK-V fired|KILL SWITCH|DATA STALE|DATA RESUMED|OUTAGE|restore:|restored \d+|fetch error|bars batch|Cache save failed|Cache saved|Cache restored from key: priors|Cache not found|adopted|position.mismatch|broker clock failed|slot ends|market closed|priority skipped|caps skipped|borrow list load|Traceback|setups enabled|::error|##\[error\]|shadow mode off|prep: universe|quote record failed|poll failed")
def one(i):
    t=gh(f'repos/misiti15/MCF/actions/jobs/{i[0]}/logs'); L=[l.split(' ',1) for l in t.splitlines()]
    out=[]
    for x in L:
        if len(x)==2 and RX.search(x[1]) and '\x1b[36;1m' not in x[1] and 'warning=' not in x[1]: out.append((x[0][:19],x[1][:400]))
    return dict(job=i[0],run=i[1],acct=i[2],n=len(L),lines=out)
with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,ids))
json.dump(R,open(S+'/t1s/joblines.json','w')); print(sum(r['n']<50 for r in R),'empty logs')
