"""Check of record.py: exact 5-95% range by listing every combination (no random draws), separate code. Educational only."""
import itertools, math
import pandas as pd
D = pd.read_csv("../t2_sim/days.csv.gz"); D = D[D.version.isin(["R0", "S1-", "S1+", "S2-", "S2+", "S3-", "S3+"])]
S = pd.read_csv("setups.csv").set_index("setup"); n = bad = 0; worst = 0
def rec(day):
    T = sum(v[0] for v in day.values()); N = sum(v[1] for v in day.values()); b = max((v for v in day.values() if v[1]), key=lambda v: v[0])
    return (T / N, (T - b[0]) / (N - b[1]))
def q(v, p):
    v = sorted(v); return v[max(math.ceil(p * len(v) - 1e-9), 1) - 1]
for st, h in D.groupby("setup"):
    if st not in S.index: continue
    fix = {}; kn = []
    for (d, a), z in h.groupby(["date", "account"]):
        if z.changed.any(): kn.append((d, [(r.total_r, r.n_trades) for r in z[z.covered == 1].itertuples()]))
        else: f = fix.setdefault(d, [0, 0]); f[0] += z.live_total_r.iloc[0]; f[1] += z.live_n.iloc[0]
    if not kn or math.prod(len(k[1]) for k in kn) > 20000: continue
    out = []
    for c in itertools.product(*[k[1] for k in kn]):
        day = {d: list(v) for d, v in fix.items()}
        for (d, _), (t, m) in zip(kn, c): f = day.setdefault(d, [0, 0]); f[0] += t; f[1] += m
        out.append(rec(day))
    A, B = zip(*out); s = S.loc[st]; lo, hi, bl, bh = q(A, .05), q(A, .95), q(B, .05), q(B, .95)
    r = max(hi - s.avg_r, s.avg_r - lo, 0) / s.se; fl = (s.avg_r * (lo if s.avg_r > 0 else hi) < 0, s.avg_r_wo_best * (bl if s.avg_r_wo_best > 0 else bh) < 0)
    n += 1; worst = max(worst, abs(r - s.ratio)); e = ((r <= .25) != s.b2_pass) or fl != (s.flip_avg, s.flip_wo_best); bad += e
    if e or abs(r - s.ratio) > .02: print(st, round(r, 3), s.ratio, fl)
print("setups checked exactly", n, "of", (S.knife_days > 0).sum(), "with a knife day; pass/flip disagreements", bad, "; largest ratio gap", round(worst, 3))
