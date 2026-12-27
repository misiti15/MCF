"""A15 T3 shared panel (amendments 2, 11, 12, 13). Educational only - not financial advice. Live data, r has LR8 costs in."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); EXP = os.path.join(HERE, "../..")
sys.path.insert(0, f"{EXP}/2026-12-25-A-verdict-clock/t2_forecast")
from forecast import load
SEED = 20261227

def sessions(): return np.array(sorted(load("2026-12-24").date.unique()))

def tags(shift_div=False):
    t = pd.read_csv(f"{HERE}/../build/spy_tags.csv").set_index("date").tag.copy()
    if shift_div:
        for d in ("2024-09-20", "2026-03-20", "2026-12-18"): t[d] = "flat-open" + t[d][t[d].index(" / "):]
        t["2025-06-20"] = "gap-up" + t["2025-06-20"][t["2025-06-20"].index(" / "):]
    return t

def trades():
    d = pd.read_csv(f"{EXP}/2026-12-24-A-seat-use/data/trades.csv.gz", usecols=["account", "setup", "side", "date", "symbol", "entry_time", "r"])
    d = d[d.date <= "2026-12-24"]; d["t"] = pd.to_datetime(d.entry_time).astype("datetime64[ns]").astype("int64") / 1e9
    d = d.sort_values(["setup", "date", "symbol", "side", "t", "account"]).reset_index(drop=True)
    keep = np.ones(len(d), bool)
    acc, tt = d.account.to_numpy(), d.t.to_numpy()
    for ix in d.groupby(["setup", "date", "symbol", "side"], sort=False).indices.values():
        if len(ix) < 2: continue
        k = [ix[0]]
        for i in ix[1:]:
            if any(acc[i] != acc[j] and tt[i] - tt[j] <= 120 for j in k): keep[i] = False
            else: k.append(i)
    return d[keep], dict(trades_before=len(d), doubles_removed=int((~keep).sum()), trades_after=int(keep.sum()), r_missing=int(d.r.isna().sum()))

def daily(t): return t.groupby(["setup", "side", "date"], as_index=False).r.mean()

def panel(day, min_days=5, split=None, drop_dates=(), drop_setups=()):
    """Returns sessions kept, Y (2 x N: long, short session means), dropped sessions, info."""
    x = day[~day.date.isin(drop_dates) & ~day.setup.isin(drop_setups)].copy()
    x["n"] = x.groupby(["setup", "side"]).r.transform("size"); x = x[x.n >= min_days]
    key = ["setup", "side"] + ([x.date >= split] if split else [])
    x["y"] = x.r - x.groupby(key).r.transform("mean")
    c = x.groupby(["side", "date"]).y.agg(["mean", "size"]).unstack("side").reindex([s for s in sessions() if s not in drop_dates])
    cnt = c["size"].reindex(columns=[1, -1]).fillna(0); ok = (cnt >= 10).all(axis=1)
    ns = x.drop_duplicates(["setup", "side"]).side.value_counts()
    return ok.index[ok].to_numpy(), c["mean"].reindex(columns=[1, -1])[ok].to_numpy().T, \
        dict(N=int(ok.sum()), series_long=int(ns.get(1, 0)), series_short=int(ns.get(-1, 0)), sessions_dropped=ok.index[~ok].tolist(),
             median_series_per_session=[float(cnt[ok][s].median()) for s in (1, -1)]), x

def proj(codes_rows, K):
    """(B x N int codes) -> B x K x N indicator / sqrt(count); between-SS of centred y = |P y|^2."""
    P = (codes_rows[:, None, :] == np.arange(K)[None, :, None]).astype(np.float32)
    n = P.sum(2, keepdims=True); return P / np.sqrt(np.maximum(n, 1))

def nulls(codes, B, rng):
    N = len(codes); K = codes.max() + 1
    sh = rng.permuted(np.tile(codes, (B, 1)), axis=1); ci = np.stack([np.roll(codes, k) for k in range(1, N)])
    return proj(codes[None], K), proj(sh, K), proj(ci, K)

def S(P, Y):
    """Y: 2 x N (or sims x sides x N) -> S per tag row (sims x B)."""
    Y = np.atleast_3d(Y) if Y.ndim == 3 else Y[None]; Y = Y - Y.mean(-1, keepdims=True)
    B, K, N = P.shape; m, s, _ = Y.shape
    a = P.reshape(B * K, N) @ Y.reshape(m * s, N).T.astype(np.float32)
    return ((a ** 2).reshape(B, K, m, s).sum((1, 3)) / (Y ** 2).sum((1, 2))).T
