import json,subprocess
base='repos/misiti15/MCF/compare/'
P=[('2026-11-18','4b3ac0ac9','fb6de4bc1'),('2026-11-19','5fb3482f6','e6ed3e138'),('2026-11-20','09ddec863','54ec0a471'),('2026-11-23','fc7616fe4','ef8434d01'),('2026-11-24','430eef388','162a0cfe0'),('2026-11-30','d6fce65f4','c0b7b8c08'),('2026-12-02','55e2172f7','74475ad30'),('2026-12-03','11c3c1c9a','636f4ca16'),('2026-12-04','24733af0d','55accc7df'),('2026-12-08','698fdb896','d0fc93d08'),('2026-12-15','a28c433dd','94de2d91c'),('2026-12-21','c8249a3ed','48203276f'),('2026-12-22','ca52bd085','decafa46d')]
for d,a,b in P:
    r=subprocess.run(['gh','api',base+a+'...'+b],capture_output=True,text=True)
    try:
        x=json.loads(r.stdout); f=[y['filename'] for y in x['files']]
        k=[y for y in f if y.startswith(('mcf/','config/','pyproject','.github/workflows/trade')) and not y.startswith('mcf/report')]
        k2=[y for y in f if y.startswith('mcf/report')]
        print(d,a,b,'commits',x['total_commits'],'files',len(f),'live-path?',k,'report',k2, [y for y in f if 'footrace' in y or 'lane.json' in y])
    except Exception as e: print(d,r.stderr[:100],r.stdout[:100])
