"""OV-09 Q1: does an ETB flag flip (universe.csv snapshots) predict the move? Educational only - not financial advice.
Inputs $OV_SCRATCH/universe_hist.parquet, daily.parquet. Output JSON on stdout (merged into results.json by score.py)."""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(os.environ["OV_SCRATCH"])
u = pd.read_parquet(OUT / "universe_hist.parquet")
u["snap"] = u["built_at"].str[:10]
d = pd.read_parquet(OUT / "daily.parquet")
tdays = sorted(d[d.symbol == "SPY"].day.unique())
ix = {x: i for i, x in enumerate(tdays)}
px = {c: d.pivot_table(index="day", columns="symbol", values=c) for c in ("open", "high", "close")}
C, O, H = px["close"], px["open"], px["high"]


def at(tab, day, k, syms):
    i = ix.get(day)
    if i is None or not (0 <= i + k < len(tdays)):
        return pd.Series(np.nan, index=syms)
    return tab.loc[tdays[i + k]].reindex(syms)


snaps = sorted(u.snap.unique())
flag = u.pivot_table(index="symbol", columns="snap", values="easy_to_borrow", aggfunc="first")
atr = u.pivot_table(index="symbol", columns="snap", values="atr_pct", aggfunc="first")
rows = []
for a, b in zip(snaps, snaps[1:]):
    x = flag[[a, b]].dropna()
    syms = list(x.index)
    cb, ob, hb = at(C, b, 0, syms), at(O, b, 0, syms), at(H, b, 0, syms)
    c1, c2 = at(C, b, 1, syms), at(C, b, 2, syms)
    cm1, cm2 = at(C, b, -1, syms), at(C, b, -2, syms)
    f = pd.DataFrame({"symbol": syms, "day": b, "fa": x[a].astype(bool).values, "fb": x[b].astype(bool).values,
                      "atr": atr[b].reindex(syms).values,
                      "h1": (cb / ob - 1).values, "h2": (c1 / cb - 1).values, "h3": (c2 / cb - 1).values,
                      "gap": (ob / cm1 - 1).values, "prior": (cm1 / cm2 - 1).values, "sq": (hb / ob - 1 >= 0.10).values,
                      "gapdays": ix.get(b, 0) - ix.get(a, 0)})
    rows.append(f)
ev = pd.concat(rows, ignore_index=True)
ev = ev[np.isfinite(ev.h1) & np.isfinite(ev.prior) & np.isfinite(ev.atr)]
ev["qa"] = ev.groupby("day")["atr"].transform(lambda s: pd.qcut(s.rank(method="first"), 5, labels=False))
ev["qp"] = ev.groupby("day")["prior"].transform(lambda s: pd.qcut(s.rank(method="first"), 5, labels=False))


def test(direction: str, h: str) -> dict:
    if direction == "A":
        fl, ct = ev[ev.fa & ~ev.fb], ev[ev.fa & ev.fb]
    else:
        fl, ct = ev[~ev.fa & ev.fb], ev[~ev.fa & ~ev.fb]
    fl, ct = fl[np.isfinite(fl[h])], ct[np.isfinite(ct[h])]
    cm = ct.groupby(["day", "qa", "qp"])[h].mean().rename("cm")
    m = fl.join(cm, on=["day", "qa", "qp"])
    m = m[m.cm.notna()]
    m["eff"] = m[h] - m["cm"]
    per = m.groupby("day")["eff"].mean()
    t = per.mean() / (per.std(ddof=1) / np.sqrt(len(per))) if len(per) > 2 else None
    best = per.abs().idxmax() if len(per) else None
    return {"dir": direction, "h": h, "n_events": int(len(m)), "days": int(len(per)),
            "flip_mean_pct": round(m[h].mean() * 100, 3), "control_mean_pct": round(m["cm"].mean() * 100, 3),
            "effect_pct": round(m["eff"].mean() * 100, 3), "effect_median_pct": round(m["eff"].median() * 100, 3),
            "day_t": round(float(t), 2) if t is not None else None,
            "days_positive_share": round(float((per > 0).mean()), 2),
            "effect_wo_best_day_pct": round(float(per.drop(best).mean() * 100), 3) if best else None,
            "effect_wo_top2_days_pct": round(float(per.drop(per.abs().nlargest(2).index).mean() * 100), 3),
            "squeeze10_flip": round(float(fl.sq.mean()), 4), "squeeze10_control": round(float(ct.sq.mean()), 4)}


res = {"configs": [test(dr, h) for dr in ("A", "B") for h in ("h1", "h2", "h3")]}
A = ev[ev.fa & ~ev.fb]
B = ev[ev.fa & ev.fb]
res["context"] = {"events_A": int(len(A)), "events_B": int((~ev.fa & ev.fb).sum()),
                  "snapshot_pairs": int(ev.day.nunique()),
                  "A_prior_day_mean_pct": round(A.prior.mean() * 100, 3), "ctrlA_prior_day_mean_pct": round(B.prior.mean() * 100, 3),
                  "A_gap_mean_pct": round(A.gap.mean() * 100, 3), "ctrlA_gap_mean_pct": round(B.gap.mean() * 100, 3),
                  "A_abs_prior_median_pct": round(A.prior.abs().median() * 100, 3),
                  "ctrlA_abs_prior_median_pct": round(B.prior.abs().median() * 100, 3),
                  "A_atr_median": round(A.atr.median(), 2), "ctrlA_atr_median": round(B.atr.median(), 2),
                  "repeat_flippers_share": round(float((A.groupby("symbol").size() >= 3).sum() / A.symbol.nunique()), 3),
                  "A_unique_symbols": int(A.symbol.nunique())}
print(json.dumps(res, indent=1))
