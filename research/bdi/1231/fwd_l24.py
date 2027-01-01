# 1231: copy of research/bdi/1230 (date + inputs only) unless noted.
# 1230: copy of research/bdi/1223 (date + inputs only) unless noted.
# 1223: copy of research/bdi/1222 (date + inputs only) unless noted.
# 1222: copy of research/bdi/1221 (date + inputs only) unless noted.
# 1221: copy of research/bdi/1218 (date + inputs only).
# 1218: copy of research/bdi/1217 (date + inputs only).
# 1217: copy of research/bdi/1216 (date + inputs only).
# 1217: copy of research/bdi/1215 (date + inputs only).
"""BDI 1218: L24 forward (shadow) tally, rule frozen in IDXLOW_PREREG.md. Short lots (run 1) entered 10:30-11:30 ET; A = SPY 1-min close
at the entry minute (last closed bar) <= its 09:50 close level - 0.40 (% of the open) AND <= its running low since 09:50 + 0.05;
others = the remaining 10:30-11:30 shorts of the same session. Judged on the 9 non-Graveyard accounts; Graveyard reported apart.
Usage: python fwd_l24.py <scratch> <day> [--in-sample]; needs <scratch>/T_<day>.parquet and <scratch>/bars/SPY.parquet (1-min SIP).
Appends hyp L24 to research/bdi/swings/forward.csv. Educational only - not financial advice."""
import sys
from pathlib import Path
import pandas as pd
S = Path(sys.argv[1]); D = sys.argv[2]; INS = "--in-sample" in sys.argv; TZ = "America/New_York"
T = pd.read_parquet(S / f"T_{D}.parquet"); b = pd.read_parquet(S / "bars" / "SPY.parquet")
b.index = pd.to_datetime(b.index, utc=True).tz_convert(TZ); b = b.between_time("09:30", "15:59")
fo = (b.close / b.open.iloc[0] - 1) * 100; fo.index = fo.index + pd.Timedelta(minutes=1)   # labelled by bar close
a950 = fo[fo.index <= pd.Timestamp(f"{D} 09:50", tz=TZ)].iloc[-1]
after = fo[fo.index >= pd.Timestamp(f"{D} 09:50", tz=TZ)]; runmin = after.cummin()
X = T[(T.side == -1)].copy(); X["m"] = X.et.dt.floor("min")
X = X[(X.m >= pd.Timestamp(f"{D} 10:30", tz=TZ)) & (X.m <= pd.Timestamp(f"{D} 11:30", tz=TZ))]
def state(t):
    f = after[after.index <= t]
    return bool(len(f) and f.iloc[-1] <= a950 - 0.40 and f.iloc[-1] <= runmin[f.index[-1]] + 0.05)
X["A"] = X.m.map(state)
out = [f"{D}: SPY 09:50 {a950:+.2f}% of open; low since 09:50 {after.min():+.2f}% at {after.idxmin():%H:%M}; A-state minutes 10:30-11:30 "
       f"{int(sum(state(t) for t in pd.date_range(f'{D} 10:30', f'{D} 11:30', freq='1min', tz=TZ)))}"]
row = None
for lab, Y in (("9 non-GY", X[X.acct != "graveyard"]), ("Graveyard", X[X.acct == "graveyard"])):
    A, O = Y[Y.A], Y[~Y.A]
    out.append(f"{lab}: A n {len(A)} avg {A.R.mean():+.3f} (sum {A.R.sum():+.2f}) vs other 10:30-11:30 shorts n {len(O)} avg {O.R.mean():+.3f}")
    if len(A): out.append("  " + "; ".join(f"{s[:40]} {c} {r:+.2f}" for s, (c, r) in A.groupby("strategy").R.agg(["count", "sum"]).sort_values("sum").iterrows()))
    if lab == "9 non-GY":
        row = dict(date=D, hyp="L24", n=len(A), avgR=round(A.R.mean() - (O.R.mean() if len(O) else 0), 4) if len(A) else None,
                   note=f"A n {len(A)} {A.R.mean() if len(A) else float('nan'):+.3f} vs other 10:30-11:30 shorts n {len(O)} {O.R.mean() if len(O) else float('nan'):+.3f}; avgR = A - others (9 non-GY)",
                   in_sample=INS)
print("\n".join(out)); (Path(__file__).resolve().parent / "fwd_l24_out.txt").write_text("\n".join(out) + "\nEducational only - not financial advice.\n")
fp = Path(__file__).resolve().parents[1] / "swings" / "forward.csv"; F = pd.read_csv(fp)
F = F[~((F.date == D) & (F.hyp == "L24"))]; F = pd.concat([F, pd.DataFrame([row])], ignore_index=True); F.to_csv(fp, index=False)
