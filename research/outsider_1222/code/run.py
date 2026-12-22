"""Score setups: every config on the FIT period; pick the config with the highest fit day-clustered t
(>= 30 fit trades); score the CHECK period once for that config only. Writes results/*.csv."""
import sys, os, time, json, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
import engine as E
OUT = os.path.join(os.path.dirname(__file__), "..", "results")
TR = "/home/user/outsider_data/trades"; os.makedirs(TR, exist_ok=True)

def tier(c):
    if not c or c.get("trades", 0) < 30: return "TOO FEW"
    if c["avg_bp"] > 0 and c["day_t"] >= 2 and (np.isnan(c["best_day_share"]) or c["best_day_share"] < 0.5): return "PASS"
    if c["avg_bp"] > 0 and c["day_t"] >= 1: return "PROMISING"
    return "FAIL"

def score(P, grid, tag):
    fits, best, best_t, best_tr = [], None, -np.inf, None
    for i, (name, (fn, cfgs)) in enumerate(grid.items()):
        best, best_t, best_tr = None, -np.inf, None
        for j, cfg in enumerate(cfgs):
            t0 = time.time()
            tr = E.simulate(P, fn(P, **cfg))
            f = E.stats(E.period(tr, "fit")); f.update(setup=name, config=json.dumps(cfg), cfg_i=j, secs=round(time.time() - t0, 2))
            fits.append(f)
            tt = f.get("day_t", np.nan) if f.get("trades", 0) >= 30 else np.nan
            if np.isfinite(tt) and tt > best_t: best, best_t, best_tr = (j, cfg, f), tt, tr
        if best_tr is None:  # nothing with >= 30 fit trades: keep the default for the record
            tr = E.simulate(P, fn(P, **cfgs[0])); best, best_tr = (0, cfgs[0], fits[-len(cfgs)]), tr
        j, cfg, f = best
        best_tr.to_parquet(f"{TR}/{name}.parquet")
        c = E.stats(E.period(best_tr, "check"))
        row = dict(setup=name, config=json.dumps(cfg), n_configs=len(cfgs),
                   **{f"fit_{k}": v for k, v in f.items() if k not in ("setup", "config", "cfg_i", "secs")},
                   **{f"chk_{k}": v for k, v in c.items()})
        row["verdict"] = tier(c) if f.get("avg_bp", -1) > 0 else ("FAIL (fit<=0)" if c.get("trades", 0) >= 30 else "TOO FEW")
        yield fits, row
        fits = []

if __name__ == "__main__":
    import importlib
    mod = sys.argv[1] if len(sys.argv) > 1 else "setups"
    S = importlib.import_module(mod)
    P = E.Panel()
    rows, allfits = [], []
    for fits, row in score(P, S.GRID, mod):
        allfits += fits; rows.append(row)
        print(f"{row['setup']:32s} fit n={row.get('fit_trades',0):6} bp={row.get('fit_avg_bp',np.nan):7.2f} t={row.get('fit_day_t',np.nan):5.2f} | "
              f"chk n={row.get('chk_trades',0):6} bp={row.get('chk_avg_bp',np.nan):7.2f} R={row.get('chk_avg_R',np.nan):6.3f} t={row.get('chk_day_t',np.nan):5.2f} -> {row['verdict']}", flush=True)
    pd.DataFrame(rows).to_csv(f"{OUT}/summary_{mod}.csv", index=False, float_format="%.4f")
    pd.DataFrame(allfits).to_csv(f"{OUT}/fit_all_configs_{mod}.csv", index=False, float_format="%.4f")
