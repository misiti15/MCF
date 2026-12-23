"""Selected configuration (on calibration, per PREREG): A1-B2-C3-H0-D0.6. Fit on calibration, apply to HOLD-OUT once.
Educational only - not financial advice."""
import sys, os, json, time
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE); sys.path.insert(0, HERE + "/scripts")
import numpy as np, pandas as pd
import pl
from sklearn.ensemble import HistGradientBoostingClassifier
import importlib.util
spec = importlib.util.spec_from_file_location("g2h", HERE + "/scripts/grid2_helpers.py"); g2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(g2)
t0 = time.time()
P, W = pl.load(); S, T = pl.journal(); L = pl.live()
GAP = float(pl.pair_table(L, P, W, pl.CAL).gap.clip(-1.5, 1.5).mean())
CFG = dict(A=True, B=2, C=3, H=0); TAU = 0.6
D = pl.run(P, W, S, T, CFG, GAP)
D = D[D.setup.isin(pl.BASE24)].copy(); D["r"] = D.r_corr
D = D[pl.SM._cover_mask(D, pl.COVER)].reset_index(drop=True)
X = g2.book_feats(D, P, GAP)
cal = D.setup.isin(pl.CAL).values
y = g2.label_unmatched(D[cal].reset_index(drop=True), L)
clf = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=40,
                                     random_state=0).fit(X[cal], y)
p = clf.predict_proba(X)[:, 1]
keep = np.ones(len(D), bool); keep[~cal] = p[~cal] <= TAU
# calibration rows keep their LOSO-selected behaviour only for reporting; hold-out uses the calibration-fit model
OUT = D[keep | cal].copy()
wall = time.time() - t0
OUT.to_parquet(HERE + "/pred_pairlearn.parquet")
n_setup_sessions = len(pl.COVER) * 1.0
res = {"config": "A1-B2-C3-H0-D0.6", "gap_const": GAP, "margin": 0.005, "tau": TAU, "correction_wall_s": wall}
base = pd.read_parquet(pl.B + "/tools/replay_aslive_pred.parquet")
for which in ["holdout"]:
    for scope in ["all", "clean"]:
        m = pl.SM.score(OUT, cover=pl.COVER, which=which, scope=scope)
        res[f"pairlearn/{which}/{scope}"] = m
        b = pl.SM.score(base, cover=pl.COVER, which=which, scope=scope)
        res[f"replay_base/{which}/{scope}"] = b
        for nm, mm in (("pairlearn", m), ("replay", b)):
            print(nm, which, scope, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in mm.items()
                                     if k in ("live_trades", "pred_trades", "match", "extra", "r_bias", "r_bias_ci",
                                              "setup_pearson", "setup_spearman", "setup_sign_agree", "level_bias_trade_weighted", "bars")})
json.dump(res, open(HERE + "/out_holdout_scores.json", "w"), indent=1, default=str)
print("correction wall s", wall)
