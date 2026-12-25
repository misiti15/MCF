"""Skeptic 1 (reproduce): T3, screen v Live on the same symbol-days. Written before reading t3_live code. Never averages the two sources.
Educational only - not financial advice."""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd
OUT = Path(__file__).parent; sys.path.insert(0, str(OUT.parents[1] / "build"))
from panel import PANEL, SC, Panel
from mcf.research.generator.spec import Spec
D = OUT.parents[2] / "2026-12-24-A-seat-use/data"
f = pd.read_parquet(PANEL / "specs.parquet"); f = f[f.picked]
t = pd.read_csv(D / "trades.csv.gz"); t = t[t.setup.isin(set(f.name))]
ss = pd.read_csv(D / "setup_sessions.csv.gz", usecols=["setup", "date"]); first = ss[ss.setup.isin(set(f.name))].groupby("setup").date.min()
t = t.sort_values("entry_time").drop_duplicates(["setup", "symbol", "date"])
flag = pd.read_csv(PANEL / "days.csv", dtype=str, keep_default_na=False).set_index("date")["flag"]; clean = set(flag.index[flag == ""])
P = Panel(lambda d: d > "2026-10-07" and d in clean, subset=True); sym = pd.read_csv(PANEL / "syms.csv", keep_default_na=False).symbol.to_numpy()
rows = []
for r in f[f.name.isin(first.index)].itertuples():
    i = SC.spec_first_idx(P, Spec(r.side, r.window, r.geom, float(r.min_adv), [tuple(x) for x in json.loads(r.conds)]))
    x = P.lr8(r.side, r.geom, i); k = np.isfinite(x)
    rows.append(pd.DataFrame(dict(setup=r.name, side=r.side, geom=r.geom, date=P.days[P.day[i]], symbol=sym[P.sym_codes[i]], tod=P.a["tod"][i], screen=x))[k])
s = pd.concat(rows); s = s[s.date >= s.setup.map(first)]
L = t[t.date.isin(clean) & (t.date > "2026-10-07")]
m = s.merge(L[["setup", "date", "symbol", "r", "entry_time"]], on=["setup", "date", "symbol"])


def corr(a, side, dm=True):
    a = a.copy()
    if dm:
        for v in np.unique(side): a[side == v] -= a[side == v].mean(0)
    else: a = a - a.mean(0)
    return float((a[:, 0] * a[:, 1]).sum() / np.sqrt((a[:, 0] ** 2).sum() * (a[:, 1] ** 2).sum()))


def link(m, n=15):
    g = m.groupby(["setup", "side"]).agg(screen=("screen", "mean"), live=("r", "mean"), n=("r", "size")).reset_index(); g = g[g.n >= n]
    a, sd = g[["screen", "live"]].to_numpy(float), g.side.to_numpy(str); rng = np.random.default_rng(5)
    b = [corr(a[j], sd[j]) for j in (rng.integers(0, len(a), len(a)) for _ in range(4000))]
    return dict(setups=len(g), long=int((sd == "long").sum()), corr=corr(a, sd), lo=float(np.quantile(b, .025)), hi=float(np.quantile(b, .975)), corr_side_kept_in=corr(a, sd, False), bias_setup_avg=float((g.live - g.screen).mean()))


def rec(x, d):
    g = x.groupby(d).agg(["sum", "size", "mean"]).sort_values("sum", ascending=False); w = lambda k: float(g["sum"][k:].sum() / g["size"][k:].sum())
    return dict(avg=w(0), wo_best_day=w(1), wo_top2=w(2), best_day_share="n/a (total <= 0)" if x.sum() <= 0 else float(g["sum"].iloc[0] / x.sum()), day_t=float(g["mean"].mean() / g["mean"].std(ddof=1) * np.sqrt(len(g))))


mp = m[(m.r - m.screen).abs() > 5]
un = s.groupby(["setup", "date", "symbol"]).size()
q = lambda a, b: link(m[(m.date >= a) & (m.date <= b)])
def deflated(m):
    """same correlation after removing each day x side average from both sources (is it only market days?)"""
    x = m.copy()
    for c in ("screen", "r"): x[c] = x[c] - x.groupby(["date", "side"])[c].transform("mean")
    return link(x)
res = dict(matched=len(m), setups_any=int(m.setup.nunique()), days=int(m.date.nunique()), main=link(m), without_gap_over_5R=link(m[(m.r - m.screen).abs() <= 5]), day_side_average_removed=deflated(m),
           bias_live_minus_screen=float((m.r - m.screen).mean()), trade_corr=float(np.corrcoef(m.r, m.screen)[0, 1]), screen_signals=len(s), never_taken=1 - len(m) / len(s),
           live_trades=len(L), live_not_in_screen=1 - len(m) / len(L), live_matched=rec(m.r, m.date), screen_matched=rec(m.screen.astype(float), m.date), big_gaps=mp.drop(columns="tod").astype(str).to_dict("records"),
           before_1202=q("2026-10-08", "2026-12-01"), from_1202=q("2026-12-02", "2026-12-23"))
m.sort_values(["setup", "date", "symbol"]).to_csv(PANEL / "skeptic1_t3.csv", index=False)
j = OUT / "results.json"; old = json.loads(j.read_text()) if j.exists() else {}
old["t3_screen_v_live"] = res; j.write_text(json.dumps(old, indent=1, default=float)); print(json.dumps(res, indent=1, default=float))
