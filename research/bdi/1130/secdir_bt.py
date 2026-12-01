"""SECDIR-1130: the MOVEHUNT_1127 K6 top-20 list traded in the direction of the stock's sector lead at 09:50 (rule fixed in
research/bdi/1130/SECDIR_PREREG.md before this was run; 1 config, lineage 15, bar 2.33). Reuses research/movehunt_1127/score.py
(load / add_rankers / trades / st / day_t) unchanged by import; the build is research/movehunt_1127/build.py unchanged.
Usage: python secdir_bt.py WORK (dir with days_t1.parquet / days_t2.parquet) -> secdir_bt_out.txt next to this file.
Educational only - not financial advice."""
import importlib.util, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; W = Path(sys.argv[1])
sys.argv = [sys.argv[0], str(W)]
spec = importlib.util.spec_from_file_location("mh", HERE.parents[1] / "movehunt_1127" / "score.py")
mh = importlib.util.module_from_spec(spec); spec.loader.exec_module(mh)          # main() is guarded; nothing scored here
SECT = ["XLK", "XLF", "XLE", "XLI", "XLV", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC", "XBI", "KRE", "SMH", "IGV", "GDX"]
THR, CMIN, BAR = 0.30, 0.30, 2.33
OUT = []
def say(*a): OUT.append(" ".join(str(x) for x in a)); print(OUT[-1], flush=True)

x = mh.load(); x, coef = mh.add_rankers(x)
say("K6 coef (FIT, refit as score.py):", coef)
# ---- sector map from the build's daily closes (all rows, before eligibility filtering)
raw = pd.concat([pd.read_parquet(W / "days_t1.parquet", columns=["symbol", "date", "d_close", "open", "p50"]),
                 pd.read_parquet(W / "days_t2.parquet", columns=["symbol", "date", "d_close", "open", "p50"])], ignore_index=True)
mh.no_locked(raw.date.unique())
C = raw.pivot_table(index="date", columns="symbol", values="d_close").sort_index()
C.index = pd.to_datetime(C.index)
RET = C.pct_change(fill_method=None)
RET[RET.index.to_series().diff().dt.days.fillna(0).to_numpy() > 7] = np.nan     # no return across the locked gap / era gap
def smap(month):
    a = pd.Timestamp(month + "-01"); w = RET[RET.index < a].tail(60)
    if len(w) < 40 or "SPY" not in w or w["SPY"].notna().sum() < 40: return {}
    w = w.loc[:, w.notna().sum() >= 40]
    sp = w["SPY"]; beta = w.apply(lambda c: c.cov(sp) / sp.var())
    res = w - np.outer(sp.fillna(0), beta.fillna(0)); E = [e for e in SECT if e in res]
    if not E: return {}
    cz = (res - res.mean()) / res.std(); ez = cz[E]
    cor = (cz.fillna(0).T @ ez.fillna(0)) / (len(w) - 1); best = cor.idxmax(axis=1); bc = cor.max(axis=1)
    return {s: (s if s in SECT else best[s]) for s in cor.index if s in SECT or bc[s] >= CMIN}
x["month"] = x.date.str[:7]; MAPS = {m: smap(m) for m in sorted(x.month.unique())}
x["etf"] = [MAPS[m].get(s) for m, s in zip(x.month, x.symbol)]
r20 = raw.assign(r20=raw.p50 / raw.open - 1).set_index(["date", "symbol"]).r20
spy20 = raw[raw.symbol == "SPY"].assign(r=lambda d: d.p50 / d.open - 1).set_index("date").r
x["L"] = [(r20.get((d, e), np.nan) - spy20.get(d, np.nan)) * 100 if isinstance(e, str) else np.nan for d, e in zip(x.date, x.etf)]
rk = x.groupby("date").K6.rank(ascending=False, method="first"); lst = x[rk <= 20].copy()
say(f"K6 top-20 rows {len(lst)}; mapped with an ETF bar {lst.L.notna().mean():.0%}; |L| >= {THR}: {(lst.L.abs() >= THR).mean():.0%}")
sel = lst[lst.L.abs() >= THR].copy(); sel["sd"] = np.sign(sel.L)
t1, t2 = mh.trades(sel, "s1"), mh.trades(sel, "s2")       # s1 side = D, s2 side = -D (index = sel rows)
key = ["date", "symbol"]
t1 = t1.join(sel[["sd", "etf", "L"]]); t2 = t2.join(sel[["sd", "etf", "L"]])
SEC = pd.concat([t1[t1.side == t1.sd].assign(leg="S1 with sector"), t2[t2.side == t2.sd].assign(leg="S2 with sector")])
ANT = pd.concat([t1[t1.side != t1.sd].assign(leg="S1 anti"), t2[t2.side != t2.sd].assign(leg="S2 anti")])
nses = x.groupby("per").date.nunique().to_dict()
res = {}
for nm, T in (("SECDIR", SEC), ("ANTI (control)", ANT)):
    for p in ("FIT", "CHECK", "T2"):
        q = T[T.per == p]
        for col in ("r_live", "r_lr8"):
            s = mh.st(q, col, nses.get(p, 1)); res[(nm, p, col)] = s
            say(f"{nm:15s} {p:5s} {col:6s} n {s.get('n')} avg {s.get('avg')} t_day {s.get('t_day')} w/o best {s.get('wo_best')} "
                f"best share {s.get('best_share')} gross {s.get('gross')} win {s.get('win')}")
for p in ("CHECK", "T2"):
    q = SEC[SEC.per == p]
    for lab, g in (("long", q[q.side > 0]), ("short", q[q.side < 0]), ("S1 leg", q[q.leg.str.startswith("S1")]), ("S2 leg", q[q.leg.str.startswith("S2")])):
        say(f"  SECDIR {p} {lab}: n {len(g)} avg {g.r_live.mean():+.4f}")
    say(f"  SECDIR {p} by ETF: " + ", ".join(f"{k} {v['count']}/{v['mean']:+.3f}" for k, v in q.groupby('etf').r_live.agg(['count', 'mean']).sort_values('mean').iterrows()))
# paired SECDIR - ANTI per day (same symbol-days: each selected row has exactly one with-sector and one anti trade when both exist)
def paired(p):
    a = SEC[SEC.per == p].set_index(key).r_live; b = ANT[ANT.per == p].set_index(key).r_live
    j = pd.concat([a.rename("a"), b.rename("b")], axis=1, join="inner")
    d = (j.a - j.b).groupby(level=0).mean()
    return float((j.a - j.b).mean()), mh.day_t(d.to_numpy()), len(j)
for p in ("FIT", "CHECK", "T2"):
    m, t, n = paired(p); res[("pair", p)] = (m, t); say(f"PAIRED {p}: SECDIR - ANTI {m:+.4f}R per trade (n {n}), day-t {t:.2f}")
c, t2s = res[("SECDIR", "CHECK", "r_live")], res[("SECDIR", "T2", "r_live")]
gates = {"CHECK avg>0 & t>=2.33": (c.get("avg") or -1) > 0 and (c.get("t_day") or 0) >= BAR,
         "T2 avg>0 & t>=1.5": (t2s.get("avg") or -1) > 0 and (t2s.get("t_day") or 0) >= 1.5,
         "CHECK w/o best>0 & share<50%": (c.get("wo_best") or -1) > 0 and (c.get("best_share") or 1) < 0.5,
         "paired CHECK >= +0.05 & t>=2": res[("pair", "CHECK")][0] >= 0.05 and res[("pair", "CHECK")][1] >= 2.0}
say("GATES " + "; ".join(f"{k}: {v}" for k, v in gates.items()))
say(f"PASS {all(gates.values())} | configs 1 (lineage 15)")
say("Educational only - not financial advice.")
(HERE / "secdir_bt_out.txt").write_text("\n".join(OUT) + "\n")
