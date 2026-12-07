"""Lane A post-hoc diagnostic (labelled, not a selection): are the touch05 passes DIRECTION or SIZE?
For every trigger with a touch05 T3 pass: (a) touch rate either way (+-0.5 ATR touched first by 15:55, any side)
vs slot base, (b) P(up first | a touch happened) vs the same date/slot base (day-matched z).
A trigger is 'directional' only if (b) clears z >= 2 in the same direction on T2 and X.
Also: owner's example shape (10:00-11:00 fall) shown descriptively on all windows.
Educational only - not financial advice."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness"))
sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import swarmlib as S  # noqa: E402
import families as FM  # noqa: E402

L = [json.loads(x) for x in open(HERE / "library.jsonl")]
trig = {t[0]: t for _, _, T in FM.fam() for t in T}
lay = {k: lf for k, _, lf in FM.LAYERS}
keys = {}
for r in L:
    if r["outcome"] == "touch05" and r["t3_pass"]:
        p = r["params"]
        keys[(p["trigger"], p.get("layer"), r["side"] if p.get("layer") else 0)] = r
owner = [t for t in trig if t.startswith("F21_") or t.startswith("F01_1100")]
for t in owner:
    keys.setdefault((t, None, 0), None)


def stats(ev, U, col):
    """col: per-row float 1/0/nan. day-matched mean diff and z vs same date+tod universe rows."""
    U = U.assign(_v=col(U)).dropna(subset=["_v"])
    ev = ev.assign(_v=col(ev)).dropna(subset=["_v"])
    if len(ev) < 30:
        return {"n": int(len(ev))}
    b = U.groupby(["date", "tod"])._v.mean().rename("_b")
    e = ev.join(b, on=["date", "tod"])
    z, nd = S.day_z(e._v - e._b, e.date)
    return {"n": int(len(ev)), "days": int(nd), "hit": round(float(ev._v.mean()), 4), "base": round(float(U._v.mean()), 4),
            "lift_dm": round(float((e._v - e._b).mean()), 4), "z_dm": round(z, 2)}


touch_any = lambda P: np.where(P.ft05.isin([1, -1, 2]), 1.0, 0.0)  # noqa: E731
up_given = lambda P: np.where(P.ft05 == 1, 1.0, np.where(P.ft05 == -1, 0.0, np.nan))  # noqa: E731
rod_up = lambda P: np.where(P.f_rod_atr.isna(), np.nan, (P.f_rod_atr > 0).astype(float))  # noqa: E731

out = []
bytod = {}
for k in keys:
    bytod.setdefault(trig[k[0]][2], []).append(k)
for tod, ks in sorted(bytod.items()):
    PP = {w: FM.add_cols(S.load_snap(w, tods=[tod])) for w in ("T3", "T2", "X")}
    for k in ks:
        tid, desc, _, fn, u = trig[k[0]]
        row = {"trigger": tid, "layer": k[1], "layer_side": k[2], "desc": desc, "tod": tod, "windows": {}}
        for w, P in PP.items():
            um = S.default_universe(P)
            if u == "etf":
                um &= P.symbol.astype(str).isin(FM.ETFS)
            U = P[um]
            m = fn(U)
            if k[1]:
                m &= lay[k[1]](U, k[2])
            ev = U[m]
            row["windows"][w] = {"touch_any": stats(ev, U, touch_any), "up_first_given_touch": stats(ev, U, up_given),
                                 "rod_up": stats(ev, U, rod_up),
                                 "mean_rod_atr": round(float(ev.f_rod_atr.mean()), 4) if len(ev) else None,
                                 "mean_abs_rod_atr": round(float(ev.f_rod_atr.abs().mean()), 4) if len(ev) else None,
                                 "base_abs_rod_atr": round(float(U.f_rod_atr.abs().mean()), 4)}
        out.append(row)
    print("tod", tod, len(out), flush=True)
    del PP
json.dump(out, open(HERE / "diag_touch.json", "w"), indent=0)
