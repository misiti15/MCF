"""Helpers shared by grid2/final. Educational only - not financial advice."""
import numpy as np, pandas as pd
import pl
def book_feats(D, P_all, GAP):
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


def label_unmatched(D, L):
    l = L[L.setup.isin(pl.CAL)]; l = l[pl.SM._cover_mask(l, pl.COVER)].reset_index(drop=True)
    d = D.reset_index(drop=True)
    pr = pl.SM._match(l, d)
    y = np.ones(len(d)); y[[j for _, j in pr]] = 0
    return y


