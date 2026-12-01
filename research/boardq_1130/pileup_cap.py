"""BOARDQ-1130 part A: PILEUP-1130 walk-forward (research/pileup_1130/wf.py, unchanged) with two POST-HOC configs added
(addendum to PREREG.md): C15 / C20 = R of the first 15 / 20 lots per setup-day / (lots + 20). Compared with A, C10, B2.
Also: today's top 25 by A that stay top 25 under C10 / C15 / C20 (live non-Graveyard to 2026-11-30, >= 20 lots).
Usage (cwd = repo checkout): python research/boardq_1130/pileup_cap.py LIVE_ET.parquet OUTDIR
Educational only - not financial advice."""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "research/pileup_1130")
import wf  # noqa: E402

_base = wf.scores


def scores(x):
    S = _base(x)
    for k in (15, 20):
        y = wf.capk(x, k)
        S[f"C{k}"] = y.groupby("setup").r.sum() / (y.groupby("setup").size() + 20)
    return S


wf.scores = scores
wf.METHODS = ["A", "C10", "C15", "C20", "B2"]
t0 = pd.read_parquet(sys.argv[1]); out = sys.argv[2]
t0 = t0[t0.account != "graveyard"]


def per(d):
    w = pd.to_datetime(d).dt.to_period("W-SUN").dt.start_time.dt.strftime("%Y-%m-%d")
    return w.replace("2026-10-19", "2026-10-26")


pd.set_option("display.width", 220)
res = []
for tag, end, origins in (("prereg_to_1127", "2026-11-27", ["2026-10-26", "2026-11-02", "2026-11-09", "2026-11-16"]),
                          ("ext_to_1130", "2026-11-30", ["2026-10-26", "2026-11-02", "2026-11-09", "2026-11-16", "2026-11-23"])):
    t = t0[(t0.date >= "2026-10-23") & (t0.date <= end)]
    lots = pd.DataFrame({"setup": t.strategy, "date": t.date, "ord": t.entry_time, "r": t.r})
    R, _ = wf.walk(lots, origins, [1, 2], per)
    R["run"] = tag
    res.append(R)
    for ex in (False, True):
        RR = R if not ex else None
        S = wf.summarize(R)
        print(tag, "lots", len(lots)); print(S.round(3).to_string())
    h1 = wf.summarize(R[R.h == 1]); h1["run"] = tag + "_h1"
    print(tag, "h=1 only"); print(h1.round(3).to_string())
R = pd.concat(res)
S = R.groupby(["run", "method", "target"]).agg(rho=("rho", "mean"), rho_min=("rho", "min"), top10_R=("top10_R", "mean"),
                                               top10_avgR=("top10_avgR", "mean"), top20_hit=("top20_hit", "mean"),
                                               cells=("rho", "size")).reset_index()
H1 = R[R.h == 1].groupby(["run", "method", "target"]).agg(rho_h1=("rho", "mean"), top10_avgR_h1=("top10_avgR", "mean"),
                                                         top10_R_h1=("top10_R", "mean")).reset_index()
S = S.merge(H1, on=["run", "method", "target"])
open(f"{out}/A_wf_summary.csv", "w").write("# " + wf.NOTE + " BOARDQ-1130 addendum (C15, C20 post-hoc).\n" + S.round(4).to_csv(index=False))
open(f"{out}/A_wf_cells.csv", "w").write("# " + wf.NOTE + "\n" + R.round(4).to_csv(index=False))
# board overlap
t = t0[t0.date <= "2026-11-30"]
lots = pd.DataFrame({"setup": t.strategy, "date": t.date, "ord": t.entry_time, "r": t.r}).sort_values(["setup", "date", "ord"])
B = scores(lots); B = B[B.n >= 20].copy()
rk = {m: B[m].rank(ascending=False, method="first") for m in ("A", "C10", "C15", "C20")}
topA = set(B.index[rk["A"] <= 25])
ov = {m: len(topA & set(B.index[rk[m] <= 25])) for m in ("C10", "C15", "C20")}
for k in (10, 15, 20):
    B[f"lots_cut_C{k}"] = B.n - wf.capk(lots, k).groupby("setup").size().reindex(B.index)
print("setups >=20 lots", len(B), "| top25(A) kept in top25:", ov)
print("lots beyond cap (all setups):", {k: int(len(lots) - len(wf.capk(lots, k))) for k in (10, 15, 20)}, "of", len(lots))
cols = ["n", "A", "C10", "C15", "C20"]
B2 = B[cols].assign(rank_A=rk["A"], rank_C10=rk["C10"], rank_C15=rk["C15"], rank_C20=rk["C20"]).sort_values("rank_A")
open(f"{out}/A_board_overlap.csv", "w").write(f"# {wf.NOTE} top25(A) kept: {ov}\n" + B2.round(4).to_csv())
print(B2.head(30).round(3).to_string())
