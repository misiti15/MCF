from vlib import *; from pop import d as POP; import glob, gzip, subprocess
SG = pd.read_csv("/home/user/rs/research/explorer/2026-12-24-A-seat-use/data/signals_arena.csv.gz"); SG = SG[SG.account != "graveyard"]
k = SG.groupby(["date", "account", "setup", "symbol"]).size(); tot = no = 0; q = set(); from collections import Counter; cnt = Counter()
for f in glob.glob(str(S / "t2/quotes/*/quotes/*/*.gz")):
    p = f.split("/"); a, d = p[-4], p[-2]
    for l in gzip.open(f, "rt"):
        if l.strip(): z = json.loads(l); cnt[d, a, z["strat"], z["sym"]] += 1
print("quote rows", sum(cnt.values()), "journal rows", int(k.sum()), "keys with more quote rows than journal rows", sum(v > k.get(x, 0) for x, v in cnt.items()), "journal > quote", sum(v > cnt.get(x, 0) for x, v in k.items()))
sil = set(map(tuple, POP[POP.nosig][["date", "account", "setup"]].to_numpy())); print("quote rows on ANY silent setup-day", sum(v for x, v in cnt.items() if x[:3] in sil), "account-days", len({x[:2] for x in cnt}))
B = "55e2172f708e7812cc7db322fc078c3bad5001f0"; g = lambda c: dict((l.split("\t")[1], l.split()[2]) for l in subprocess.check_output(["git", "-C", "/home/user/MCF", "ls-tree", "-r", c], text=True).splitlines())
o, n = g(B), g("31f8c704"); m = [x for x in POP[POP.type == "lab"].module.unique()]; print("modules", len(m), "new", sum(x not in o for x in m), "modified", sum(x in o and o[x] != n[x] for x in m)); dirs = {os.path.dirname(x) for x in m}; print("other .py changed beside modules:", [x for x in n if x.endswith(".py") and os.path.dirname(x) in dirs and x in o and o[x] != n[x]][:10])
