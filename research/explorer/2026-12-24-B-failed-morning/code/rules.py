"""T5 rule returns: one value per day, bp of price. rule = (feature, end 5|1, 'out'|'hed', '60'|'c', 'with'|'against'). Educational only."""
import itertools, lib, numpy as np, pandas as pd
RULES = list(itertools.product(("F1", "F2"), (5, 1), ("out", "hed"), ("60", "c"), ("with", "against")))
def prep(name, period):
    t = pd.read_parquet(f"{lib.DATA}/{name}_{period}.parquet"); t = t[t.grp == "common"].copy(); key = "event" if "event" in t else None
    if key: t["real_day"] = t.day; t["day"] = t.event + "|" + t.day          # each control pair is its own cross-section
    for f in ("F1", "F2"): t["q" + f] = lib.fifth(t, f)
    if key: t["pair"] = t.day; t["day"] = t.real_day
    return t
def rule(t, r, wide=1., by="day"):
    """Series per day: (net, gross); 'with' = trade in the turn's direction."""
    f, q, form, ex, dr = r; g = t[t["q" + f] == q]; side = g.s * (1 if dr == "with" else -1); g = g[(side > 0) | g.etb]; side = side[g.index]
    gross = side * g[("h" if form == "hed" else "r") + ex]; net = gross - lib.cost_bp(g, side, form == "hed", wide)
    return pd.DataFrame(dict(net=net, gross=gross, d=g[by])).groupby("d").mean()
