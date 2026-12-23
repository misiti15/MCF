"""SKEPTIC sk_repro1: rescore 12 specs from the panel with the generator's own screen functions; own LR8 and control code.
No import of common.py / filters.py / score.py. 2-year screen. Educational only - not financial advice."""
import os, sys, json, pickle, types, time
import numpy as np, pandas as pd
sys.path.insert(0, os.environ["MCF_ROOT"])
from mcf.research.generator import screen as G
from mcf.research.generator.spec import Spec
PD, SC = os.environ["B3_PANEL"], sys.argv[1]; L = lambda f: np.load(f"{PD}/{f}.npy", mmap_mode="r")
days = [x.strip().split(",") for x in open(f"{PD}/days.csv")]; dc = days[0].index("date"); days = np.array([d[dc] for d in days[1:]])
assert not ((days >= "2024-11-01") & (days <= "2025-02-28")).any()
class A(dict):
    def __missing__(s, k): s[k] = L("a_" + k); return s[k]
P = types.SimpleNamespace(a=A(), sd=L("sd"), day=np.asarray(L("day")), n_days=len(days)); nd = len(days)
z = np.load(f"{SC}/days.npz"); assert (z["days"] == days).all(); sp = pickle.load(open(f"{SC}/specs.pkl", "rb"))
bad = {"2026-12-02", "2026-12-15", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-03", "2026-12-16"}
keep = np.array([d not in bad and d <= "2026-12-22" and not ("2025-03-03" <= d <= "2025-03-21") for d in days]); print("keep equal", (keep == z["keep"]).all(), "FIT", (keep & (days < "2026")).sum(), "VALID", (keep & (days >= "2026")).sum(), "days sorted", (np.diff(days.astype("datetime64[D]").astype(int)) > 0).all())
fr = pd.read_csv(sys.argv[2]); g = np.random.default_rng(777)
ids = [int(x) for x in fr.spec[:4]] + sorted(g.choice(36000, 8, replace=False).tolist()); N, S, C = z["N"][ids], z["S"][ids], z["C"][ids]; tod = np.asarray(P.a["tod"]).astype(int); adv = np.asarray(P.a["adv20"]); atr = np.asarray(P.a["atr_d_pct"]).astype(np.float64)
key = P.day.astype(np.int64) * 2400 + tod; stopR = {"t1s05": .5, "t05s05": .5}
for q, i in enumerate(ids):
    c = sp[i][1]; s = Spec(c["side"], c["window"], c["geom"], c["min_adv"], [tuple(x) for x in c["conds"]]); assert s.key() == sp[i][2]
    ix = G.first_rows(P.sd, G.spec_mask_idx(P, s)); r0 = np.asarray(P.a[f"r_{s.side}_{s.geom}"]).astype(np.float64)
    st = np.full(len(r0), True) if s.geom == "holdtr" else np.nan_to_num(r0, nan=9) <= -stopR.get(s.geom, 1.); r = r0 - ((1.4 if s.side == "short" else .2) + 3 * st) / (25 * atr)
    m = np.isfinite(r) & (adv >= s.min_adv); cn = np.bincount(key[m], minlength=nd * 2400); cs = np.bincount(key[m], r[m], minlength=nd * 2400)
    ix = ix[np.isfinite(r[ix])]; ctl = cs[key[ix]] / cn[key[ix]]; d = P.day[ix]; f = lambda w=None: np.where(keep, np.bincount(d, w, minlength=nd), 0)
    print(i, s.side, s.geom, s.window, "n", len(ix), "N equal", np.array_equal(f(), N[q]), "max|dS| %.1e" % abs(f(r[ix]) - S[q]).max(), "max|dC| %.1e" % abs(f(ctl) - C[q]).max(), flush=True)
