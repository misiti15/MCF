"""GW10 step 6 (POST-HOC, labelled as such in NOTES): tape size vs tape direction per lot. Adds the two-sided range after
entry (ATR) and SPY's move after entry signed by the lot's side. python -I <this> <workdir> <outdir>."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
W, O = Path(sys.argv[1]), Path(sys.argv[2]); NY = "America/New_York"
T = pd.read_parquet(W / "lots_w.parquet"); A = T[T.book == "AH"].copy()
rows = []
for day, g in A.groupby("date"):
    b = pd.read_parquet(W / "bars" / f"{day}.parquet"); b["ts"] = b.ts.dt.tz_convert(NY)
    end = pd.Timestamp(f"{day} 12:55" if day == "2026-12-24" else f"{day} 15:55", tz=NY)
    bs = {s: x.set_index("ts").sort_index() for s, x in b.groupby("symbol")}
    spy = bs["SPY"]
    for r in g.itertuples():
        t0 = r.et.floor("1min"); t1 = r.xt.floor("1min")
        x = bs.get(r.symbol); o = {"id": r.id, "acct": r.acct}
        if x is not None:
            d = x[(x.index > t0) & (x.index <= end)]
            if len(d) and r.atr == r.atr and r.atr > 0:
                o["rng_atr"] = (d.high.max() - d.low.min()) / r.atr
                o["stk_fav_close_atr"] = r.side * (d.close.iloc[-1] - x[x.index <= t0].close.iloc[-1]) / r.atr if (x.index <= t0).any() else np.nan
        s0 = spy[spy.index <= t0].close.iloc[-1]
        o["spy_fav_close%"] = r.side * (spy[spy.index <= end].close.iloc[-1] / s0 - 1) * 100
        o["spy_fav_held%"] = r.side * (spy[spy.index <= t1].close.iloc[-1] / s0 - 1) * 100
        rows.append(o)
A = A.merge(pd.DataFrame(rows), on=["id", "acct"], how="left")
A["is_tgt"] = (A.exit_reason == "target").astype(float)
out = []
def tab(x):
    t = x[x.has_tgt]
    return pd.Series({"lots": len(x), "rng_atr p50": x.rng_atr.median(), "stk fav to close ATR mean": x.stk_fav_close_atr.mean(),
                      "SPY fav to close % mean": x["spy_fav_close%"].mean(), "SPY fav held % mean": x["spy_fav_held%"].mean(),
                      "share SPY against >0.2%": (x["spy_fav_close%"] < -0.2).mean() * 100,
                      "tgt% tgt-lots": t.is_tgt.mean() * 100})
g = A.groupby("wk").apply(tab).T; g["prior W3+W4"] = tab(A[A.wk.isin(["W3", "W4"])])
out.append("## Tape size vs direction after entry (AH, Live lots; SPY / stock 1-min bars)\n\n" + g.round(3).to_markdown())
# lot-level logistic-free check: target-lot target rate by SPY-direction bucket, W5 vs prior
A["spyb"] = pd.cut(A["spy_fav_close%"], [-9, -0.3, -0.1, 0.1, 0.3, 9], labels=["<-0.3", "-0.3..-0.1", "±0.1", "0.1..0.3", ">0.3"])
A["rngb"] = pd.qcut(A.rng_atr, 4, labels=["q1 small", "q2", "q3", "q4 big"])
A["per"] = np.where(A.wk == "W5", "W5", np.where(A.wk.isin(["W3", "W4"]), "prior", "W1-W2"))
t = A[A.has_tgt]
for col in ["spyb", "rngb"]:
    c = t.groupby([col, "per"]).is_tgt.agg(["mean", "size"]).unstack("per")
    c2 = A.groupby([col, "per"]).r.agg(["mean"]).unstack("per")
    out.append(f"\n## Target rate (target lots) and R/lot (all lots) by {col}\n\n" + pd.concat([c.round(3), c2.round(3).add_prefix("R/lot ")], axis=1).to_markdown())
# re-weighting: W5 target-lot rate if W5 lots had the prior distribution over (spyb x rngb), using W5's own cell rates
t2 = t.dropna(subset=["spyb", "rngb"])
cell = ["spyb", "rngb"]
rw5 = t2[t2.per == "W5"].groupby(cell).is_tgt.mean(); rpr = t2[t2.per == "prior"].groupby(cell).is_tgt.mean()
sw5 = t2[t2.per == "W5"].groupby(cell).size() / (t2.per == "W5").sum(); spr = t2[t2.per == "prior"].groupby(cell).size() / (t2.per == "prior").sum()
idx = rw5.dropna().index.intersection(rpr.dropna().index)
mkt_pred = (sw5.reindex(idx) * rpr.reindex(idx)).sum() / sw5.reindex(idx).sum()
w5_at_prior_tape = (spr.reindex(idx) * rw5.reindex(idx)).sum() / spr.reindex(idx).sum()
out.append(f"\n- Re-weighting (target lots, cells = SPY-direction bucket x range quartile, {len(idx)} shared cells): prior rate "
           f"{t2[t2.per=='prior'].is_tgt.mean():.3f}; W5 actual {t2[t2.per=='W5'].is_tgt.mean():.3f}; prior cell rates on W5's tape mix {mkt_pred:.3f} "
           f"(tape explains {(mkt_pred - t2[t2.per=='prior'].is_tgt.mean()) / (t2[t2.per=='W5'].is_tgt.mean() - t2[t2.per=='prior'].is_tgt.mean()) * 100:.0f}% of the gap); "
           f"W5 cell rates on the prior tape mix {w5_at_prior_tape:.3f}")
for v in ["rng_atr", "spy_fav_close%", "stk_fav_close_atr"]:
    rho = stats.spearmanr(t[v], t.is_tgt, nan_policy="omit"); out.append(f"- lot-level spearman(target hit, {v}) target lots: {rho.correlation:+.3f}")
A.to_parquet(W / "lots_p.parquet")
txt = "Educational only — not financial advice\n\nPOST-HOC (not in PREREG; labelled as exploratory). Source: Live AH lots, LR8 R.\n\n" + "\n".join(out)
(O / "posthoc.md").write_text(txt); print(txt)
