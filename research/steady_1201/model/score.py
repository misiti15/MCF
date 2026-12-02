"""STEADY_1201/model scoring, ONCE, of the 8 frozen configs on CHECK and T2 (PREREG.md). Reads the score files written
by build.py with the frozen models.pkl, applies frozen.json thresholds and the frozen trade rule, the random-entry
controls and the pass bar. Usage: python score.py DATADIR OUTDIR. Educational only - not financial advice."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

HERE = Path(__file__).resolve().parent

if __name__ == "__main__":
    data, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(exist_ok=True)
    fz = json.load(open(HERE / "frozen.json"))
    res, trades_all = {}, []
    for split in ("CHECK", "T2"):
        df = pd.read_parquet(data / f"{split.lower()}.parquet")
        C.no_locked(df.date.unique())
        df = df[~df.date.isin(C.HALF)].reset_index(drop=True)
        df = C.add_net(df)
        dtp = C.spy_daytype(split)
        days = np.sort(df.date.unique())
        res[split] = {"days": int(len(days)), "rows": int(len(df)), "symbols": int(df.sym.nunique()),
                      "first": str(days[0]), "last": str(days[-1]),
                      "daytypes": {k: int(v) for k, v in dtp.reindex(days).value_counts().items()},
                      "base": {f"{b}_{d}": float(df[f"n_{b}_{d}"].mean()) for b in C.BR for d in ("L", "S")},
                      "configs": {}}
        for b in C.BR:
            for tp in C.TYPES:
                for q in C.QS:
                    cfg = f"{b}_{tp}_q{q}"
                    t = C.select(df, b, df[f"s_{b}_{tp}_L"].to_numpy(), df[f"s_{b}_{tp}_S"].to_numpy(), fz["thresholds"][cfg])
                    s = C.stats(t, dtp, days)
                    if len(t) >= 2:
                        cm, books = C.control(df, b, t, reps=200, seed=1)
                        rm, _ = C.control(df, b, t, reps=200, seed=2, random_dir=True)
                        s["ctrl_mean"] = float(cm.mean()); s["ctrl_p95"] = float(np.quantile(cm, 0.95))
                        s["ctrl_randdir_mean"] = float(rm.mean()); s["ctrl_randdir_p95"] = float(np.quantile(rm, 0.95))
                        # green-day rate of the control books (same days) for context
                        gd = [pd.Series(bk).groupby(t.date.to_numpy()).sum().gt(0).mean() for bk in books[:50]]
                        s["ctrl_green_days"] = float(np.mean(gd))
                        bars, ok = C.passes(s, s["ctrl_p95"])
                    else:
                        bars, ok = {}, False
                    s["bars"] = bars; s["pass"] = ok
                    res[split]["configs"][cfg] = s
                    t["split"] = split; t["cfg"] = cfg
                    trades_all.append(t)
                    print(split, cfg, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()
                                       if k not in ("by_month", "bars")}, "PASS" if ok else "fail",
                          [k for k, v in bars.items() if not v], flush=True)
        del df
    verdict = {cfg: bool(res["CHECK"]["configs"][cfg]["pass"] and res["T2"]["configs"][cfg]["pass"])
               for cfg in res["CHECK"]["configs"]}
    res["verdict"] = verdict
    res["any_pass"] = any(verdict.values())
    json.dump(res, open(out / "results.json", "w"), indent=1, default=float)
    tr = pd.concat(trades_all, ignore_index=True)
    tr["sym"] = tr.sym.astype(str)
    tr.to_csv(out / "trades.csv.gz", index=False, float_format="%.4f")
    print("VERDICT", verdict, "any_pass", res["any_pass"])
