"""Grid B x C x H x D on CALIBRATION setups (D = LOSO extra-lot classifier). Educational only - not financial advice."""
import sys, os, json, time, itertools
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import pl
from sklearn.ensemble import HistGradientBoostingClassifier
P, W = pl.load(); S, T = pl.journal(); L = pl.live()
GAP = float(pl.pair_table(L, P, W, pl.CAL).gap.clip(-1.5, 1.5).mean())


def book_feats(D, P_all):
    """Replay-book state at each lot's entry (pred side only)."""
    X = pl.features(D, P_all).fillna(0)
    X["minute"] = X.minute.clip(0, 390); X["hold_min"] = X.hold_min.clip(0, 390)
    X["spread_bps"] = X.spread_bps.clip(0, 100); X["stop_bps"] = X.stop_bps.clip(0, 2000)
    D = D.assign(_en=D.entry_utc.values.astype("datetime64[ns]").astype(np.int64),
                 _ex=D.exit_utc.values.astype("datetime64[ns]").astype(np.int64))
    k_rank = D.groupby(["account", "date", "setup"])._en.rank(method="first")
    X["lot_rank"] = k_rank.values
    X["lots_day"] = D.groupby(["account", "date", "setup"])._en.transform("count").values
    X["sym_lots"] = D.groupby(["account", "date", "setup", "symbol"])._en.transform("count").values
    # setup closed corrected R before entry; account closed corrected R before entry (all setups in the replay book)
    cs, ca = np.zeros(len(D)), np.zeros(len(D))
    PA = P_all.assign(_en=P_all.entry_utc.values.astype("datetime64[ns]").astype(np.int64),
                      _ex=P_all.exit_utc.values.astype("datetime64[ns]").astype(np.int64), rc=P_all.r - GAP - 0.005)
    acc_g = {k: g for k, g in PA.groupby(["account", "date"])}
    for n, (i, r) in enumerate(D.iterrows()):
        g = acc_g.get((r.account, r.date))
        if g is None:
            continue
        cl = g[g._ex <= r._en]
        ca[n] = cl.rc.sum(); cs[n] = cl.rc[cl.setup == r.setup].sum()
    X["setup_closed"] = cs; X["acct_closed"] = ca
    X["latch_on"] = [float(pl.latch_active(a, d)) for a, d in zip(D.account, D.date)]
    X["acc_id"] = pd.Categorical(D.account, categories=sorted(pl.COVER.account.unique())).codes
    X["post1202"] = (D.date >= "2026-12-02").astype(float).values
    return X


def label_unmatched(D):
    l = L[L.setup.isin(pl.CAL)]; l = l[pl.SM._cover_mask(l, pl.COVER)].reset_index(drop=True)
    d = D.reset_index(drop=True)
    pr = pl.SM._match(l, d)
    y = np.ones(len(d)); y[[j for _, j in pr]] = 0
    return y


res = []
cfgs = [(b, c, h) for b in [0, 1, 2] for c in [0, 3] for h in [0, 2]]
for Bv, Cv, Hv in cfgs:
    cfg = dict(A=True, B=Bv, C=Cv, H=Hv)
    D = pl.run(P, W, S, T, cfg, GAP)
    D = D[D.setup.isin(pl.BASE24)].copy(); D["r"] = D.r_corr
    D = D[pl.SM._cover_mask(D, pl.COVER)]
    Dc = D[D.setup.isin(pl.CAL)].reset_index(drop=True)
    X = book_feats(Dc, P)
    y = label_unmatched(Dc)
    p = np.zeros(len(Dc))
    for s in pl.CAL:
        te = Dc.setup.values == s
        if not te.any():
            continue
        m = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=40,
                                           random_state=0).fit(X[~te], y[~te])
        p[te] = m.predict_proba(X[te])[:, 1]
    for tau in [None, 0.5, 0.6, 0.7]:
        Dk = Dc if tau is None else Dc[p <= tau]
        m = pl.SM.score(Dk, cover=pl.COVER, which="calibration", scope="all", per_setup=False)
        mc = pl.SM.score(Dk, cover=pl.COVER, which="calibration", scope="clean", per_setup=False)
        row = dict(cfg=f"A1-B{Bv}-C{Cv}-H{Hv}-D{tau or 0}", match=m["match"], extra=m["extra"], J=m["match"] - m["extra"],
                   r_bias=m["r_bias"], ci_lo=m["r_bias_ci"][0], ci_hi=m["r_bias_ci"][1], pearson=m["setup_pearson"],
                   sign=m["setup_sign_agree"], level=m["level_bias_trade_weighted"], clean_match=mc["match"], clean_extra=mc["extra"],
                   clean_bias=mc["r_bias"], clean_pearson=mc["setup_pearson"], clean_sign=mc["setup_sign_agree"])
        res.append(row); print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()}, flush=True)
pd.DataFrame(res).to_csv(HERE + "/out_grid2_calibration.csv", index=False)
