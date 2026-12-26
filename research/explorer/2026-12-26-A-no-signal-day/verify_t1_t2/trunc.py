"""Live path minute by minute: the bars are cut at each minute, eligible() + signals() as the runner calls them (once per bucket, latest bar only).
Sample (seed 12): 36 silent setup-days called GATE OFF / NEVER TOGETHER / PATTERN ABSENT (12 each) x (all names within one stock condition short is not known here ->
40 closest = names with the most window bars passing in T1-free way: names Live journaled that day for any setup) + 25 random; plus all 15 MISSED days on their hit names.
The context table is the live one, built from the peers' bars cut at the same minute. usage: trunc.py PART OF"""
import sys; from vlib import *; from pop import d as POP; import mcf.strategies.setups as M, mcf.strategies.lab_context as LC
part, of = int(sys.argv[1]), int(sys.argv[2]); CL = pd.read_parquet(S / "classes.parquet"); T = pd.read_parquet(S / "hits.parquet"); SG = pd.read_csv("/home/user/rs/research/explorer/2026-12-24-A-seat-use/data/signals_arena.csv.gz")
R = pd.concat([CL[CL.cls.str.startswith(k)].sample(12, random_state=12) for k in "234"] + [CL[CL.cls.str.startswith("1")]]); R["key"] = R.date; days = sorted(R.date.unique())[part::of]; out = []
for d in days:
    pri = priors(d); day = daybars(d); rng = np.random.default_rng(12)
    for a, g in R[R.date == d].groupby("account"):
        cfg = cfg_of(a, d); st = strategies(cfg, list(g.setup)); cs, peers, _ = contexts(a, d, cfg, pri, day); by = {c.symbol: c for c in cs}; pk = {s: b.index.hour * 60 + b.index.minute for s, b in peers.items()}
        for r in g.itertuples():
            s = st[r.setup]; ok = [c.symbol for c in cs if c.avg_dollar_volume >= s.min_adv and (s.symbols is None or c.symbol in s.symbols)]
            if r.cls.startswith("1"): nm = sorted(set(T[(T.date == d) & (T.account == a) & (T.setup == r.setup)].symbol))
            else:
                j = set(SG[(SG.date == d)].symbol); near = sorted(j & set(ok)); nm = sorted(set(rng.permutation(near)[:35]) | set(rng.permutation(ok)[:25]))
            lo, hi = s.window or (950, 1500); lo = max(lo, 950); hi = min(hi, 1500, 1250 if d == "2026-12-24" else 1500); f = lambda t: t // 100 * 60 + t % 100; fire = []; ev = 0; seen = {}
            brcols = tuple(c for c in s.context if c in ("breadth", "breadth_open", "spy_fo", "qqq_fo", "qqq_vwap")); full = None
            for m in range(f(lo) - 1, f(hi) + 6):   # m = latest completed minute
                cut = None
                for n in nm:
                    c = by.get(n)
                    if c is None: continue
                    k = int(np.searchsorted(pk[n], m, side="right"))
                    if not k or pk[n][k - 1] != m: continue       # same bars as the minute before: nothing new
                    if not M.lab_decision_buckets(c.bars.index[:k]): continue
                    if brcols and cut is None:
                        px = {q: b.iloc[:int(np.searchsorted(pk[q], m, side="right"))] for q, b in peers.items()} if any(x.startswith("breadth") for x in brcols) else {q: peers[q].iloc[:int(np.searchsorted(pk[q], m, side="right"))] for q in ("SPY", "QQQ")}
                        cut = {q: b for q, b in px.items() if len(b)}
                    x = __import__("dataclasses").replace(c, bars=c.bars.iloc[:k], peers=cut or None, _cache={})
                    if not s.eligible(x): continue
                    b = s.decision_bucket(x)
                    if seen.get(n) == b: continue
                    seen[n] = b; ev += 1
                    if any(z.entry_type == "market" and z.bar_index == k - 1 for z in s.signals(x)): fire.append((n, m))
            t = T[(T.date == d) & (T.account == a) & (T.setup == r.setup)]; exp = sorted((z.symbol, z.tod) for z in t.itertuples() if z.emit and z.geom_ok)
            out.append(dict(date=d, account=a, setup=r.setup, cls=r.cls, names=len(nm), evals=ev, fires=str(fire), n_fires=len(fire), T1_emits=str(exp))); print(out[-1], flush=True)
pd.DataFrame(out).to_csv(W / f"trunc_{part}.csv", index=False)
