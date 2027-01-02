"""Setup Generator tradability mask TRAD1 (WK-06, 2027-01-02). REPORT ONLY, default OFF.

Why: the quick screen ranks specs on every first signal, but Live refuses many of them (64% of non-Graveyard signals
were skipped in the week of 12-28; research/week_review_1231/REVIEW.md) and the tier-1 gate charges less than LR8
(A10: 100 of 284 tier-1 specs lose on their 2026 block under LR8). With `--tradability` the run ALSO builds a second
pick list on the trades Live would plausibly take and prints both side by side. Seating, modules, config, registry and
ledger keep the CURRENT basis; no live filter is changed (PROT-19 / 20 / 22 / 32).

ONE configuration, pre-registered in research/week_review_1231/wk06/PREREG.md (research branch) before any run. A first
signal (first qualifying bar per symbol-day) is DROPPED (signal consumed) when at the signal bar:
  1. price < $5
  2. cost filter, EXACT (runner._realism): (2 x (1c + 1 bp x price) + 2c) / stop distance > 0.15R,
     stop distance = 0.25 x daily ATR x the geometry's stop (0.5 for t1s05 / t05s05, else 1.0)
  3. spread, PROXY (GW17 research/bdi/greenweek_0102/gates/spread_model.json; AUC 0.756, over-blocks): predicted median
     spread > min(30 bp, 25% of the stop distance)
  4. shorts only, PROXY (weak, hindsight): symbol not shortable + easy_to_borrow in data/universe.csv
Kept trades are scored on LR8-basis R: screen R - ((1.4 bp short | 0.2 bp long) + 3 bp on stop fills) / (0.25 x ATR in
bp) (the A10 / B3 top-up; every holdtr trade counts as a stop fill).

Caveat (always printed): masking removes losers, so the masked tier 1 looks better on the 2-year screen BY
CONSTRUCTION. It is a reps / tradability view, never evidence of edge. GW17: the exact cost filter carries nearly all
of the gate lift (+0.029R of +0.030R, 2-year backtest); the spread proxy adds ~0; the borrow proxy is weak.
Educational only - not financial advice.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
UNIVERSE = ROOT / "data" / "universe.csv"
STOPFRAC = {"t05s1": 1.0, "t1s1": 1.0, "t1s05": 0.5, "t05s05": 0.5, "hold": 1.0, "holdtr": 1.0}
# GW17 spread model, frozen: log(spread bp) = b0 + b1 log(price) + b2 log(adv $) + tod-bucket dummies (base < 10:00)
SPREAD_BETA = (10.56075898786499, 0.2934441314499344, -0.47896490259775126, -0.06445388973411276,
               -0.18722003699409973, -0.21598455941293834, -0.2574343137806986)
SPREAD_TOD = (1000, 1100, 1300, 1430)
CONFIG = {
    "id": "TRAD1", "prereg": "research/week_review_1231/wk06/PREREG.md (research branch)", "configs_tried": 1,
    "min_price": 5.0,
    "cost_filter_r": 0.15, "slip_per_share": 0.01, "slip_bps": 1.0, "stop_slip_per_share": 0.02,
    "max_spread_bps": 30.0, "max_spread_risk_frac": 0.25,
    "spread_model": "GW17 OLS (research/bdi/greenweek_0102/gates/spread_model.json): PROXY, AUC 0.756, over-blocks",
    "etb": "shorts: shortable AND easy_to_borrow in data/universe.csv at run time: PROXY, weak, hindsight",
    "lr8_topup_bps": {"short": 1.4, "long": 0.2, "stop_fill": 3.0},
    "blocked_signal": "consumed (no later bar that symbol-day)",
    "source": "2-year screen",
}
CAVEAT = ("Masking removes losers, so the masked tier 1 looks better on the 2-year screen by construction: a reps / "
          "tradability view, not evidence of edge. Seating keeps the current basis.")
REASONS = ("price", "cost", "spread", "borrow")
COLS = ("t_px", "t_rvbps")       # panel columns built only with tradability on (data.build_month)


def spread_pred_bps(px, adv, tod) -> np.ndarray:
    """GW17 proxy: predicted MEDIAN quoted spread in bp at the decision bar."""
    px, adv, tod = (np.asarray(v, np.float64) for v in (px, adv, tod))
    b = np.digitize(tod, SPREAD_TOD)
    with np.errstate(all="ignore"):
        mu = SPREAD_BETA[0] + SPREAD_BETA[1] * np.log(px) + SPREAD_BETA[2] * np.log(adv)
    for i in range(1, 5):
        mu = mu + SPREAD_BETA[2 + i] * (b == i)
    return np.exp(mu)


def blocks(px, rv_bps, adv, tod, side: str, geom: str, etb=None) -> dict:
    """reason -> bool array (True = Live would refuse this first signal). px = bar close, rv_bps = 0.25 x daily ATR in
    bp of price (the screen's 1R), etb = bool array 'shortable + easy to borrow' (None = borrow not checked)."""
    px, rv = np.asarray(px, np.float64), np.asarray(rv_bps, np.float64)
    c = CONFIG
    with np.errstate(all="ignore"):
        stop_bps = rv * STOPFRAC[geom]
        risk_ps = px * stop_bps / 1e4
        cost_r = (2 * (c["slip_per_share"] + px * c["slip_bps"] / 1e4) + c["stop_slip_per_share"]) / risk_ps
        sp = spread_pred_bps(px, adv, tod)
        out = {"price": ~(px >= c["min_price"]),
               "cost": ~(cost_r <= c["cost_filter_r"]),              # NaN / zero stop distance -> blocked
               "spread": ~(sp <= np.minimum(c["max_spread_bps"], c["max_spread_risk_frac"] * stop_bps))}
    out["borrow"] = (~np.asarray(etb, bool)) if (side == "short" and etb is not None) else np.zeros(len(px), bool)
    return out


def lr8_r(r, rv_bps, side: str, geom: str) -> np.ndarray:
    """Screen R (engine costs) -> LR8-basis R (A10 / B3 top-up)."""
    r, rv = np.asarray(r, np.float64), np.asarray(rv_bps, np.float64)
    t = CONFIG["lr8_topup_bps"]
    stop = np.ones(r.shape, bool) if geom == "holdtr" else (r <= -STOPFRAC[geom])
    with np.errstate(all="ignore"):
        return r - (t[side] + t["stop_fill"] * stop) / rv


def etb_symbols(path: Path = UNIVERSE) -> tuple[set | None, str]:
    """Symbols flagged shortable AND easy_to_borrow in the universe file; (None, why) when it cannot be read."""
    try:
        import pandas as pd

        u = pd.read_csv(path, usecols=lambda c: c in ("symbol", "shortable", "easy_to_borrow", "built_at"))
        tf = lambda s: s.astype(str).str.lower().isin(("true", "1"))   # noqa: E731
        ok = set(u.loc[tf(u["shortable"]) & tf(u["easy_to_borrow"]), "symbol"].astype(str))
        built = str(u["built_at"].iloc[0])[:10] if "built_at" in u and len(u) else "n/a"
        return ok, f"{path.name} built {built}: {len(ok)} of {len(u)} symbols shortable + easy to borrow"
    except Exception as e:  # noqa: BLE001 - report only: without the file the borrow rule is simply not applied
        return None, f"borrow rule NOT applied ({type(e).__name__} reading {path.name})"


def prepare(P, etb: set | None = None, etb_note: str = "") -> None:
    """Attach the per-symbol borrow flags to the panel (before forking screen workers)."""
    missing = [k for k in COLS if k not in P.a]
    if missing:
        raise ValueError(f"panel has no tradability columns {missing}: load it with data.load(tradability=True)")
    P.__dict__["_trad_etb"] = None if etb is None else np.array([str(s) in etb for s in P.sym_names], bool)
    P.__dict__["_trad_etb_note"] = etb_note


def apply(P, side: str, geom: str, idx: np.ndarray, r: np.ndarray):
    """First-signal rows `idx` with screen R `r` -> (kept idx, kept LR8 R, info). info: signals, kept, blocked share
    and the share blocked by each rule (a signal can fail several)."""
    etb = P.__dict__.get("_trad_etb")
    rv = P.a["t_rvbps"][idx]
    b = blocks(P.a["t_px"][idx], rv, P.a["adv20"][idx], P.a["tod"][idx], side, geom,
               None if etb is None else etb[P.sym_codes[idx]])
    bad = np.zeros(len(idx), bool)
    for k in REASONS:
        bad |= b[k]
    r8 = lr8_r(r, rv, side, geom)
    keep = ~bad & np.isfinite(r8)
    n = len(idx)
    sh = lambda m: round(float(m.mean()), 3) if n else None   # noqa: E731
    info = {"signals": int(n), "kept": int(keep.sum()), "blocked_share": sh(~keep),
            "by_rule": {k: sh(b[k]) for k in REASONS},
            "lr8_topup_avg_r": round(float((r[keep] - r8[keep]).mean()), 4) if keep.any() else None}
    return idx[keep], r8[keep], info
