"""A9 T2 calibration: Yardstick R of TAKEN opportunities against their Live R (basis |ref - stop| on both sides). Reads no blocked R.
Writes calib.json, which freezes yard.py by its sha256. bias = Yardstick - Live, session-equal-weighted (AMENDMENTS 10).
Educational only - not financial advice."""
import hashlib
import json
import os

import numpy as np
import pandas as pd

S = "/tmp/claude-0/-home-user-MCF/b03ec55f-b97e-5313-87fe-06ca5bec3d9b/scratchpad"
OUT = os.path.dirname(os.path.abspath(__file__))


def st(x):
    d = x.d.groupby(x.date).mean()
    n = len(d)
    r = {"n": len(x), "sessions": n, "bias": d.mean(), "bias_se": d.std(ddof=1) / np.sqrt(n) if n > 1 else None,
         "bias_trade_wt": x.d.mean(), "median_diff": x.d.median(), "yard_mean": x.r_yard.mean(), "live_mean": x.live_r_ref.mean()}
    if len(x) > 2:
        r.update(corr=x.r_yard.corr(x.live_r_ref), spearman=x.r_yard.corr(x.live_r_ref, method="spearman"),
                 sign_agree=(np.sign(x.r_yard) == np.sign(x.live_r_ref)).mean(), within_0p10=(x.d.abs() <= .10).mean(),
                 mean_abs_diff=x.d.abs().mean())
    return {k: round(float(v), 4) if isinstance(v, (float, np.floating)) else v for k, v in r.items()}


def by(x, key, least=1):
    return {str(k): st(g) for k, g in x.groupby(key, observed=True) if len(g) >= least}


def report(y):
    x = y[y.status == "ok"].copy()
    x["d"] = x.r_yard - x.live_r_ref
    risk = (x.ref_price - x.stop).abs()
    en = x.entry_y + x.side * x.spread_bps_used / 2e4 * x.entry_y
    x["d_entry_basis"] = x.r_yard * risk / (en - x.stop).abs() - x.live_r
    hr = x.ts_et.str[11:13].astype(int) + x.ts_et.str[14:16].astype(int) / 60
    x["tod"] = pd.cut(hr, [9, 10, 11, 12, 14, 16], right=False, labels=["09:50-10", "10-11", "11-12", "12-14", "14-close"])
    lag = (pd.to_datetime(x.entry_time, utc=True) - pd.to_datetime(x.entry_time_y, utc=True)).dt.total_seconds()
    x["lag"] = pd.cut(lag, [-1e9, 0, 30, 60, 120, 1e9], right=False,
                      labels=["Live fill first", "0-30s later", "30-60s later", "60-120s later", "120s+ later"])
    x["side_"] = np.where(x.side > 0, "long", "short")
    sr = (x.ask - x.bid) / risk
    near = {"SPREAD (20-30 bps)": x[x.spread_bps.between(20, 30)], "SPREAD-STOP (spread / stop 0.15-0.25)": x[sr.between(.15, .25)],
            "COST (stop cost 0.10-0.15R)": x[x.stop_cost_r.between(.10, .15)]}
    pool = st(x)
    basis2 = x.assign(d=x.d_entry_basis)
    out = {"status": y.status.value_counts().to_dict(), "pooled": pool, "without_12_24": st(x[x.date != "2026-12-24"]),
           "bias_entry_basis (|entry - stop|)": round(float(basis2.groupby("date").d.mean().mean()), 4),
           "by_day": by(x, "date"), "by_side": by(x, "side_"), "by_live_exit": by(x, "exit_reason"), "by_time_of_day": by(x, "tod"),
           "by_family_20plus": by(x, "family", 20), "by_lag_live_fill_vs_yard_entry": by(x, "lag"),
           "near_gate": {k: st(v) for k, v in near.items()},
           "same_exit_reason": round(float((x.exit_reason == x.exit_reason_y).mean()), 4),
           "exit_confusion_live_yard": {f"{a}>{b}": int(n) for (a, b), n in x.groupby(["exit_reason", "exit_reason_y"]).size().items()}}
    sub = {"pooled (every gate)": pool["bias"]}
    for k, v in out["near_gate"].items():
        sub[k.split(" ")[0]] = max(pool["bias"], v["bias"]) if v["n"] >= 50 else pool["bias"]
    out["bias_to_subtract_for_COSTLY"] = {k: max(0.0, v) for k, v in sub.items()}      # never adds anything back
    # the fallback spread on rows whose own quote is known (own record left out)
    x["dR"] = -(x.imp_bps - x.spread_bps_used) / 1e4 * x.entry_y * np.where(x.exit_reason_y == "target", .5, 1) / risk
    out["fallback_spread_check"] = {k: {"n": len(g), "own_median_bps": round(g.spread_bps_used.median(), 2), "own_mean_bps":
                                        round(g.spread_bps_used.mean(), 2), "fallback_median_bps": round(g.imp_bps.median(), 2),
                                        "fallback_mean_bps": round(g.imp_bps.mean(), 2), "mean_R_change": round(g.dR.mean(), 4),
                                        "spearman": round(g.imp_bps.corr(g.spread_bps_used, method="spearman"), 3)}
                                    for k, g in [("all", x), *x.groupby("imp_src")] if len(g) >= 20}
    return out


