"""BD&I 1212 rule-18 rework: SHVOLI1 (SQZR lineage), PRE-REGISTERED in PREREG.md (da8a4483cf) before scoring.
E2 2-year screen: lab frames (research/history2y/lib.py, read-only) + mcf.research.gates.lab_trades (production + TOD costs).
Usage: MCF_CODE=<code worktree> python shvol_bt.py <dir with finra_shvol_2024/2025/2026.parquet>
Educational only - not financial advice."""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; WT = Path(os.environ["MCF_CODE"]); FD = Path(sys.argv[1])
sys.path.insert(0, str(WT)); sys.path.insert(0, str(WT / "research/history2y"))
import lib  # noqa: E402
from mcf.research import gates as G  # noqa: E402
from mcf.analytics.robust import day_t  # noqa: E402
lib.DATA = Path("/home/user/MCF/research/history2y/data")  # read-only
rng = np.random.default_rng(20261212); NDRAW = 200
END = "2026-10-09"; TB = G.t_required(14)
# ---- FINRA SVR on day t-1 (non-locked files only)
fin = pd.concat([pd.read_parquet(FD / f"finra_shvol_{y}.parquet") for y in (2024, 2025, 2026)], ignore_index=True)
fin["date"] = pd.to_datetime(fin.date).dt.strftime("%Y-%m-%d")
assert not fin.date.between(*lib.LOCKED).any()
fin = fin[fin.totalvolume >= 100_000]
fin["svr"] = fin.shortvolume / fin.totalvolume
dl = lib.daily(); dl["date"] = pd.to_datetime(dl.date).dt.strftime("%Y-%m-%d"); dl = dl.sort_values(["symbol", "date"])
dl["prev_date"] = dl.groupby("symbol").date.shift(1)
dl["ret_prev"] = dl.groupby("symbol").close.shift(1) / dl.groupby("symbol").close.shift(2) - 1
uni = set(dl.symbol)
fin = fin[fin.symbol.isin(uni)].copy()
fin["svr_pct"] = fin.groupby("date").svr.rank(pct=True)
dl = dl.merge(fin[["symbol", "date", "svr", "svr_pct"]].rename(columns={"date": "prev_date"}), on=["symbol", "prev_date"], how="left")
KEY = dl.set_index(["symbol", "date"])[["ret_prev", "svr_pct"]]
# ---- frames
cols = ["symbol", "date", "tod", "close", "atr_d", "adv20", "fromOpen", "vwapDistPct", "r_short_t1s1", "win_short_t1s1"]
FR = []
for mth in lib.months():
    assert mth not in lib.LOCKED_MONTHS
    if mth > END[:7]:
        continue
    f = lib.load_month(mth, columns=cols, context=True)
    f["date"] = f.date.astype(str); f["symbol"] = f.symbol.astype(str)
    f = f[(f.tod >= 950) & (f.tod <= 1100) & (f.date <= END)]
    FR.append(f.drop(columns=[c for c in ("qqq_fo", "breadth", "breadth_open", "qqq_vwap") if c in f]))
F = pd.concat(FR, ignore_index=True); del FR
assert not F.date.between(*lib.LOCKED).any()
F = F.join(KEY, on=["symbol", "date"])
base = ((F.adv20 >= 95e6) & (F.close >= 5) & F.ret_prev.between(0.01, 0.05) & (F.fromOpen < 0) & (F.vwapDistPct < 0)
        & (F.spy_fo <= 0)).to_numpy()
CFG = {"SH10": F.svr_pct >= 0.90, "SH20": F.svr_pct >= 0.80, "CTRL-ALL": pd.Series(True, index=F.index), "CTRL-LOW": F.svr_pct <= 0.10}
SPLIT = lambda d: np.where(d <= "2025-12-31", "TRAIN", "VALID")
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1], flush=True)
p(f"BDI-1212 SHVOLI1 rework | 2-year screen (E2: lab frames + gates.lab_trades, production + TOD costs, t1s1, flat 15:55) | "
  f"sessions {F.date.nunique()} {F.date.min()}..{F.date.max()} | locked block not read | lineage N 14, day-t bar {TB}")
