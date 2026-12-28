"""KQ-02 analyst B: verify the panel reproduces BUILD.md counts and prereg_units.csv. Counts and sums only.
Educational only - not financial advice."""
import numpy as np, pandas as pd, os
from b_common import *

L = pd.read_csv(os.path.join(DATA, "lots.csv.gz"))
rows = []
def chk(name, got, want, tol=0):
    ok = abs(got - want) <= tol
    rows.append(dict(check=name, got=got, expected=want, ok=int(ok)))
    print(f"{'OK ' if ok else 'BAD'} {name}: got {got} expected {want}")
chk("raw rows", len(L), 47843)
L1 = L[L.dup == 0]
chk("lots counted once", len(L1), 47822)
chk("sessions", L1.date.nunique(), 57)
chk("first/last date ok", int(L1.date.min() == "2026-10-06" and L1.date.max() == "2026-12-24"), 1)
chk("locked-block rows (2024-11-01..2025-02-28)", int(((L.date >= "2024-11-01") & (L.date <= "2025-02-28")).sum()), 0)
A = L1[L1.graveyard == 0]; G = L1[L1.graveyard == 1]
chk("arena lots", len(A), 31831); chk("arena setups", A.setup.nunique(), 306)
chk("arena setup-days", A.groupby(["date", "setup"]).ngroups, 3424)
chk("arena total R", round(A.r.sum(), 1), -4479.3, 0.05)
pre = A[A.date <= "2026-12-01"]; post = A[A.date >= "2026-12-02"]
chk("arena PRE lots", len(pre), 24865); chk("arena PRE sessions", pre.date.nunique(), 40)
chk("arena PRE avg R", round(pre.r.mean(), 3), -0.173, 0.0005)
chk("arena PRE setup-days", pre.groupby(["date", "setup"]).ngroups, 2342)
chk("arena POST lots", len(post), 6966); chk("arena POST sessions", post.date.nunique(), 17)
chk("arena POST setups", post.setup.nunique(), 200); chk("arena POST total R (4-dp lot R sums to -188.75; BUILD prints -188.8)", round(post.r.sum(), 2), -188.8, 0.06)
chk("arena POST setup-days", post.groupby(["date", "setup"]).ngroups, 1082)
chk("arena POST long lots", int((post.side == "long").sum()), 3551)
chk("arena POST long R", round(post[post.side == "long"].r.sum(), 1), -264.5, 0.05)
chk("arena POST short R", round(post[post.side == "short"].r.sum(), 1), 75.7, 0.05)
chk("arena POST adj avg (beta)", round(post.r_adjb.mean(), 4), -0.0693, 0.00005)
chk("graveyard lots", len(G), 15991); chk("graveyard sessions", G.date.nunique(), 46)
chk("graveyard setups", G.setup.nunique(), 130); chk("graveyard setup-days", G.groupby(["date", "setup"]).ngroups, 1101)
chk("graveyard total R", round(G.r.sum(), 1), -2158.8, 0.05)
gp = G[G.date <= "2026-12-01"]; gq = G[G.date >= "2026-12-02"]
chk("graveyard PRE lots / sessions", len(gp) * 1000 + gp.date.nunique(), 12035 * 1000 + 29)
chk("graveyard POST lots / sessions", len(gq) * 1000 + gq.date.nunique(), 3956 * 1000 + 17)
chk("graveyard POST total R", round(gq.r.sum(), 1), -401.1, 0.05)
chk("r_adjb filled", int(L.r_adjb.notna().sum()), 47843)
# setup_day.csv agrees with lots
SD = pd.read_csv(os.path.join(DATA, "setup_day.csv"))
chk("setup_day rows", len(SD), 4525)
g = L1.groupby(["date", "setup", "graveyard"]).agg(n=("r", "size"), s=("r", "sum"), sa=("r_adjb", "sum")).reset_index()
m = SD.merge(g, on=["date", "setup", "graveyard"], how="outer")
chk("setup_day cells matched to lots", int(m.n.notna().sum() == len(SD) == len(g)), 1)
chk("setup_day n_lots diff", int((m.n_lots - m.n).abs().sum()), 0)
chk("setup_day max |sum_r diff|", round(float((m.sum_r - m.s).abs().max()), 3), 0, 0.0011)
chk("setup_day max |sum_r_adjb diff|", round(float((m.sum_r_adjb - m.sa).abs().max()), 3), 0, 0.0011)
# prereg units reproduced
U = pd.read_csv(os.path.join(DATA, "prereg_units.csv"))
bad = 0; nel = 0
for (pop, w), uu in U.groupby(["population", "window"]):
    Y = popwin(L, pop, w)
    for r in uu.itertuples():
        mk = unit_mask(Y, r.unit_class, r.unit); x = Y[mk]
        n, d, s = len(x), x.date.nunique(), x.setup.nunique()
        el = int(n >= 30 and d >= 15)
        nel += el
        bad += int((n, d, s, el) != (r.n_lots, r.active_sessions, r.n_setups, r.eligible))
chk("prereg unit-windows", len(U), 1308); chk("prereg units mismatching", bad, 0); chk("eligible unit-windows", nel, 340)
E = U[U.eligible == 1].groupby(["population", "window", "unit_class"]).size().unstack(fill_value=0)
print(E.to_string())
pd.DataFrame(rows).to_csv(os.path.join(RES, "b_verify.csv"), index=False)
print("ALL OK" if all(r["ok"] for r in rows) else "SOME BAD")
