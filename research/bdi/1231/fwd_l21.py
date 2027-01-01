# 1231: copy of research/bdi/1230 (date + inputs only) unless noted.
# 1230: copy of research/bdi/1223 (date + inputs only) unless noted.
# 1223: copy of research/bdi/1222 (date + inputs only) unless noted.
# 1222: copy of research/bdi/1221 (date + inputs only) unless noted.
# 1221: copy of research/bdi/1218 (date + inputs only).
# 1218: copy of research/bdi/1217 (date + inputs only).
# 1217: copy of research/bdi/1216 (date + inputs only).
# 1217: copy of research/bdi/1215 (date + inputs only).
# 1209: copy of research/bdi/1207/fwd_l21.py (unchanged; day via argv).
# 1204: copy of research/bdi/1202/fwd_l21.py (unchanged; day via argv).
# 1202: copy of research/bdi/1201/ (date via argv; unchanged).
"""swing1201-L21 forward shadow (journal-only; rule fixed in research/bdi/swings/hypotheses.jsonl): live STACK lots (same account,
setup, symbol, side; entry strictly inside an earlier lot's [entry, exit)) vs a matched random null (per setup-day, k random lots
of that setup-day, 2,000 draws, seed 1201). R = pnl_adj / $risk (after costs). The 9 non-Graveyard accounts are the score;
the Graveyard is reported separately. Descriptive only: STACK-NULL (research/stacknull_1201/PREREG.md) is the frozen score.
Usage: python fwd_l21.py <scratch> <day> [--in-sample]; <scratch>/<acct>/journal.db. Appends hyp L21 to swings/forward.csv.
Educational only - not financial advice."""
import sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
S, D = Path(sys.argv[1]), sys.argv[2]; INS = "--in-sample" in sys.argv
HERE = Path(__file__).resolve().parent; FWD = HERE.parent / "swings" / "forward.csv"
NAMES = dict(p="Primary/H", od="On Deck/G", ta="Testing A", tb="Testing B", tc="Testing C", td="Testing D", te="Testing E",
             tf="Testing F", gen="Gen", gy="Graveyard")
rng = np.random.default_rng(1201); out = []
T = []
for a, nm in NAMES.items():
    t = pd.read_sql("select symbol, strategy, side, entry_time, exit_time, entry, stop, shares, pnl_adj from trades where date=? and run_id=1",
                    sqlite3.connect(S / a / "journal.db"), params=(D,))
    if t.empty: continue
    t["acct"] = nm
    for c in ("entry_time", "exit_time"): t[c] = pd.to_datetime(t[c], utc=True, format="mixed")
    t["R"] = t.pnl_adj / ((t.entry - t.stop).abs() * t.shares).replace(0, np.nan)
    t = t.dropna(subset=["R"]).sort_values("entry_time").reset_index(drop=True)
    t["stk"] = False
    for _, g in t.groupby(["strategy", "symbol", "side"]):
        ix = g.index.to_list()
        for j in range(1, len(ix)):
            e = t.at[ix[j], "entry_time"]
            t.at[ix[j], "stk"] = any(t.at[i, "entry_time"] < e < t.at[i, "exit_time"] for i in ix[:j])
    T.append(t)
T = pd.concat(T, ignore_index=True)
def score(X, lab):
    st = X[X.stk]
    if st.empty:
        out.append(f"{lab}: lots {len(X)}, stack lots 0"); return 0, np.nan, np.nan
    dR = -st.R.sum(); nulls = np.zeros(2000)
    for _, g in X[X.strategy.isin(st.strategy.unique())].groupby(["acct", "strategy"]):
        k = int(g.stk.sum())
        if k == 0: continue
        r = g.R.to_numpy(); nulls += np.array([-r[rng.choice(len(r), k, replace=False)].sum() for _ in range(2000)])
    sv = dR - nulls.mean(); pct = (nulls < dR).mean() * 100
    out.append(f"{lab}: lots {len(X)}, stack lots {len(st)} avg R {st.R.mean():+.3f} vs others {X[~X.stk].R.mean():+.3f}; "
               f"drop-stack dR {dR:+.2f}R vs null {nulls.mean():+.2f}R (p95 {np.percentile(nulls, 95):+.2f}; {pct:.0f}th pct); SV {sv:+.2f}R")
    return len(st), sv, st.R.mean()
n, sv, avg = score(T[T.acct != "Graveyard"], f"{D} non-Graveyard (9 accounts)")
score(T[T.acct == "Graveyard"], "Graveyard")
for nm, g in T[(T.acct != "Graveyard") & T.stk].groupby("acct"):
    out.append(f"  {nm}: " + ", ".join(f"{s} {r.symbol} {r.R:+.2f}" for s, r in zip(g.strategy, g.itertuples())))
print("\n".join(out)); (HERE / "fwd_l21_out.txt").write_text("\n".join(out) + "\nEducational only - not financial advice.\n")
F = pd.read_csv(FWD); F = F[~((F.date == D) & (F.hyp == "L21"))]
F = pd.concat([F, pd.DataFrame([dict(date=D, hyp="L21", n=n, avgR=round(avg, 4) if avg == avg else np.nan,
                                     note=f"stack lots {n}, SV vs random null {sv:+.2f}R (9 non-GY accounts)", in_sample=INS)])])
F.to_csv(FWD, index=False)
