"""Round 5 single scoring run on CHECK and T2 (after the PREREG commit). Verifies PREREG.sha256 first.

Per split: the ungated book, each registered config, a random gate with the same kept fraction (200 draws, same book
rules, balanced when the config is), per-criterion misses, SOLID, deflated Sharpe, per-setup effect (owner remedy rule)
and the survivorship re-run on ALL setups (active + Graveyard) with the same frozen models and thresholds.
    python score.py <r5 scratch>
Educational only - not financial advice."""
import hashlib
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import model  # noqa: E402,F401  (Gate class for unpickling)
import stats5  # noqa: E402

CONFIGS = {  # id: (model, threshold key, balanced)
    "G1": ("gbm", "top30", False),
    "G2": ("gbm", "top10", False),
    "G3": ("lr", "top30", False),
    "G4": ("gbm", "top30", True),
    "G5": ("lr", "top30", True),
    # add-on set (owner direction 2026-12-02, registered in the same PREREG): + MCF built signals (mcf_feats.XFEATS)
    "X1": ("gbmx", "top30", False),
    "X2": ("lrx", "top30", False),
    "X3": ("gbmx", "top30", True),
}
N_PRIOR = 3_068_981
N_ROUND = 8
N_RAND = 200


def verify():
    for line in (HERE / "PREREG.sha256").read_text().split("\n"):
        if line.strip():
            h, f = line.split()
            assert hashlib.sha256((HERE / f).read_bytes()).hexdigest() == h, f"hash mismatch {f}"


def per_setup(df, took_u, took_g):
    u = df[took_u].groupby("setup").net.agg(["mean", "size", "sum"])
    g = df[took_g].groupby("setup").net.agg(["mean", "size", "sum"])
    j = u.join(g, lsuffix="_u", rsuffix="_g", how="left").fillna({"size_g": 0, "sum_g": 0})
    j = j[j.size_u >= 10]
    d = j.mean_g - j.mean_u
    ok = j.size_g >= 5
    return dict(n_setups=int(len(j)), n_scored=int(ok.sum()), improve=int((d[ok] > 0).sum()), worsen=int((d[ok] <= 0).sum()),
                med_delta=float(d[ok].median()) if ok.any() else np.nan,
                mean_delta_improve=float(d[ok & (d > 0)].mean()) if (ok & (d > 0)).any() else np.nan,
                mean_delta_worsen=float(d[ok & (d <= 0)].mean()) if (ok & (d <= 0)).any() else np.nan,
                total_r_improve=int(((j.sum_g - j.sum_u) > 0).sum()), total_r_worsen=int(((j.sum_g - j.sum_u) <= 0).sum()),
                dropped_out=int((~ok).sum()))


def run(df, models, thr, tag, rng):
    res = {}
    allk = np.ones(len(df), bool)
    tu = stats5.book(df, allk)
    res["ungated"] = stats5.summary(df[tu])
    tub = stats5.book(df, allk, balanced=True)
    res["ungated_bal"] = stats5.summary(df[tub])
    scores = {k: models[k].score(df) for k in models}
    for cid, (mk, tk, bal) in CONFIGS.items():
        keep = scores[mk] >= thr[mk][tk]
        took = stats5.book(df, keep, balanced=bal)
        s = stats5.summary(df[took])
        frac = keep.mean()
        rr, gd = [], []
        for _ in range(N_RAND):
            rk = rng.random(len(df)) < frac
            rs = stats5.summary(df[stats5.book(df, rk, balanced=bal)])
            rr.append(rs["r"]); gd.append(rs["green_d"])
        s["kept_frac"] = float(frac)
        s["rand_r_mean"], s["rand_r_p95"] = float(np.mean(rr)), float(np.quantile(rr, 0.95))
        s["rand_gd_mean"] = float(np.mean(gd))
        s["beats_random"] = bool(s["r"] > s["rand_r_p95"])
        s["misses"] = stats5.strict_misses(s, s["beats_random"])
        s["strict"] = not s["misses"]
        s["solid"] = stats5.solid(s)
        s["dsr"] = stats5.dsr(s["sr_d"], s["days"], s["skew"], s["kurt"], N_PRIOR + N_ROUND)
        s["per_setup"] = per_setup(df, tub if bal else tu, took)
        res[cid] = s
        print(f"{tag} {cid} n {s['n']} /day {s['per_day']:.1f} r {s['r']:+.4f} t {s['t']:+.2f} gd {s['green_d']:.0%} gw {s['green_w']:.0%} "
              f"pm {s['pos_m']:.0%} rand {s['rand_r_mean']:+.4f}/{s['rand_r_p95']:+.4f} misses {len(s['misses'])}", flush=True)
    return res


def main(S):
    verify()
    models = pickle.load(open(HERE / "out" / "models.pkl", "rb"))
    thr = json.load(open(HERE / "out" / "thresholds.json"))
    A = pd.read_parquet(S / "all_x.parquet")
    rng = np.random.default_rng(20261202)
    out = {}
    for sp in ("CHECK", "T2"):
        for uni in ("active", "all"):
            d = A[(A.split == sp) & (A.active if uni == "active" else True)].reset_index(drop=True)
            out[f"{sp}_{uni}"] = run(d, models, thr, f"{sp}/{uni}", rng)
    json.dump(out, open(HERE / "out" / "results.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
