"""Skeptic for I1 / T3: same-bar comparison. A whole-day fixed effect is biased down here (an early signal's R is part of a later signal's distance from VWAP), so compare only trades of the same side at the same 5-min bar:
fixed effects = setup + day x side x 5-min bar. usage: skeptic_t3screen_bar.py SCRATCH RESULTS     Live (LR8) and 2-year screen kept apart. Educational only - not financial advice."""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from skeptic_t3screen_live import z_, ols
S, RES = Path(sys.argv[1]), Path(sys.argv[2]); R = pd.read_csv(RES / "t3_live_rules.csv").set_index("setup").group
t = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(S / "screen/ck/*.sig")))], ignore_index=True); t["date"] = t.date.astype(str); t["bar"] = t.date + "_" + t.side.astype(str) + "_" + t.tod.astype(str)
L = pd.read_pickle(S / "skeptic_t3screen/live.pkl").rename(columns={"strategy": "setup"}); L = L[L.acct != "graveyard"].copy(); q = pd.to_datetime(L.signal_time, utc=True, format="mixed"); late = q > pd.to_datetime(L.entry_time, utc=True, format="mixed"); L["bar"] = L.date + "_" + L.side.astype(str) + "_" + q.dt.floor("5min").astype(str); O = []
rng = np.random.default_rng(0)
for nm, d in (("Live", L), ("2-year screen", t)):
    d["group"] = d.setup.map(R)
    for x in ("v_sd", "v_datr"):
        for g in ("USES", "NOT"):
            u = z_(d[d.group == g], x); o = ols(u, fe=("setup", "bar"))[0]; k = u.groupby("bar").setup.transform("size") > 1; O.append(dict(source=nm, reading=x, group=g, test="setup + same bar and side", share_in_shared_bars=k.mean(), **o))
            if nm == "Live":
                v = u[u.date != "2026-11-25"]; O.append(dict(source=nm, reading=x, group=g, test="same bar and side, no 11-25", **ols(v, fe=("setup", "bar"))[0]))
                if x == "v_sd": O.append(dict(source=nm, reading=x, group=g, test="main, 36 late-stamped signals out", **ols(z_(d[(d.group == g) & ~late], x))[0]))
O = pd.DataFrame(O); O.round(5).to_csv(RES / "skeptic_t3screen_bar.csv", index=False); pd.set_option("display.width", 220); print(O.round(4).to_string())
