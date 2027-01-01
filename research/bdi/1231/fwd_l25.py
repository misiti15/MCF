# 1231: copy of research/bdi/1230 (date + inputs only) unless noted.
"""BDI 1230 forward tally of swing1230-L25 (QLAG_PREREG.md "Forward tally"; journal-only, no trading change).
Gated minute = SPY 1-min close (% from its 09:30 open) < -0.50 between 10:30 and 12:00 ET. A = live lots of the parent
(GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-SPYltm0p5-holdtr-short); others = every other short lot of the 9
non-Graveyard accounts entered on a gated minute. Row avgR = A avg - others avg, n = A lots. R = pnl_adj / $ risk.
Usage: python fwd_l25.py <scratch> <day> [--in-sample]; needs <scratch>/T_<day>.parquet and <scratch>/bars/SPY.parquet.
Appends hyp L25 to research/bdi/swings/forward.csv. Educational only - not financial advice."""
import sys
from pathlib import Path
import pandas as pd
S = Path(sys.argv[1]); D = sys.argv[2]; INS = "--in-sample" in sys.argv; TZ = "America/New_York"
PARENT = "GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-SPYltm0p5-holdtr-short"
T = pd.read_parquet(S / f"T_{D}.parquet"); b = pd.read_parquet(S / "bars" / "SPY.parquet")
b.index = pd.to_datetime(b.index, utc=True).tz_convert(TZ); b = b.between_time("09:30", "15:59")
fo = (b.close / b.open.iloc[0] - 1) * 100; fo.index = fo.index + pd.Timedelta(minutes=1)   # labelled by bar close
win = fo[(fo.index >= pd.Timestamp(f"{D} 10:30", tz=TZ)) & (fo.index <= pd.Timestamp(f"{D} 12:00", tz=TZ))]
gated = set(win[win < -0.50].index)
X = T[(T.side == -1) & (T.acct != "graveyard")].drop_duplicates(["strategy", "symbol", "entry_time"]).copy(); X["m"] = X.et.dt.floor("min")
A = X[X.strategy == PARENT]; O = X[(X.strategy != PARENT) & X.m.isin(gated)]
out = [f"{D}: gated minutes 10:30-12:00 {len(gated)} (SPY low in the window {win.min():+.2f}%)",
       f"A (parent, 9 non-GY) n {len(A)} avg {A.R.mean() if len(A) else float('nan'):+.3f} (sum {A.R.sum():+.2f}) vs other gated shorts n {len(O)} "
       f"avg {O.R.mean() if len(O) else float('nan'):+.3f} (sum {O.R.sum():+.2f})"]
if len(O): out.append("  others: " + "; ".join(f"{s[:40]} {int(c)} {r:+.2f}" for s, (c, r) in O.groupby("strategy").R.agg(["count", "sum"]).sort_values("sum").iterrows()))
row = dict(date=D, hyp="L25", n=len(A), avgR=round(A.R.mean() - (O.R.mean() if len(O) else 0), 4) if len(A) else None,
           note=f"gated minutes {len(gated)}; A n {len(A)} {A.R.mean() if len(A) else float('nan'):+.3f} vs other gated shorts n {len(O)} "
                f"{O.R.mean() if len(O) else float('nan'):+.3f}; avgR = A - others (9 non-GY)", in_sample=INS)
print("\n".join(out)); (Path(__file__).resolve().parent / "fwd_l25_out.txt").write_text("\n".join(out) + "\nEducational only - not financial advice.\n")
fp = Path(__file__).resolve().parents[1] / "swings" / "forward.csv"; F = pd.read_csv(fp)
F = F[~((F.date == D) & (F.hyp == "L25"))]; F = pd.concat([F, pd.DataFrame([row])], ignore_index=True); F.to_csv(fp, index=False)
