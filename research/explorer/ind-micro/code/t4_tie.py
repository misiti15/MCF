"""I12 T4 [added, 32 fits]: tie check of the bar-2-alone and bar-3-alone fits (2-year backtest bars). usage: t4_tie.py PACK_DIR RESULTS_DIR. Educational only - not financial advice.
Why: the label counts an unchanged close as "not up", and ms_updn5 / ms_streak carry how many of the last closes were unchanged, so a table can score
above the base rate at bar 2 / bar 3 just by telling names that tie often (low-priced) from names that do not, with no direction in it.
Check (the T1 "tie check" of the plan, applied to m2 / m3 for all 16 readings alike): refit and score only rows whose bar-h close CHANGED
(close(b+h) != close(b+h-1)), each against its own training base rate. Same Bin1, folds and day-clustered statistics as t4.py. Writes RESULTS/t4_tie.csv."""
import sys; from pathlib import Path; import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); import ielib as L
P, R = Path(sys.argv[1]), Path(sys.argv[2]); pk = L.Pack(P); VAR, CAT = pk.m["ms16"], set(pk.m["ms16_cat"]); g0 = pk.m["g0"]; c = np.load(pk.d / "raw_c.npy", mmap_mode="r"); at = lambda h: np.asarray(c[:, g0 + h:g0 + h + 121]).ravel(); Y = {}
for h in (2, 3):
    ok = np.isfinite(pk.ret[h]) & np.isfinite(pk.ret[h - 1]) & (at(h) != at(h - 1)); Y[f"m{h}"] = np.where(ok, (at(h) > at(h - 1)).astype(np.float32), np.nan).astype(np.float32)
O = []; w = 121 * len(pk.sym)
for v in VAR:
    F = np.load(pk.d / f"{v}.npy", mmap_mode="r").reshape(-1); acc = {l: [[], [], []] for l in Y}; mp = {l: 0 for l in Y}
    for m, tr, te in pk.folds():
        xtr, xte = np.asarray(F[tr], np.float32), np.asarray(F[te], np.float32)
        for l in Y:
            a, b = np.isfinite(Y[l][tr]), np.isfinite(Y[l][te]); y = Y[l][te][b].astype(np.float64); B = L.Bin1(cat=v in CAT).fit(xtr[a], Y[l][tr][a].astype(np.float64)); br, _ = L.bl(B.prob(xte[b]), y); br0, _ = L.bl(np.full(len(y), B.base), y)
            acc[l][0].append(br); acc[l][1].append(br0); acc[l][2].append(te[b] // w); mp[l] += br.sum() < br0.sum()
    for l in Y:
        s = L.skill(*[np.concatenate(x) for x in acc[l]]); O.append(dict(reading=v, label=l, rows="bar's close changed", **s, months_pos=int(mp[l])))
    print(v, flush=True)
O = pd.DataFrame(O); O.to_csv(R / "t4_tie.csv", index=False, float_format="%.6g"); pd.set_option("display.width", 250); print(O.round(4).to_string()); print("DONE")
