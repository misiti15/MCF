import subprocess,gzip,json,csv,io
have={l.split()[0] for l in open('../b1/objs.txt') if l.split()[1]=='blob'}
def g(*a): return subprocess.run(['git',*a],capture_output=True).stdout
A="primary testing testing2 gen graveyard livelab explore1 testingd testinge testingf".split()
W=('SPY','QQQ','IWM','DIA','TQQQ','SPXL','UPRO','SPUU')
for a in A:
    b='origin/mcf-data'+('' if a=='primary' else '-'+a)
    t=g('ls-tree','-r',b).decode().splitlines(); days={}
    if not t: print(a,'no ref'); continue
    for l in t:
        m,p=l.split('\t'); o=m.split()[2]
        if p in('universe.csv','status.json') or p.startswith('earnings/2026-12'):
            if o in have: print(a,'have',p)
        if p.startswith('polls/2026-12'): days.setdefault(p.split('/')[1],[]).append((p,o))
    for d,x in sorted(days.items()):
        y=[o for p,o in x if o in have]
        if not y: continue
        rows=[]
        for o in y: rows+=[json.loads(l) for l in gzip.decompress(g('cat-file','blob',o)).decode().splitlines()]
        rows.sort(key=lambda r:r['t']); seg=[]
        for r in rows:
            if not seg or seg[-1][1]!=r['n']: seg.append((r['t'],r['n'],r['none_n']))
        print(' ',a,d,len(y),'/',len(x),seg)
