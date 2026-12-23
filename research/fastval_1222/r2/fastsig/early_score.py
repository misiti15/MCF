"""Check across time: the frozen chosen configuration (P1-T0-O2, no refit) on 11-10..11-16 (5 sessions, pre-ARENA rules,
private priors from fetched daily bars; recorded quotes did not exist yet). Educational only - not financial advice."""
import json, sys
import pandas as pd
import fs_post as FP
SM = FP.SM
runs = sys.argv[1] if len(sys.argv) > 1 else "runs_early_book"
T = json.load(open(FP.HERE / "early_tasks.json"))
cv = pd.DataFrame([{"account": a, "date": d} for _, a, d in T]).drop_duplicates()
P0 = FP.lots_from_runs(FP.HERE / runs)
P1 = P0.assign(r=P0.r - FP.CONST)
out = {"sessions": sorted(cv.date.unique()), "account_sessions": len(cv), "tasks": len(T)}
for which in ("calibration", "holdout", "all"):
    for scope in ("all", "clean"):
        for nm, P in (("P1-T0-O2", P1), ("P0-T0-O2", P0)):
            m = SM.score(P, cover=cv, which=which, scope=scope, min_n=5)
            out[f"{nm}/{which}/{scope}"] = m
            print(nm, which, scope, {k: (round(m[k], 4) if isinstance(m.get(k), float) else m.get(k)) for k in
                  ["live_trades", "pred_trades", "match", "extra", "r_bias", "level_bias_trade_weighted", "setup_level_bias",
                   "setup_pearson", "setup_sign_agree", "setup_n"]})
json.dump(out, open(FP.HERE / f"scores_early_{runs}.json", "w"), indent=1, default=str)
