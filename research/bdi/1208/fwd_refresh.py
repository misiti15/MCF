"""BDI 1208 (copy of 1207, day numbers only): append the L15 / L23 rows of the day (from fwd_l15_out.txt / fwd_l23_out.txt numbers) to research/bdi/swings/forward.csv
and refresh the running forward n / avg R / t of every hypothesis that has non-in-sample rows (same formula as
research/bdi/swings/forward.py; other keys of the forward dict are kept). Usage: python fwd_refresh.py <day>. Educational only."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
D = sys.argv[1]; SW = Path(__file__).resolve().parents[1] / "swings"
F = pd.read_csv(SW / "forward.csv")
add = [dict(date=D, hyp="L15", n=13, avgR=round(-1.12 / 13, 4), note="15:30 close of short lots <= -2% from open: delta -1.12R on 13 lots (10 accounts; 4 of 13 better); positive = rule better", in_sample=False),
       dict(date=D, hyp="L23", n=11, avgR=round((-0.30 - 1.22) / 11, 4), note="blocked shorts >= +1.0 ATR above open: 9 non-GY n 10 -0.30R (avg -0.030) vs other shorts -0.159; GY n 1 -1.22R (T); avgR = blocked lots avg (all 10); falsifying sign today in the 9 non-GY (blocked better than rest)", in_sample=False)]
F = F[~((F.date == D) & F.hyp.isin(["L15", "L23"]))]; F = pd.concat([F, pd.DataFrame(add)], ignore_index=True); F.to_csv(SW / "forward.csv", index=False)
hp = SW / "hypotheses.jsonl"; hs = [json.loads(l) for l in hp.read_text().splitlines() if l.strip()]
for h in hs:
    x = F[(F.hyp == h["id"].split("-")[-1]) & (~F.in_sample.astype(bool)) & (F.n > 0)]
    if not len(x) or not isinstance(h.get("forward"), dict) or "L" not in h["id"].split("-")[-1]: continue
    if h["id"].split("-")[-1] == "L15":  # L15 is tallied as pooled delta (keep its own dict), add the day only
        h["forward"]["note_1208"] = "12-08 -1.12R on 13 lots (4 better; Testing H -0.28R on 2)"; h["forward"]["through"] = D; continue
    n = int(x.n.sum()); mu = float((x.n * x.avgR).sum() / n)
    t = float(x.avgR.mean() / (x.avgR.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 2 and x.avgR.std() > 0 else None
    h["forward"].update(sessions_with_signal=int(len(x)), n=n, avgR=round(mu, 4), t=round(t, 2) if t is not None else None, through=D)
    print(h["id"], {k: h["forward"][k] for k in ("sessions_with_signal", "n", "avgR", "t")})
hp.write_text("".join(json.dumps(h) + "\n" for h in hs))
