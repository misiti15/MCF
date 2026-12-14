"""BDI 1214 (copy of 1211, day numbers only): append the L15 / L23 rows of the day (from fwd_l15_out.txt / fwd_l23_out.txt numbers) to research/bdi/swings/forward.csv
and refresh the running forward n / avg R / t of every hypothesis that has non-in-sample rows (same formula as
research/bdi/swings/forward.py; other keys of the forward dict are kept). Usage: python fwd_refresh.py <day>. Educational only."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
D = sys.argv[1]; SW = Path(__file__).resolve().parents[1] / "swings"
F = pd.read_csv(SW / "forward.csv")
add = [dict(date=D, hyp="L15", n=58, avgR=round(-20.32 / 58, 4), note="15:30 close of short lots <= -2% from open: delta -20.32R on 58 lots (10 accounts; 12 of 58 better; Testing H 7 lots -3.59R; one-way slide into the close, SPY -0.70% -> -1.40% 15:00-15:59); positive = rule better", in_sample=False),
       dict(date=D, hyp="L23", n=7, avgR=0.337, note="blocked shorts >= +1.0 ATR above open: 7 lots +2.36R (9 non-GY; rest avg +0.280); GY 2 lots +1.69R; falsifying sign", in_sample=False)]
F = F[~((F.date == D) & F.hyp.isin(["L15", "L23"]))]; F = pd.concat([F, pd.DataFrame(add)], ignore_index=True); F.to_csv(SW / "forward.csv", index=False)
hp = SW / "hypotheses.jsonl"; hs = [json.loads(l) for l in hp.read_text().splitlines() if l.strip()]
for h in hs:
    x = F[(F.hyp == h["id"].split("-")[-1]) & (~F.in_sample.astype(bool)) & (F.n > 0)]
    if not len(x) or not isinstance(h.get("forward"), dict) or "L" not in h["id"].split("-")[-1]: continue
    if h["id"].split("-")[-1] == "L15":  # L15 is tallied as pooled delta (keep its own dict), add the day only
        h["forward"]["note_1214"] = "12-14 -20.32R on 58 lots (12 better; Testing H 7 lots -3.59R; SPY slid -0.70% -> -1.40% 15:00-15:59, no close rip)"; h["forward"]["through"] = D; continue
    n = int(x.n.sum()); mu = float((x.n * x.avgR).sum() / n)
    t = float(x.avgR.mean() / (x.avgR.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 2 and x.avgR.std() > 0 else None
    h["forward"].update(sessions_with_signal=int(len(x)), n=n, avgR=round(mu, 4), t=round(t, 2) if t is not None else None, through=D)
    print(h["id"], {k: h["forward"][k] for k in ("sessions_with_signal", "n", "avgR", "t")})
hp.write_text("".join(json.dumps(h) + "\n" for h in hs))
