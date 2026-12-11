"""BDI 1211 (copy of 1210, day numbers only): append the L15 / L23 rows of the day (from fwd_l15_out.txt / fwd_l23_out.txt numbers) to research/bdi/swings/forward.csv
and refresh the running forward n / avg R / t of every hypothesis that has non-in-sample rows (same formula as
research/bdi/swings/forward.py; other keys of the forward dict are kept). Usage: python fwd_refresh.py <day>. Educational only."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
D = sys.argv[1]; SW = Path(__file__).resolve().parents[1] / "swings"
F = pd.read_csv(SW / "forward.csv")
add = [dict(date=D, hyp="L15", n=13, avgR=round(-5.11 / 13, 4), note="15:30 close of short lots <= -2% from open: delta -5.11R on 13 lots (10 accounts; 6 of 13 better; Testing H 2 lots -0.27R; Testing F utility shorts kept sliding to the close, -5.02R); positive = rule better", in_sample=False),
       dict(date=D, hyp="L23", n=3, avgR=0.444, note="blocked shorts >= +1.0 ATR above open: 3 lots +1.33R (9 non-GY; rest avg +0.168); GY 10 lots +0.63R", in_sample=False)]
F = F[~((F.date == D) & F.hyp.isin(["L15", "L23"]))]; F = pd.concat([F, pd.DataFrame(add)], ignore_index=True); F.to_csv(SW / "forward.csv", index=False)
hp = SW / "hypotheses.jsonl"; hs = [json.loads(l) for l in hp.read_text().splitlines() if l.strip()]
for h in hs:
    x = F[(F.hyp == h["id"].split("-")[-1]) & (~F.in_sample.astype(bool)) & (F.n > 0)]
    if not len(x) or not isinstance(h.get("forward"), dict) or "L" not in h["id"].split("-")[-1]: continue
    if h["id"].split("-")[-1] == "L15":  # L15 is tallied as pooled delta (keep its own dict), add the day only
        h["forward"]["note_1211"] = "12-11 -5.11R on 13 lots (6 better; Testing H 2 lots -0.27R; XLU slid -2.2% -> -3.1% 15:00-15:59, no close rip in the losers)"; h["forward"]["through"] = D; continue
    n = int(x.n.sum()); mu = float((x.n * x.avgR).sum() / n)
    t = float(x.avgR.mean() / (x.avgR.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 2 and x.avgR.std() > 0 else None
    h["forward"].update(sessions_with_signal=int(len(x)), n=n, avgR=round(mu, 4), t=round(t, 2) if t is not None else None, through=D)
    print(h["id"], {k: h["forward"][k] for k in ("sessions_with_signal", "n", "avgR", "t")})
hp.write_text("".join(json.dumps(h) + "\n" for h in hs))
