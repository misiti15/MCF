"""Steps B/C/H(/D) grid on CALIBRATION setups only. Educational only - not financial advice."""
import sys, os, json, time, itertools
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import pl
P, W = pl.load(); S, T = pl.journal()
A = json.load(open(HERE + "/out_A_gap_loso.json"))
# A1 constant fit on all calibration pairs (trade + what-if)
L = pl.live(); TT = pl.pair_table(L, P, W, pl.CAL); GAP = float(TT.gap.clip(-1.5, 1.5).mean())
print("A1 gap const", GAP)
res = []
for Bv, Cv, Hv in itertools.product([0, 1, 2], [0, 1, 2], [0, 1]):
    t0 = time.time()
    cfg = dict(A=True, B=Bv, C=Cv, H=Hv)
    D = pl.run(P, W, S, T, cfg, GAP)
    D = D[D.setup.isin(pl.BASE24)].copy(); D["r"] = D.r_corr
    m = pl.SM.score(D, cover=pl.COVER, which="calibration", scope="all", per_setup=False)
    mc = pl.SM.score(D, cover=pl.COVER, which="calibration", scope="clean", per_setup=False)
    row = dict(cfg=f"A1-B{Bv}-C{Cv}-H{Hv}", match=m["match"], extra=m["extra"], J=m["match"] - m["extra"], r_bias=m["r_bias"],
               ci=m["r_bias_ci"], pearson=m["setup_pearson"], sign=m["setup_sign_agree"], clean_match=mc["match"],
               clean_extra=mc["extra"], clean_bias=mc["r_bias"], clean_pearson=mc["setup_pearson"], clean_sign=mc["setup_sign_agree"],
               secs=time.time() - t0)
    res.append(row); print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items() if k != "ci"}, flush=True)
pd.DataFrame(res).to_csv(HERE + "/out_grid_BCH_calibration.csv", index=False)
