"""B4 shared scoring helpers. Rows carry returns in bp of the ETF leg. VALID / TEST outcomes load only after results/finalists.json is written.
Educational only - not financial advice."""
import hashlib, os
import numpy as np, pandas as pd
ROOT = os.environ["B4_DATA"]; HERE = os.path.dirname(os.path.abspath(__file__)); RES = HERE + "/../results"
SEC, TAF, CAT = 20.60e-6, 0.000195, 0.00005      # config/default.yaml live_model, 2026-04-04 rates used for all years

def load(split="FIT"):
    """Signals + outcomes. split 'FIT', or 'ALL' (needs finalists.json)."""
    sig = pd.read_parquet(f"{ROOT}/panel_sig.parquet"); out = pd.read_parquet(f"{ROOT}/panel_out.parquet")
    if split == "FIT": out = out[out.split == "FIT"]
    else:
        assert os.path.exists(f"{RES}/finalists.json"), "finalists not frozen: VALID / TEST stay closed"
        out = pd.concat([out, pd.read_parquet(f"{ROOT}/panel_out_TEST.parquet")])
    d = sig.merge(out.drop(columns="split"), on=["date", "sym", "c"], how="inner")
    q = pd.read_csv(f"{RES}/t4_spreads.csv", dtype={"year": str}).set_index(["sym", "year"]).spread_usd
    y = d.date.str[:4]; sp = lambda s: np.maximum(0.01, q.reindex(pd.MultiIndex.from_arrays([s, y])).to_numpy())
    d["cost"], d["cost_sf"] = leg_cost(d.px, sp(d.sym)); a, b = leg_cost(d.px_spy, sp(pd.Series("SPY", index=d.index)))
    d["cost_h"], d["cost_h_sf"] = d.cost + d.beta * a, d.cost_sf + d.beta * b
    d["r_unit"] = 0.25 * d.atr * 1e4      # bp per 1R
    return d

def leg_cost(px, spread):
    """(full, spread + fees only) round-trip cost in bp of one leg at raw price px."""
    fees = 1e4 * (SEC + (TAF + 2 * CAT) / px); sp = 1e4 * spread / px
    return 1.0 + np.maximum(100.0 / px, 1.0) + sp + fees, sp + fees

def gross(d, form="hed", hold="eod", entry="e"):
    """Long-the-ETF return in bp before costs; 'hed' subtracts beta x SPY."""
    r = d[f"f_{entry}_{hold}"]; return 1e4 * (r - d.beta * d[f"m_{entry}_{hold}"] if form == "hed" else r)

def pick(d, leg, names=("CORE",), min_names=8):
    """One row per (date, c): the leader (highest z, > 0) or laggard (lowest z, < 0) among eligible names."""
    e = d[d.elig & d.group.isin(names)]; e = e[e.groupby(["date", "c"]).sym.transform("size") >= min_names]
    g = e.groupby(["date", "c"]).z; p = e.loc[g.idxmax() if leg == "leader" else g.idxmin()]
    return p[p.z > 0] if leg == "leader" else p[p.z < 0]

def side(leg, direction): return (1 if leg == "leader" else -1) * (1 if direction == "follow" else -1)

def nw_t(x, lags=5):
    x = np.asarray(x, float); x = x[np.isfinite(x)]; n = len(x); m = x.mean(); u = x - m; v = u @ u / n
    for k in range(1, lags + 1): v += 2 * (1 - k / (lags + 1)) * (u[k:] @ u[:-k]) / n
    se = np.sqrt(v / n); return m, se, m / se

def summary(s):
    """s = daily net series (index = date). Mean, day t, w/o best 1 / 2 days, best-day share."""
    s = s.dropna(); n = len(s); o = np.sort(s.values); se = s.std(ddof=1) / np.sqrt(n); tot = s.sum()
    return dict(n=n, mean=s.mean(), se=se, t=s.mean() / se, wo1=o[:-1].mean(), wo2=o[:-2].mean(), best_share=o[-1] / tot if tot > 0 else np.nan)

if __name__ == "__main__":     # cost check against mcf.costs.lot_costs
    import sys; sys.path.insert(0, HERE + "/../../../.."); from mcf import costs; from mcf.config import load_config
    m = costs.live_model(load_config())
    for px in (19.0, 45.0, 180.0, 690.0):
        c = costs.lot_costs(1, px, 100, [(100, px, "flatten")], None, "2026-12-23", m)["total"] / (px * 100) * 1e4
        full, _ = leg_cost(px, 0.01); print(px, round(c, 4), round(full - 100 / px, 4)); assert abs(c - (full - 100 / px)) < 0.02
