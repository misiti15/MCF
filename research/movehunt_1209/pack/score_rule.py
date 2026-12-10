"""Score a candidate big-move rule with the EXISTING E2 2-year screen harness (lab frames + mcf.research.gates.lab_trades:
entry at the decision-bar close, lab exits t1s1/t05s1/t1s05/t05s05 in units of 0.25 x daily ATR, production LR8-basis costs
with the time-of-day entry multiplier, one trade per symbol-day = first qualifying bar). No new simulator (ENG1-A).
Engine label: "2-year screen (E2 lab frames, 5-min bars, exits to 15:55 precomputed in the frames)".

Usage:
  python -I score_rule.py PACK --side long --geom t1s1 --expr "tod <= 1030 and fromOpen > 1 and earn_event" [--window 950 1455]
  --expr is a pandas query over frame columns (any lab-frame column: gap, fromOpen, vwapDistPct, rsi5, heat, tod, ...)
  plus the precursor day-flags joined on (symbol, date): earn_event, earn_win4, letf_or_inverse, short_ok, liquid, tradable,
  spy_fo, qqq_fo, breadth, sector_fo, rel_sector_fo, ret_1d, ret_5d, ret_20d, prev_close_loc, prev_rvol, or_range_atr, or_pos.
Reports per split (FIT / VALIDATE / LIVE_OOS): n, sessions, avg R, avg R w/o best day, best-day share, w/o top-2 days,
day-clustered t, and the RANDOM baseline (same symbol-days, a uniformly random bar in the window, same side/geom/costs).
Shorts: only short_ok (ETB >= 90% of live snapshots) names unless --allow-htb. Locked block never read.
Educational only - not financial advice."""
import argparse, sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as ds
sys.path.insert(0, "/home/user/MCF/research/history2y"); sys.path.insert(0, "/home/user/MCF")
import lib  # noqa
from mcf.research.gates import lab_trades  # noqa

ap = argparse.ArgumentParser(); ap.add_argument("pack"); ap.add_argument("--side", default="long"); ap.add_argument("--geom", default="t1s1")
ap.add_argument("--expr", required=True); ap.add_argument("--window", nargs=2, type=int, default=[950, 1455]); ap.add_argument("--allow-htb", action="store_true")
ap.add_argument("--seed", type=int, default=7)
a = ap.parse_args()
LK = ("2024-11-01", "2025-02-28")
DAYF = ["earn_event", "earn_win4", "letf_or_inverse", "short_ok", "liquid", "tradable", "spy_fo", "qqq_fo", "breadth", "sector_fo",
        "rel_sector_fo", "ret_1d", "ret_5d", "ret_20d", "prev_close_loc", "prev_rvol", "or_range_atr", "or_pos", "atr_pct_d"]
P = pd.read_csv(Path(a.pack) / "precursors.csv.gz", usecols=lambda c: c in ["symbol", "date", "shortable_etb"] + DAYF, low_memory=False)
P = P.rename(columns={"shortable_etb": "short_ok"})
P = P.rename(columns={c: f"d_{c}" for c in ["spy_fo", "qqq_fo", "breadth"]})   # frame columns keep the bar-time values
need = None
T, R = [], []
rng = np.random.default_rng(a.seed)
for m in lib.months():
    assert m not in lib.LOCKED_MONTHS
    f = ds.dataset(str(lib.DATA / "frames" / f"month={m}"), format="parquet").to_table().to_pandas()
    f["symbol"] = f.symbol.astype(str); f["date"] = pd.to_datetime(f.date).dt.strftime("%Y-%m-%d")
    assert not f.date.between(*LK).any()
    c = pd.read_parquet(lib.DATA / "context" / f"month={m}.parquet"); c["date"] = pd.to_datetime(c.date).dt.strftime("%Y-%m-%d")
    f = f.merge(c, on=["date", "tod"], how="left").merge(P, on=["symbol", "date"], how="left")
    for b in ["earn_event", "earn_win4", "letf_or_inverse", "short_ok", "liquid", "tradable"]:
        f[b] = f[b].fillna(False).astype(bool)
    f = f.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    inw = f.tod.between(*a.window)
    if a.side == "short" and not a.allow_htb:
        inw &= f.short_ok.fillna(False).astype(bool)
    mask = inw & f.eval(a.expr).fillna(False).astype(bool)
    t = lab_trades(f, mask.to_numpy(), a.side, a.geom); T.append(t)
    # random baseline: same symbol-days, one random in-window bar each
    sd = set(zip(t.symbol, t.date.astype(str)))
    if sd:
        cand = f[inw & pd.Series(list(zip(f.symbol, f.date))).isin(sd).to_numpy()]
        pick = cand.groupby(["symbol", "date"]).sample(1, random_state=int(rng.integers(1e9))).index
        rm = np.zeros(len(f), bool); rm[pick] = True
        R.append(lab_trades(f, rm, a.side, a.geom))
    print(m, len(t), flush=True, file=sys.stderr)


def stats(x):
    if not len(x):
        return dict(n=0)
    d = x.groupby("date").r.agg(["sum", "mean", "size"]); tot = x.r.sum(); best = d["sum"].idxmax()
    top2 = d["sum"].nlargest(2).index
    wo = x[x.date != best].r.mean() if len(d) > 1 else np.nan
    wo2 = x[~x.date.isin(top2)].r.mean() if len(d) > 2 else np.nan
    t = d["mean"].mean() / (d["mean"].std(ddof=1) / np.sqrt(len(d))) if len(d) > 2 else np.nan
    return dict(n=len(x), sessions=len(d), avg_r=round(x.r.mean(), 4), avg_r_wo_best_day=round(wo, 4),
                best_day_share=round(d["sum"].max() / tot, 3) if tot > 0 else None, avg_r_wo_top2=round(wo2, 4), day_t=round(t, 2))


sp = lambda d: "FIT" if d < "2025-09-01" else ("VALIDATE" if d <= "2026-10-31" else "LIVE_OOS")
T = pd.concat(T); T["date"] = T.date.astype(str); T["split"] = T.date.map(sp)
R = pd.concat(R) if R else pd.DataFrame(columns=T.columns); R["date"] = R.date.astype(str); R["split"] = R.date.map(sp)
print(f"rule: side={a.side} geom={a.geom} window={a.window} expr={a.expr!r}  [2-year screen, E2 lab frames, LR8-basis costs]")
for s in ("FIT", "VALIDATE", "LIVE_OOS"):
    print(s, "RULE  ", stats(T[T.split == s]))
    print(s, "RANDOM", stats(R[R.split == s]))
print("Educational only - not financial advice.")
