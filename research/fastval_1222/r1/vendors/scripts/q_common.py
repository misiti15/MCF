import os, sys
import pandas as pd, numpy as np
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(os.path.dirname(os.path.dirname(V)), "baseline"); sys.path.insert(0, B)
import score_method as SM
Q = pd.read_parquet(os.path.join(V, "quotes.parquet")); Q["k"] = list(zip(Q.symbol, Q.t))
QD = {k: (b, a) for k, b, a in zip(Q.k, Q.bid, Q.ask)}
def q(sym, t):
    return QD.get((sym, pd.Timestamp(t).floor("ms")), (np.nan, np.nan))
cv = pd.read_csv(os.path.join(B, "tools/replay_aslive_cover.csv"))
def pred():
    P = pd.read_parquet(os.path.join(B, "tools/replay_aslive_pred.parquet"))
    P["entry_utc"] = SM._utc(P.entry_time); P["date"] = P.entry_utc.dt.tz_convert(SM.NY).dt.strftime("%Y-%m-%d")
    return P
def pairs(which):
    names = SM.setups_for(which)
    L = SM.load_live(); L = L[L.setup.isin(names)]; P = pred(); P = P[P.setup.isin(names)]
    L = L[SM._cover_mask(L, cv)].reset_index(drop=True); P = P[SM._cover_mask(P, cv)].reset_index(drop=True)
    pr = SM._match(L, P)
    lv = L.loc[[a for a, _ in pr]].reset_index(drop=True); pv = P.loc[[b for _, b in pr]].reset_index(drop=True)
    return lv, pv
