"""Final scoring: early window (cross-time) by era, ablation table, R2 reference, speed. Educational only."""
import glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import post as PO  # noqa
FP, SM = PO.FP, PO.SM
HERE = PO.HERE
KEYS = ["live_trades", "pred_trades", "matched", "match", "extra", "r_bias", "r_bias_ci", "level_bias_trade_weighted",
        "setup_level_bias", "setup_pearson", "setup_spearman", "setup_sign_agree", "setup_n", "bars"]


def slim(m):
    o = {k: m.get(k) for k in KEYS}
    o["verdicts"] = m.get("verdicts")
    return o


def stage(which):
    out = {}
    if which in ("early", "all"):
        eras = {"all": (None, None), "E1_prereg_10-22..10-30": ("2026-10-22", "2026-10-30"),
                "E2_prereg_11-02..11-16": ("2026-11-02", "2026-11-16"),
                "L1_pre-clockgate_10-22..10-26": ("2026-10-22", "2026-10-26"),
                "L2_gate+latch_10-27..11-11": ("2026-10-27", "2026-11-11"),
                "L3_LR8+halt_11-12..11-16": ("2026-11-12", "2026-11-16"), "G_postgate_10-27..11-16": ("2026-10-27", "2026-11-16")}
        r = PO.run(HERE / "runs_early", "early", do_fetch="--fetch" in sys.argv, eras=eras)
        out["early"] = {k: slim(v) if isinstance(v, dict) and "match" in v else v for k, v in r.items()}
    if which in ("abl", "all"):
        res = {}
        for v in ("A0", "A1", "A2", "A3", "A5"):
            d = HERE / f"runs_abl_{v}"
            if not d.exists() or not glob.glob(str(d / "tasks*.csv")):
                continue
            r = PO.run(d, f"abl_{v}", do_fetch="--fetch" in sys.argv, which_list=("all",))
            res[v] = {k: slim(x) for k, x in r.items() if isinstance(x, dict) and "match" in x}
            res[v]["sessions"] = r["sessions"]
        # A4 = A0 without E3r
        if "A0" in res:
            res["A4"] = {k.replace("VA_noE", "VA"): x for k, x in res["A0"].items() if k.startswith("VA_noE")}
        # variant vs A0 trade identity, on the A0 cover
        a0 = pd.read_parquet(HERE / "out/pred_abl_A0_VA.parquet")
        for v in ("A1", "A2", "A3", "A5"):
            p = HERE / f"out/pred_abl_{v}_VA.parquet"
            if not p.exists():
                continue
            b = pd.read_parquet(p)
            days = set(res[v]["sessions"])
            A = a0[a0.date.isin(days)].copy(); B = b.copy()
            for D in (A, B):
                D["setup"] = D.setup + "@" + D.account
                D["entry_utc"] = SM._utc(D.entry_time)
            A = A.reset_index(drop=True); B = B.reset_index(drop=True)
            pairs = SM._match(A, B)
            res[v]["vs_A0"] = {"A0_trades": len(A), "variant_trades": len(B), "matched": len(pairs),
                               "match": len(pairs) / max(len(A), 1), "extra": (len(B) - len(pairs)) / max(len(A), 1),
                               "mean_r_A0": float(A.r.mean()), "mean_r_variant": float(B.r.mean())}
        out["ablation"] = res
    if which in ("r2ref", "all"):
        # R2 FASTSIG v1.1 (runs_book2) on the same six known-good sessions, same post-process
        R2 = HERE.parents[1] / "r2/fastsig/runs_book2"
        P = FP.lots_from_runs(R2)
        T = pd.concat([pd.read_csv(f) for f in glob.glob(str(HERE / "runs_abl_A0/tasks*.csv"))])
        cv = T[["account", "day"]].drop_duplicates().rename(columns={"day": "date"}); cv["date"] = cv.date.astype(str)
        P = P.merge(cv, on=["account", "date"])
        W = PO.whatifs_etb(R2, P)
        W = W.merge(cv, on=["account", "date"]) if len(W) else W
        X = PO.stack(P, W, "VA")
        m = SM.score(X, cover=cv, which="all", scope="all", min_n=5)
        out["r2ref_6sessions"] = slim(m)
    return out


if __name__ == "__main__":
    o = stage(sys.argv[1])
    p = HERE / f"out/final_{sys.argv[1]}.json"
    json.dump(o, open(p, "w"), indent=1, default=str)
    print("wrote", p)
