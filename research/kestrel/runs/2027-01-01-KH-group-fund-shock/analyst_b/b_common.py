"""Educational only - not financial advice.
KH-15 ANALYST B (lane B: lift over the member's own state).  Shared loaders, matcher and statistics.
Opens DEV files only (asserted).  Bar study on 2-year history bars (DEV-score 2025-09-09..2026-05-21)."""
from __future__ import annotations
import math, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/kwt")
from mcf.analytics.robust import day_t

O = "/home/user/kh15-scratch/"
HERE = os.path.dirname(os.path.abspath(__file__))
KEPT = ["SEMI", "BIO", "GOLD", "ENER", "BANK", "HOME", "SOFT"]      # CHINA dropped by the group floor (BUILD 1.2)
FACTS = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20",
         "rng_sofar", "rng_30", "mv_open", "z1", "rvol_sofar", "rvol_5", "vwap_dist"]
UCOLS = ["session", "t", "event_id", "fund", "group", "src_group", "joint", "fund_z", "tag_kind", "rot_excl", "symbol",
         "y", "m0", "bin", "z1_bin", "rng30_t3", "rvol_t3", "is_event", "n_cand", "n_ranked", "n_y1", "block",
         "has_sigma"] + FACTS + [f + "_pr" for f in FACTS]
PCOLS = ["session", "t", "symbol", "group", "y", "m0", "bin", "pool_ok", "pool_ok_strict", "block", "n_ranked",
         "n_y1"] + FACTS + [f + "_pr" for f in FACTS]


def _dev(path):
    assert "holdout" not in path and "locked" not in path, path
    return O + path


def load_units():
    u = pd.read_parquet(_dev("units15_dev.parquet"), columns=UCOLS)
    assert u.session.min() >= "2025-09-09" and u.session.max() <= "2026-05-21" and set(u.block) == {"dev"}
    return u.reset_index(drop=True)


def load_pool(cols=PCOLS):
    p = pd.read_parquet(_dev("pool15_dev.parquet"), columns=cols)
    assert p.session.min() >= "2025-09-09" and p.session.max() <= "2026-05-21"
    return p


def load_shocks():
    s = pd.read_parquet(_dev("shocks15_dev.parquet"))
    assert s.session.max() <= "2026-05-21"
    return s


def match(units: pd.DataFrame, pool: pd.DataFrame, ok="pool_ok", k=5, extra_cols=()):
    """Own matcher (written apart from the builder's): same session, minute and bin; pool row ok, not in the unit's
    tagged group, not the unit itself; k nearest by |M0 difference|, ties A-Z.  Returns pairs (uid = units index)."""
    p = pool[pool[ok]].sort_values(["session", "t", "bin", "symbol"], kind="stable")
    keys = ["session", "t", "bin"]
    out = []
    pg = {k_: g for k_, g in p.groupby(keys, sort=False)}
    for key, uu in units.groupby(keys, sort=False):
        c = pg.get(key)
        if c is None:
            continue
        cg, cs, cm, cy = c.group.to_numpy(str), c.symbol.to_numpy(str), c.m0.to_numpy(float), c.y.to_numpy(float)
        ex = {x: c[x].to_numpy(float) for x in extra_cols}
        for uid, g, sym, m in zip(uu.index, uu.group.to_numpy(str), uu.symbol.to_numpy(str), uu.m0.to_numpy(float)):
            sel = np.nonzero((cg != g) & (cs != sym))[0]
            if not len(sel):
                continue
            d = np.abs(cm[sel] - m)
            o = np.lexsort((cs[sel], d))[:k]
            j = sel[o]
            df = {"uid": uid, "ctl_rank": np.arange(1, len(j) + 1), "ctl_symbol": cs[j], "ctl_y": cy[j],
                  "ctl_m0": cm[j], "d_m0": d[o], "n_cand": len(sel)}
            for x in extra_cols:
                df[x] = ex[x][j]
            out.append(pd.DataFrame(df))
    return pd.concat(out, ignore_index=True)


def nw_t(x, L=5):
    x = np.asarray(x, float); n = len(x)
    if n <= L + 2:
        return float("nan")
    e = x - x.mean()
    v = (e @ e) / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else float("nan")


def stat(per: pd.Series, n_units: int, label: str, **kw) -> dict:
    """per = one value a session (index = session).  Mean of session values; w/o best day / top 2 = the same mean
    without the 1 / 2 sessions that help the sign of the mean most; best-day share = that session's value over the
    sum of all session values; day t = robust.day_t; carry t = Newey-West, 5 session lags."""
    x = per.dropna()
    n = len(x); m = x.mean() if n else float("nan")
    sg = 1 if m >= 0 else -1
    o = (x * sg).sort_values(ascending=False)
    wo1 = sg * o.iloc[1:].mean() if n > 1 else float("nan")
    wo2 = sg * o.iloc[2:].mean() if n > 2 else float("nan")
    tot = o.sum()
    r = {"row": label, "n": int(n_units), "sessions": int(n), "mean_pts": 100 * m, "wo_best_pts": 100 * wo1,
         "wo_top2_pts": 100 * wo2, "best_day": o.index[0] if n else "", "best_day_share": float(o.iloc[0] / tot) if n and tot > 0 else float("nan"),
         "day_t": day_t(x.tolist()), "carry_t": nw_t(x.to_numpy()), "sd_pts": 100 * x.std(ddof=1) if n > 1 else float("nan")}
    r.update(kw)
    return r


def lift_rows(units: pd.DataFrame, pairs: pd.DataFrame):
    """Per unit: y - mean y of its controls (units with no control dropped).  Returns unit frame with d, cy."""
    g = pairs.groupby("uid").agg(cy=("ctl_y", "mean"), cm0=("ctl_m0", "mean"), nc=("ctl_y", "size"))
    u = units.join(g, how="inner")
    u["d"] = u.y.astype(float) - u.cy
    return u


def lift_stat(u: pd.DataFrame, label: str, col="d", **kw) -> dict:
    per = u.groupby("session")[col].mean()
    hr, cr = u.y.mean(), u.cy.mean()
    return stat(per, len(u), label, unit_hit_pct=100 * hr, ctl_hit_pct=100 * cr, ratio=hr / cr if cr > 0 else float("nan"),
                pooled_unit_mean_pts=100 * u[col].mean(), events=int(u.event_id.nunique()), **kw)
