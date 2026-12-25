"""B11 Live description (no verdict; no gate, filter or switch proposed, rule 26). LIVE arena trades (run_id 1 'paper', no Graveyard),
LR8 R (cost_r_lr8), identical signals across accounts counted once (loading and de-duplication as in B4 live_t6.py).
Per W15 k3 spike day since 2026-10-06: trades opened in the 2 hours from the trigger bar's close, side with / against the spike.
Day value = mean R of that day's trades. Baseline = same side, same clock window, on days without a spike in that index
(mean over those days of their day means). Run:
    B11_DATA=<bars> MCF_TRUNK=<MCF checkout> python t4_live.py <dir with <branch>.db journal copies>
Educational only - not financial advice."""
import os, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
import lib
sys.path.insert(0, os.environ["MCF_TRUNK"])
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402
J, FROM, WIN = Path(sys.argv[1]), "2026-10-06", 120
ERAS = (("10-06..11-11 (before LR8 booking)", FROM, "2026-11-11"), ("11-12..12-01 (LR8; burst brake 11-23)", "2026-11-12", "2026-12-01"),
        ("12-02..12-23 (ARENA)", "2026-12-02", "2026-12-23"))
EV, SES = {}, {}
for s in ("SPY", "QQQ"):
    b = lib.bars(s); e = lib.events(s, 15, 3, b); EV[s] = e[e.date >= FROM].set_index("date"); SES[s] = sorted(b.date[b.date >= FROM].unique())
P = []
for a, br in BRANCHES.items():
    if a == "graveyard": continue
    con = sqlite3.connect(f"file:{J / (br + '.db')}?mode=ro", uri=True)
    x = pd.read_sql("SELECT t.id, strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, exit_reason, shares, pnl,"
                    " pnl_adj, r_multiple, t.meta FROM trades t JOIN runs r ON r.id=t.run_id WHERE t.run_id=1 AND r.kind='paper' AND exit_time IS NOT NULL", con)
    con.close(); x["acct"] = a; P.append(x)
T = pd.concat(P, ignore_index=True)
et = pd.to_datetime(T.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
T["date"] = et.dt.strftime("%Y-%m-%d"); T["mins"] = et.dt.hour * 60 + et.dt.minute + et.dt.second / 60; T["hm"] = et.dt.strftime("%H:%M")
T = T[T.date.isin(SES["SPY"])].reset_index(drop=True); n0 = len(T); T["r"] = cost_r_lr8(T, load_config()).astype(float); nor = int(T.r.isna().sum())
T = T[T.r.notna()].drop_duplicates(["strategy", "symbol", "date", "hm", "side"])
print(f"Live trades {n0}, without R {nor}, after de-duplication {len(T)}, sessions {len(SES['SPY'])}")
print(T.groupby("acct").date.agg(["size", "min", "max", "nunique"]).to_string())
def pick(m, side): return T[(T.mins >= m) & (T.mins < m + WIN) & (T.side == side)].groupby("date").r
def table(sym):
    """One row per spike day and side; also the matrix of non-spike day means behind each row (for the bootstrap)."""
    E, non, rows, M = EV[sym], [d for d in SES[sym] if d not in EV[sym].index], [], {}
    for day, e in E.iterrows():
        for rel, side in (("with", e.dir), ("against", -e.dir)):
            g = pick(e.close_min, side); x = g.get_group(day) if day in g.groups else pd.Series(dtype=float); b = g.mean().reindex(non); M[day, rel] = b
            rows.append(dict(table="day", index=sym, cut=rel, day=day, trigger=f"{e.close_min // 60}:{e.close_min % 60:02d}", spike="up" if e.dir > 0 else "down",
                             spike_bp=e.move * 1e4, multiple=abs(e.z), side="long" if side > 0 else "short", trades=len(x), sum_r=x.sum(), event=x.mean(),
                             base=b.mean(), diff=x.mean() - b.mean(), base_days=int(b.notna().sum())))
    return pd.DataFrame(rows), pd.DataFrame(M), non
rng = np.random.default_rng(11)
def summ(sym, name, D, M):
    D = D[D.trades > 0]
    if not len(D): return dict(table="summary", index=sym, cut=name, days=0, trades=0)
    d, n, tot = D["diff"].to_numpy(), len(D), D.sum_r.sum(); t = lambda v: v.mean() / (v.std(ddof=1) / np.sqrt(n)) if n > 2 else np.nan
    A, a, bs = M[[(x, c) for x, c in zip(D.day, D.cut)]].to_numpy(), D.event.to_numpy(), []
    for _ in range(4000 if n > 2 else 0):                          # resample spike days and non-spike days
        i, j = rng.integers(0, n, n), rng.integers(0, len(A), len(A)); bs.append((a[i] - np.nanmean(A[j][:, i], axis=0)).mean())
    return dict(table="summary", index=sym, cut=name, days=n, trades=int(D.trades.sum()), sum_r=tot, event=a.mean(), event_t=t(a), base=D.base.mean(),
                base_days=int(np.isfinite(A).any(axis=1).sum()), diff=d.mean(), diff_t=t(d), boot_t=d.mean() / np.std(bs) if bs else np.nan,
                lo=np.percentile(bs, 2.5) if bs else np.nan, hi=np.percentile(bs, 97.5) if bs else np.nan,
                per_trade=tot / D.trades.sum(), event_wo_best=np.sort(a)[:-1].mean() if n > 1 else np.nan, diff_wo_best=np.sort(d)[:-1].mean() if n > 1 else np.nan,
                best_day=D.day.iloc[int(D.sum_r.to_numpy().argmax())], best_share=D.sum_r.max() / tot if tot > 0 else np.nan, green_days=int((a > 0).sum()))
OUT = []
for sym in ("SPY", "QQQ"):
    D, M, non = table(sym); R = []
    for c in ("with", "against"): R.append(summ(sym, c, D[D.cut == c], M))
    w = D.pivot(index="day", columns="cut", values=["event", "diff"]).dropna()
    for v in ("event", "diff"):
        q = (w[v]["with"] - w[v]["against"]).to_numpy(float)
        R.append(dict(table="summary", index=sym, cut=f"with minus against, same day ({'raw' if v == 'event' else 'each less its baseline'})", days=len(q), diff=q.mean(),
                      diff_t=q.mean() / (q.std(ddof=1) / np.sqrt(len(q))), diff_wo_best=np.sort(q)[:-1].mean()))
    if sym == "SPY":
        for u in ("up", "down"):
            for c in ("with", "against"): R.append(summ(sym, f"{c}, {u} spikes", D[(D.cut == c) & (D.spike == u)], M))
        for nm, lo, hi in ERAS:                                        # baseline from the same rule period only
            M2 = M[(M.index >= lo) & (M.index <= hi)]
            for c in ("with", "against"):
                q = D[(D.cut == c) & D.day.between(lo, hi)].copy(); q["base"] = [M2[(x, c)].mean() for x in q.day]; q["diff"] = q.event - q.base
                R.append(summ(sym, f"{c}, {nm}", q, M2))
    print(f"\n{sym}: {len(EV[sym])} spike days, {len(non)} non-spike days"); OUT += [pd.DataFrame(R), D]
    pd.set_option("display.width", 300, "display.max_columns", 40, "display.max_colwidth", 60)
    print(pd.DataFrame(R).drop(columns=["table", "index"]).round(3).to_string(index=False)); print(D.drop(columns=["table", "index"]).round(3).to_string(index=False))
pd.concat(OUT, ignore_index=True).round(4).to_csv(lib.RES + "/t4_live.csv", index=False)
