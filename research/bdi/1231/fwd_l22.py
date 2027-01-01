# 1231: copy of research/bdi/1230 (date + inputs only) unless noted.
# 1230: copy of research/bdi/1223 (date + inputs only) unless noted.
# 1223: copy of research/bdi/1222 (date + inputs only) unless noted.
# 1222: copy of research/bdi/1221 (date + inputs only) unless noted.
# 1221: copy of research/bdi/1218 (date + inputs only).
# 1218: copy of research/bdi/1217 (date + inputs only).
# 1217: copy of research/bdi/1216 (date + inputs only).
# 1217: copy of research/bdi/1215 (date + inputs only).
# 1209: copy of research/bdi/1207/fwd_l22.py (unchanged; day via argv).
# 1204: copy of research/bdi/1202/fwd_l22.py (unchanged; day via argv).
"""swing1202-L22 forward shadow (journal-only; rule fixed in L22_PREREG.md / hypotheses.jsonl): on TURN sessions (QQQ's lowest
5-min close 09:50-10:55 <= -0.50% from its open), live shorts entered 11:00-12:59 while QQQ has reclaimed >= 50% of that low
(class A) vs the session's other shorts entered 11:00-12:59 (and vs all other shorts). 9 non-Graveyard accounts, run 1;
R = pnl_adj / $risk (after costs). Usage: python fwd_l22.py <scratch> <day> [--in-sample]. Appends hyp L22 to swings/forward.csv.
Educational only - not financial advice."""
import sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
S, D = Path(sys.argv[1]), sys.argv[2]; INS = "--in-sample" in sys.argv; TZ = "America/New_York"
FWD = Path(__file__).resolve().parent.parent / "swings" / "forward.csv"
q = pd.read_parquet(S / "bars" / "QQQ.parquet"); q.index = pd.to_datetime(q.index, utc=True).tz_convert(TZ)
fo = (q.close / q.open.iloc[0] - 1) * 100
c5 = fo[fo.index.minute % 5 == 4]                          # 5-min bar closes (the :x4 1-min close)
c5.index = c5.index + pd.Timedelta(minutes=1)              # labelled by bar close time
lo = c5.between_time("09:50", "10:55").min(); turn = lo <= -0.50
T = []
for a in ("p", "od", "ta", "tb", "tc", "td", "te", "tf", "gen"):
    t = pd.read_sql("select strategy, symbol, side, entry_time, entry, stop, shares, pnl_adj from trades where date=? and run_id=1 and side=-1",
                    sqlite3.connect(S / a / "journal.db"), params=(D,)); T.append(t.assign(acct=a))
T = pd.concat(T); T["R"] = T.pnl_adj / ((T.entry - T.stop).abs() * T.shares).replace(0, np.nan)
T["nt"] = pd.to_datetime(T.entry_time, utc=True, format="mixed").dt.tz_convert(TZ)
T["mid"] = (T.nt.dt.hour * 100 + T.nt.dt.minute).between(1100, 1259)
T["qfo"] = fo.reindex(T.nt.dt.floor("min")).ffill().to_numpy()
T["A"] = turn & T.mid & (T.qfo >= lo / 2)
a, o, m = T[T.A], T[T.mid & ~T.A], T[~T.mid]
note = (f"QQQ morning low {lo:+.2f}% ({'TURN' if turn else 'no turn'}); A n {len(a)} {a.R.mean() if len(a) else np.nan:+.3f} "
        f"(sum {a.R.sum():+.1f}R) vs other 11:00-12:59 shorts n {len(o)} {o.R.mean() if len(o) else np.nan:+.3f} vs rest of day n {len(m)} {m.R.mean():+.3f}")
print(D, note)
if turn and len(a):
    print("A by account:", a.groupby("acct").R.agg(["size", "sum"]).round(2).to_dict("index"))
row = pd.DataFrame([dict(date=D, hyp="L22", n=len(a), avgR=round(a.R.mean() - (m.R.mean() if len(m) else 0), 4) if len(a) else np.nan,
                         note=note + "; avgR = A - rest-of-day shorts", in_sample=INS)])
old = pd.read_csv(FWD); old = old[~((old.date == D) & (old.hyp == "L22"))]
pd.concat([old, row]).to_csv(FWD, index=False)
print("Educational only - not financial advice.")
