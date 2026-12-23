"""How many live sessions does a NEW setup need so that corrected replay is as reliable as 20 live sessions?
(pre-registered formula, PREREG.md). Educational only - not financial advice."""
import sys, os, json
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import pl
P = pd.read_parquet(HERE + "/pred_pairlearn.parquet")
P["entry_utc"] = pl._t(P.entry_time); P["date"] = P.entry_utc.dt.tz_convert(pl.NY).dt.strftime("%Y-%m-%d")
L = pl.live(); L = L[pl.SM._cover_mask(L, pl.COVER)]; P = P[pl.SM._cover_mask(P, pl.COVER)]
rows = []
for s in pl.CAL + pl.HOLD:
    l = L[L.setup == s].groupby("date").r.mean(); p = P[P.setup == s].groupby("date").r.mean()
    both = l.index.intersection(p.index)
    if len(both) < 4:
        continue
    d = p[both] - l[both]
    sd_day = l.std(ddof=1); sd_d = d.std(ddof=1)
    bias = P[P.setup == s].r.mean() - L[L.setup == s].r.mean()
    rows.append(dict(setup=s, split="cal" if s in pl.CAL else "hold", live_days=len(l), both_days=len(both),
                     sigma_day=sd_day, sigma_d=sd_d, bias=bias, se_bias=sd_d / np.sqrt(len(both))))
R = pd.DataFrame(rows)
out = {"per_setup": R.round(4).to_dict("records")}
for nm, g in (("calibration", R[R.split == "cal"]), ("holdout", R[R.split == "hold"]), ("all", R)):
    sday = float(g.sigma_day.median()); sd = float(g.sigma_d.median())
    tau2 = max(float(g.bias.var(ddof=1) - (g.se_bias ** 2).mean()), 0.0)
    V20 = sday ** 2 / 20
    o = dict(n=len(g), sigma_day=sday, sigma_d=sd, tau=np.sqrt(tau2), raw_sd_bias=float(g.bias.std(ddof=1)), se20_live=np.sqrt(V20),
             ratio_sigma_d_over_sigma_day=sd / sday)
    for tn, t2 in (("tau_noise_subtracted", tau2), ("tau_raw_conservative", float(g.bias.var(ddof=1)))):
        o[f"K_replay_only_to_match_20_live[{tn}]"] = (sday ** 2 / (V20 - t2)) if V20 > t2 else None
        o[f"equiv_live_sessions_of_60_replay[{tn}]"] = sday ** 2 / (sday ** 2 / 60 + t2)
        o[f"equiv_live_sessions_of_120_replay[{tn}]"] = sday ** 2 / (sday ** 2 / 120 + t2)
    # per-setup bias learned from m live paired sessions instead of the pooled correction
    for K in (60, 120):
        rem = V20 - sday ** 2 / K
        o[f"m_live_paired_sessions_for_K{K}_to_match_20_live"] = (sd ** 2 / rem) if rem > 0 else None
    out[nm] = o
    print(nm, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in o.items()})
json.dump(out, open(HERE + "/out_sessions_needed.json", "w"), indent=1, default=float)