def main():
    o = pd.read_csv(f"{OUT}/../build/opps.csv.gz", dtype={"bar_time": str})
    y = pd.read_csv(f"{S}/t2/taken.csv.gz").merge(o[o.gate == "TAKEN"], on="opp_id", how="left", validate="1:1")
    assert y.live_r_ref.notna().all()
    a, g = report(y[y.arena]), report(y[~y.arena])
    p = a["pooled"]
    ok = lambda s: abs(s["bias"]) <= .05 and s["corr"] >= .80      # noqa: E731
    c = {"label": "Yardstick vs Live, taken opportunities, 15 complete-bar sessions, R after costs, basis |ref - stop|",
         "bar": "abs(mean bias) <= 0.05R and correlation >= 0.80 (arena, session-equal-weighted)",
         "usable": bool(ok(p)), "usable_without_12_24": bool(ok(a["without_12_24"])), "usable_graveyard": bool(ok(g["pooled"])),
         "yard_py_sha256": hashlib.sha256(open(f"{OUT}/yard.py", "rb").read()).hexdigest(), "yardstick_configurations": 2,
         "configuration_log": ["1: as pre-registered / amended",
                               "2: same yardstick; defect fixed in the FALLBACK spread only: quote times were in the wrong unit, so the "
                               "same-symbol step always took the day's last quote and the 30-minute steps never matched. Found on taken rows "
                               "before any blocked row was run. R of taken rows is unchanged (all have their own quote)."],
         "arena": a, "graveyard": g}
    json.dump(c, open(f"{OUT}/calib.json", "w"), indent=1)
    print({k: v for k, v in c.items() if k not in ("arena", "graveyard")})
    for n, r in (("ARENA", a), ("GRAVEYARD", g)):
        print("\n==", n, r["status"], "same exit", r["same_exit_reason"], "entry-basis bias", r["bias_entry_basis (|entry - stop|)"])
        print("subtract", r["bias_to_subtract_for_COSTLY"])
        t = {"pooled": r["pooled"], "no 12-24": r["without_12_24"]}
        for k in ("by_side", "by_live_exit", "by_time_of_day", "by_lag_live_fill_vs_yard_entry", "near_gate", "by_family_20plus", "by_day"):
            t.update(r[k])
        print(pd.DataFrame(t).T[["n", "sessions", "bias", "bias_se", "bias_trade_wt", "median_diff", "corr", "sign_agree", "mean_abs_diff",
                                 "yard_mean", "live_mean"]].to_string())
        print(pd.DataFrame(r["fallback_spread_check"]).T.to_string())


if __name__ == "__main__":
    main()
