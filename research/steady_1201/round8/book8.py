"""ROUND 8 evaluation helpers: join candidates and simulations, build config trade lists, controls, diagnostics.
Educational only - not financial advice."""
import json, math
from pathlib import Path
import numpy as np, pandas as pd
import r8lib as L


def load(split):
    c = pd.read_parquet(L.DATA / f"cand_{split}.parquet")
    s = pd.read_parquet(L.DATA / f"sim_{split}.parquet").drop(columns=["set", "t5"], errors="ignore")
    L.assert_open(min(c.day)); assert not c.day.between(*L.LOCK).any()
    m = c.merge(s, on=["day", "i", "sym"], how="left")
    m["ok"] = m["ok"].fillna(False).astype(bool)
    days = json.load(open(L.HERE / "out/days.json"))[split]
    return m, days


def grid():
    G = []
    for st, Ks, Hs in (("T5", (1, 2, 5), L.HOLDS_T5), ("F5", (1, 2), L.HOLDS_F5)):
        for K in Ks:
            for H in Hs:
                for C in L.CANCELS:
                    if H != "close" and C >= H:
                        continue
                    for X in ("P", "M"):
                        G.append(dict(set=st, K=K, C=C, H=H, X=X))
    return G


def cname(g):
    return f"{g['set']}_K{g['K']}_C{g['C']}_H{g['H']}_X{g['X']}"


def sign_control(sim, cfg, days, rule="N", reps=200, seed=0):
    """same names / times, random side (the other side's simulation of the same order book), same execution."""
    base = L.trades_from(sim, cfg, rule)
    if not len(base):
        return np.nan, np.nan
    s = sim[(sim.set == cfg["set"]) & sim.ok & (sim.kind != "rand")]
    # rebuild the selected rows to flip
    sel = s.set_index(["day", "i", "sym"]).loc[list(zip(base.date, base.i, base.sym))].reset_index()
    rng = np.random.default_rng(seed); out = []
    for _ in range(reps):
        f = rng.random(len(sel)) < 0.5
        T = L.price_trades(sel, cfg, rule, sides=f)
        F = T[T.filled]
        out.append(F.R.mean() if len(F) else np.nan)
    out = np.array(out)
    return float(np.nanmean(out)), float(np.nanpercentile(out, 95))


def rand_names(sim, cfg, rule="N"):
    """random-name control (T5 set only): 3 random eligible names per decision time, random side, same execution."""
    s = sim[(sim.set == "T5") & sim.ok & (sim.kind == "rand")]
    if cfg["set"] != "T5" or not len(s) or f"xb_{cfg['H']}" not in s:
        return None
    s = s[np.isfinite(s[f"xb_{cfg['H']}"])]
    T = L.price_trades(s, cfg, rule)
    F = T[T.filled]
    return {"n": int(len(F)), "fill": float(T.filled.mean()), "R": float(F.R.mean()), "gross": float(F.gross.mean()),
            "mid_move": float(F.mid_move.mean())}


def diag(T):
    """fill rate, adverse selection and decomposition for a trade list (all orders, filled or not)."""
    F, U = T[T.filled], T[~T.filled]
    d = {"orders": int(len(T)), "fill_rate": float(T.filled.mean()) if len(T) else np.nan,
         "fill_rate_L": float(T[T.side > 0].filled.mean()) if (T.side > 0).any() else np.nan,
         "fill_rate_S": float(T[T.side < 0].filled.mean()) if (T.side < 0).any() else np.nan,
         "mkt_gross_filled": float(F.mkt_gross.mean()), "mkt_gross_unfilled": float(U.mkt_gross.mean()) if len(U) else np.nan,
         "mid_from_post_filled": float(F.mid_move.mean()), "mid_from_post_unfilled": float(U.mid_move.mean()) if len(U) else np.nan,
         "drift_to_cancel_end_filled": float(F.drift_c.mean()),
         "gross": float(F.gross.mean()), "spread_capt": float(F.spread.mean()), "cost": float(F.cost.mean()),
         "net_bps": float(F.net.mean()), "R": float(F.R.mean()), "R_adj": float(F.R_adj.mean()),
         "w": float(F.w.mean()), "spr_bps": float(F.spr_bps.mean()), "exit_passive": float(F.xpass.mean())}
    return d
