# 1224: copy of research/bdi/1223 (date + inputs only) unless noted.
# 1223: copy of research/bdi/1222 (date + inputs only) unless noted.
# 1222: copy of research/bdi/1221 (date + inputs only) unless noted.
# 1221: copy of research/bdi/1218 (date + inputs only).
# 1218: copy of research/bdi/1217 (date + inputs only).
# 1217: copy of research/bdi/1216 (date + inputs only).
"""BDI 1218 (copy of 1215, day numbers only; L23 dropped (closed 12-14)): append the L15 / L23 rows of the day (from fwd_l15_out.txt / fwd_l23_out.txt numbers) to research/bdi/swings/forward.csv
and refresh the running forward n / avg R / t of every hypothesis that has non-in-sample rows (same formula as
research/bdi/swings/forward.py; other keys of the forward dict are kept). Usage: python fwd_refresh.py <day>. Educational only."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
D = sys.argv[1]; SW = Path(__file__).resolve().parents[1] / "swings"
F = pd.read_csv(SW / "forward.csv")
add = [dict(date=D, hyp="L15", n=0, avgR=None, note="half day (close 13:00, flatten 12:55): the 15:30 rule time is not reached - no row value", in_sample=False),
       dict(date=D, hyp="L20", n=0, avgR=None, note="half day (close 13:00): the 15:00 rule time is not reached - no row value", in_sample=False)]  # 1224: fwd_l15.py / fwd_l20.py not run (half day)
# L23 closed 12-14 (forward FAIL): no row added from 12-16.
F = F[~((F.date == D) & F.hyp.isin(["L15", "L20"]))]; F = pd.concat([F, pd.DataFrame(add)], ignore_index=True); F.to_csv(SW / "forward.csv", index=False)
hp = SW / "hypotheses.jsonl"; hs = [json.loads(l) for l in hp.read_text().splitlines() if l.strip()]
for h in hs:
    x = F[(F.hyp == h["id"].split("-")[-1]) & (~F.in_sample.astype(bool)) & (F.n > 0)]
    if not len(x) or not isinstance(h.get("forward"), dict) or "L" not in h["id"].split("-")[-1]: continue
    if h["id"].split("-")[-1] == "L15":  # L15 is tallied as pooled delta (keep its own dict), add the day only
        h["forward"]["note_1224"] = "12-24 half day: 15:30 rule time not reached (no lots)"; h["forward"]["through"] = D; continue
    n = int(x.n.sum()); mu = float((x.n * x.avgR).sum() / n)
    t = float(x.avgR.mean() / (x.avgR.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 2 and x.avgR.std() > 0 else None
    h["forward"].update(sessions_with_signal=int(len(x)), n=n, avgR=round(mu, 4), t=round(t, 2) if t is not None else None, through=D)
    print(h["id"], {k: h["forward"][k] for k in ("sessions_with_signal", "n", "avgR", "t")})
hp.write_text("".join(json.dumps(h) + "\n" for h in hs))
