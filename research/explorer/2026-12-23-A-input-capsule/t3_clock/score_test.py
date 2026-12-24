"""T3 step 3: score TEST once from frozen.json. Label: SIP-rebuilt gate vs Live's recorded gate. Educational only - not financial advice."""
import hashlib, json, sys
from pathlib import Path
import numpy as np, pandas as pd
from clock import Clock; from lib import *; from sip import Sip
S = Path(sys.argv[1]); O = Path(__file__).parent; fr = json.loads((O / "frozen.json").read_text())
# This file itself was fixed once after the freeze (17:50 ET): a None comparison in the own-family diagnostic crashed the run before any TEST
# figure was computed or printed. Models, parameters and gate code are unchanged and still hash-checked.
for f, h in fr["sha256"].items(): assert f == "score_test.py" or hashlib.sha256((O / f).read_bytes()).hexdigest() == h, f"{f} changed after the freeze"
assert not (O / "test.json").exists(), "TEST already scored"
R = pd.read_parquet(S / "t3_clock/rows.parquet"); T = R[R.split == "TEST"]; X = add_models(T, Clock(params=fr))
q = Sip(str(S / "sip")); q.fetch([(a, int(k)) for m in MODELS for a, k in zip(X.sym, X[m])]); X = score_rows(X, q.c)
# never-seated diagnostic: other own-family quoted rows between or beside the target's anchors; "clean" = no own-family row (target included) before the used anchors
C = Clock(params=fr); own = []; clean = []
G = {k: g for k, g in T.groupby(["account", "t"])}
for r in X.itertuples():
    g = G[(r.account, r.t)]; lo, hi = C.anchors(r.account, r.t, r.fam, (r.sym, r.srank, r.oi)); o = g[(g.fam == r.fam) & (g.row != r.row)].fetch
    own.append(any((lo is None or v > lo) and (hi is None or v < hi) for v in o) if (lo is not None or hi is not None) else False)
    clean.append(bool(lo is not None and hi is None and not (o < lo).any()))
X["own_near"], X["clean"] = own, clean; X.to_parquet(S / "t3_clock/test_scored.parquet")
FRESH = ["2026-12-21", "2026-12-22", "2026-12-23"]; rng = np.random.default_rng(20261223)
def ci(X, a, b=None):
    y = X[a + "_ok"].astype(float) - (X[b + "_ok"].astype(float) if b else 0); g = pd.DataFrame({"y": y, "d": X.day}).groupby("d").y.agg(["sum", "size"]); n = len(g)
    i = rng.integers(0, n, (10000, n)); bs = g["sum"].values[i].sum(1) / g["size"].values[i].sum(1); dm = g["sum"] / g["size"]; est = y.mean()
    u = (g["sum"] - est * g["size"]).values; se = np.sqrt(n / (n - 1) * (u ** 2).sum()) / g["size"].sum(); tq = {4: 2.776, 3: 3.182, 2: 4.303}[n - 1]
    return {"est": round(100 * est, 2), "t_ci95": [round(100 * (est - tq * se), 2), round(100 * (est + tq * se), 2)], "boot_ci95": np.round(100 * np.quantile(bs, [.025, .975]), 2).tolist(),
            "daily": {k: round(100 * v, 2) for k, v in dm.items()}, "leave_one_out": {d: round(100 * y[X.day != d].mean(), 2) for d in g.index}}
S_ = {"TEST": X, "TEST_FRESH": X[X.day.isin(FRESH)], "TEST_wo_1202": X[X.day != "2026-12-02"]}
out = {"choice": fr["choice"], "sets": {k: summary(v) for k, v in S_.items()}, "agree_ci": {k: {m: ci(v, m) for m in MODELS} for k, v in S_.items()},
       "paired_diff_pts": {k: {f"{a}-{b}": ci(v, a, b) for a, b in (("K1", "K0"), ("K2", "K0"), ("K2", "K1"), ("Kstar", "K2"), ("K3a", "K0"), ("K3a", "K2"), ("K3b", "K2"), ("K3b", "K3a"))} for k, v in S_.items()},
       "rows_by_day": X.groupby("day").size().to_dict(), "anchor_share": X.how.value_counts(normalize=True).round(3).to_dict(), "anchored_share_by_day": (X.how != "fallback").groupby(X.day).mean().round(3).to_dict(),
       "anchored": summary(X[X.how != "fallback"]), "fallback_rows": summary(X[X.how == "fallback"]), "Kstar_age_positive": summary(X[X.age_s > 0])["Kstar"],
       "never_seated": {"share_of_K2_anchored_rows_with_another_own_row_near": round(X[X.how != "fallback"].own_near.mean(), 3), "anchored_without_them": summary(X[(X.how != "fallback") & ~X.own_near]),
                        "clean_only_earlier_anchor_share": round(X.clean.mean(), 3), "clean": summary(X[X.clean])},
       "by_account": {a: {"n": len(g), **{m: round(100 * g[m + "_ok"].mean(), 1) for m in MODELS}} for a, g in X.groupby("account")},
       "lag_s": {"median": round(X.lag.median(), 1), "by_day": X.groupby("day").lag.median().round(1).to_dict()},
       "lag_abs_err_median_s": {"K0": round(X.lag.abs().median(), 1), "K1": round((X.lag - fr["K1_lag_s"]).abs().median(), 1), **{m: round((X.lag - X[m + "_lag"]).abs().median(), 1) for m in ("K2", "K3a", "K3b")}},
       "note": "Live = recorded quote gate; every K = SIP NBBO rebuilt. K* uses live's own fetch second: diagnostic only. K3a/K3b [added]. Educational only - not financial advice."}
json.dump(out, open(O / "test.json", "w"), indent=1)
X[["account", "day", "t", "sym", "strat", "side", "status", "how", "lag", "K2_lag", "K3a_lag", "K3b_lag", "g_rec"] + [m + "_ok" for m in MODELS]].to_csv(O / "test_rows.csv", index=False)
print(json.dumps(out, indent=1))
