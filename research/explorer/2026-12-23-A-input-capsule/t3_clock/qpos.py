"""T3 diagnostic (CAL only, no quotes): what the lag is made of. Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
S = Path(sys.argv[1]); O = Path(__file__).parent
R = pd.read_parquet(S / "t3_clock/rows.parquet"); C = R[R.split == "CAL"].sort_values("row").copy()
P = pd.read_parquet(S / "tables/polls.parquet"); P["k"] = P.day + " " + P.t.str[:8]
C["k"] = C.t.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d %H:%M:%S")
C = C.merge(P[["account", "k", "ms"]].drop_duplicates(["account", "k"]), on=["account", "k"], how="left")
g = C.groupby(["account", "t"]); C["qpos"] = g.cumcount(); C["n"] = g.sym.transform("size")
C["sub"] = C.status.isin(["submitted"]).astype(int); C["prev_sub"] = g["sub"].cumsum() - C["sub"]; C["prev_skip"] = C.qpos - C.prev_sub
C["alpha"] = C.sym.rank(pct=True, method="average")       # place in the A-Z symbol list
C["fetch_s"] = C.ms / 1000
C["open_min"] = (C.t.dt.tz_convert("America/New_York").dt.hour * 60 + C.t.dt.tz_convert("America/New_York").dt.minute) - 570
def r2(cols, X, fe=None):
    X = X.dropna(subset=cols + ["lag"]); y = X.lag.values.astype(float); A = X[cols].values.astype(float)
    if fe is not None:
        k = X.groupby(fe).ngroup().values; n = np.bincount(k)
        dm = lambda v: v - (np.bincount(k, v) / n)[k]
        y, A = dm(y), np.column_stack([dm(A[:, i]) for i in range(A.shape[1])])
    else: A = np.column_stack([np.ones(len(A)), A])
    b, *_ = np.linalg.lstsq(A, y, rcond=None); res = y - A @ b
    return round(1 - res.var() / y.var(), 3), dict(zip((["c"] if fe is None else []) + cols, b.round(2))), len(y)
out = {"rows": len(C), "poll_ms_matched": round(C.ms.notna().mean(), 3)}
for n, c, fe in (("quoted_rows_before", ["qpos"], None), ("orders_and_skips_before", ["prev_sub", "prev_skip"], None), ("alphabet_place", ["alpha"], None),
                 ("alpha_orders_skips", ["alpha", "prev_sub", "prev_skip"], None), ("plus_barfetch_time_and_clock", ["alpha", "prev_sub", "prev_skip", "fetch_s", "open_min"], None),
                 ("within_poll_alpha_orders_skips", ["alpha", "prev_sub", "prev_skip"], ["account", "t"])):
    r = r2(c, C, fe); out[n] = {"R2": r[0], "coef_s": {k: float(v) for k, v in r[1].items()}, "n": r[2]}
F = C[C.qpos == 0]
out["first_quoted_row_lag_s"] = F.lag.quantile([.1, .5, .9]).round(1).tolist(); out["bar_fetch_s"] = F.fetch_s.quantile([.1, .5, .9]).round(1).tolist()
f = F.assign(a=pd.cut(F.alpha, [0, .1, .25, .5, .75, .9, 1])); out["first_row_lag_by_alphabet_place"] = {str(k): round(v, 1) for k, v in f.groupby("a", observed=True).lag.median().items()}
C["gap"] = C.groupby(["account", "t"]).fetch.diff().dt.total_seconds(); C["pst"] = C.groupby(["account", "t"]).status.shift(); C["psym"] = C.groupby(["account", "t"]).sym.shift()
same = C[C.sym == C.psym]; out["gap_same_symbol_after"] = {k: {"median_s": round(x.gap.median(), 2), "n": len(x)} for k, x in same.groupby("pst")}
out["gap_all_after"] = {k: {"median_s": round(x.gap.median(), 2), "n": len(x)} for k, x in C.groupby("pst")}
key = list(zip(C.sym, C.srank, C.oi)); C["key"] = key; C["pk"] = C.groupby(["account", "t"]).key.shift(); D = C[C.pk.notna()]
out["consecutive_pairs_in_assumed_order"] = round(float(np.mean([a <= b for a, b in zip(D.pk, D.key)])), 4)
V = C.lag.var(); out["share_of_lag_variance_between_polls"] = round(float(C.groupby(["account", "t"]).lag.transform("mean").var() / V), 3)
out["rows_alone_in_poll"] = round((C.n == 1).mean(), 3); out["lag_quantiles"] = C.lag.quantile([.05, .25, .5, .75, .95]).round(1).to_dict()
json.dump(out, open(O / "queue_cal.json", "w"), indent=1, default=str); print(json.dumps(out, indent=1, default=str))
