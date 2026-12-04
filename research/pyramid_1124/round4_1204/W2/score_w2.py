"""Score wave 2 (W/PREREG.md): per window LIVE-L / LR8 / gross, day t, w/o best / top-2 days, best-day share.
    python score_w2.py W2DIR OUT.json      Educational only - not financial advice."""
import json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import r4lib as L
d = Path(sys.argv[1])
T = pd.concat([pd.read_parquet(p) for p in sorted(d.glob("w2_*.parquet"))], ignore_index=True)
L.no_locked(T.date.unique())
S = {"FIT": 170, "CHECK": 296, "T2": 427}
res = {}
for c in sorted(T.cfg.unique()):
    res[c] = {}
    for w in ("FIT", "CHECK", "T2"):
        x = T[(T.cfg == c) & (T.split == w)]
        st = L.dstats(x.net, x.date)
        if len(x):
            st.update(lr8=round(x.net8.mean(), 4), gross=round(x.gross.mean(), 4), win=round((x.net > 0).mean(), 3),
                      per_session=round(len(x) / S[w], 3), risk_bps=round(x.risk_bps.median(), 1),
                      kinds={k: int(v) for k, v in x.kind.value_counts().items()})
        res[c][w] = st
    print(c, " | ".join(f"{w}: n{res[c][w].get('n')} avg {res[c][w].get('avg')} lr8 {res[c][w].get('lr8')} g {res[c][w].get('gross')} "
                        f"wo {res[c][w].get('wo_best')} wo2 {res[c][w].get('wo_top2')} bs {res[c][w].get('best_share')} t {res[c][w].get('day_t')}"
                        for w in ("FIT", "CHECK", "T2")))
json.dump(res, open(sys.argv[2], "w"), indent=1, default=float)