def stats(X):
    gd = X.groupby("date").r.agg(["sum", "count", "mean"]); tot = X.r.sum(); best = gd["sum"].idxmax()
    wob = (tot - gd.loc[best, "sum"]) / max(1, len(X) - gd.loc[best, "count"])
    t2 = gd.sort_values("sum", ascending=False).head(2); wot2 = (tot - t2["sum"].sum()) / max(1, len(X) - t2["count"].sum())
    return dict(n=len(X), days=len(gd), avg=X.r.mean(), dt=day_t(gd["mean"]), wob=wob, wot2=wot2,
                share=gd["sum"].max() / tot if tot > 0 else float("nan"), tot=tot, worst=gd["sum"].min())
res = {}
for cfg, cm in CFG.items():
    m = base & cm.fillna(False).to_numpy()
    X = G.lab_trades(F, m, "short", "t1s1"); X["date"] = X.date.astype(str)
    gross = G.lab_trades(F.assign(atr_d=F.atr_d), m, "short", "t1s1", tod_costs=False)
    if X.empty:
        p(f"== {cfg}: no trades"); continue
    s = stats(X); res[cfg] = s
    sp = {k: X[SPLIT(X.date) == k].r for k in ("TRAIN", "VALID")}; s["sp"] = {k: v.mean() if len(v) else -9 for k, v in sp.items()}
    lab_gross = F.loc[m].groupby(["symbol", "date"]).r_short_t1s1.first().mean() * 1.0
    p(f"== {cfg}: n {s['n']} sessions {s['days']} ({s['n'] / max(1, F.date.nunique()):.2f}/session) avg {s['avg']:+.3f} day-t {s['dt']:+.2f} "
      f"w/o best day {s['wob']:+.3f} w/o top2 {s['wot2']:+.3f} best-day share {s['share']:.0%} worst day {s['worst']:+.1f} total {s['tot']:+.1f}R "
      f"| lab gross (ATR-frac bracket R, before costs) {lab_gross:+.3f}")
    p("   " + " | ".join(f"{k} n {len(v)} avg {v.mean():+.3f}" for k, v in sp.items()))
    if cfg.startswith("SH"):
        keys = set(zip(X.symbol, X.date))
        pm = np.array([k in keys for k in zip(F.symbol, F.date)]) & np.isfinite(F.r_short_t1s1.to_numpy(float))
        s_ = F[pm]
        pr = G.prod_r(s_.r_short_t1s1, s_.win_short_t1s1, s_.close, s_.atr_d, "t1s1", tod=s_.tod.to_numpy(float))
        grp = {k: v for k, v in pd.Series(pr, index=pd.MultiIndex.from_arrays([s_.symbol, s_.date])).groupby(level=[0, 1]).apply(np.array).items()}
        kk = [k for k in zip(X.symbol, X.date) if k in grp]
        draws = np.array([np.mean([rng.choice(grp[k]) for k in kk]) for _ in range(NDRAW)])
        s["pct"] = float((draws < X.r.mean()).mean())
        p(f"   random bar 0950..1100 same symbol-days ({NDRAW}): mean {draws.mean():+.3f} -> pct {s['pct']:.0%}")
ca = res.get("CTRL-ALL", {"avg": 9})["avg"]
for cfg in ("SH10", "SH20"):
    s = res.get(cfg)
    if not s:
        continue
    fin_ = s["n"] >= 50 and s["avg"] > 0 and s["wob"] > 0 and (s["share"] < .5)
    ok = (s["n"] >= 60 and s["dt"] >= TB and s["sp"]["TRAIN"] > 0 and s["sp"]["VALID"] > 0 and s["wob"] > 0 and s["wot2"] > 0
          and s["share"] < .5 and s["avg"] - ca > 0 and s["pct"] >= .9)
    p(f"{cfg}: edge over CTRL-ALL {s['avg'] - ca:+.3f} | finalist {fin_} | PASS {ok}")
p("Configs counted: 2 (controls not counted). Educational only - not financial advice.")
(HERE / "shvol_bt_out.txt").write_text("\n".join(out) + "\n")
