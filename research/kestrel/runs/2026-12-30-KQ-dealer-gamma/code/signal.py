"""KQ-05 dealer gamma: the 09:50 signal, exactly as registered in PREREG.md (section 4).

Educational only - not financial advice.

Inputs ONLY: data/oi.csv.gz (start-of-day open interest of SPY contracts expiring on the session) and data/facts.csv
(decision-time facts: 09:50 price, prior close, trailing 20-session realised vol, calendar flags).
This script never opens spy_1min.csv.gz and writes no outcome column: nothing after 09:50 enters it.

Outputs: data/signal.csv (one row per session) and data/signal_cuts.json (DEV-only cut points and scaling constants,
frozen for the HOLDOUT).

Run:  python3 code/signal.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

RUN = Path(__file__).resolve().parents[1]
DATA = RUN / "data"

# ---- registered constants (PREREG.md section 4) -----------------------------------------------------------------
SIGMA_FLOOR = 0.08                 # annualised; floor on the trailing 20-session realised vol
MIN_PER_SESSION = 390.0            # regular-hours minutes in a full session
DAYS_PER_YEAR = 252.0
MIN_0950_TO_CLOSE_FULL = 370.0     # 09:50 -> 16:00
MIN_0950_TO_CLOSE_HALF = 190.0     # 09:50 -> 13:00 (half days; signal computed, session excluded from every test)
RATE = 0.0                         # no interest, no dividend
CONTRACT_MULT = 100.0
# Stale OI, decided from the date stamp alone (critic change before freeze, PREREG.md section 12):
#  - stamp older than D-1 in any era (2024-06-10, two sessions old);
#  - stamp D-1 while the feed still used the "same day (D)" label, i.e. before 2024-09-23: one publication behind
#    (2024-03-08, 2024-05-06, 2024-06-07).
STAMP_SWITCH = "2024-09-23"        # first session of the "prior session (D-1)" label era (BUILD.md)


def is_stale(session: str, convention: str) -> bool:
    return convention == "older than D-1" or (session < STAMP_SWITCH and convention == "prior session (D-1)")
DEV_START, DEV_END = "2024-03-01", "2025-12-31"
HOLD_START, HOLD_END = "2026-01-02", "2026-12-29"
LOCK_START, LOCK_END = "2024-11-01", "2025-02-28"
PCT_WINDOW, PCT_MIN = 60, 40       # trailing percentile: previous 60 valid sessions of the same segment, at least 40


def bs_gamma(spot: float, strikes: np.ndarray, sigma: float, t_years: float) -> np.ndarray:
    """Black-Scholes gamma per share (same for calls and puts), r = 0, no dividend."""
    vol = sigma * math.sqrt(t_years)
    d1 = (np.log(spot / strikes) + (RATE + 0.5 * sigma * sigma) * t_years) / vol
    return np.exp(-0.5 * d1 * d1) / math.sqrt(2.0 * math.pi) / (spot * vol)


def dollar_gamma(oi: pd.DataFrame, spot: float, sigma: float, t_years: float) -> tuple[float, float]:
    """(call, put) dollar gamma per 1% move of SPY: sum of gamma x OI x 100 x S^2 x 0.01."""
    g = bs_gamma(spot, oi["strike"].to_numpy(float), sigma, t_years)
    dollars = g * oi["open_interest"].to_numpy(float) * CONTRACT_MULT * spot * spot * 0.01
    is_call = (oi["type"] == "call").to_numpy()
    return float(dollars[is_call].sum()), float(dollars[~is_call].sum())


def trailing_pct(values: pd.Series, ok: pd.Series, segment: pd.Series) -> pd.Series:
    """Share of the previous PCT_WINDOW valid sessions (same segment, strictly before the session) whose value is
    below today's value (ties count half). NaN with fewer than PCT_MIN previous valid sessions."""
    out = pd.Series(np.nan, index=values.index)
    for seg in sorted(segment.unique()):
        idx = [i for i in values.index[segment == seg] if ok[i] and not np.isnan(values[i])]
        for pos, i in enumerate(idx):
            past = values.loc[idx[max(0, pos - PCT_WINDOW):pos]].to_numpy(float)
            if len(past) >= PCT_MIN:
                out[i] = ((past < values[i]).sum() + 0.5 * (past == values[i]).sum()) / len(past)
    return out


def main() -> None:
    facts = pd.read_csv(DATA / "facts.csv", dtype={"session": str})
    oi_all = pd.read_csv(DATA / "oi.csv.gz", dtype={"session": str, "open_interest_date": str})
    assert not ((oi_all["session"] >= LOCK_START) & (oi_all["session"] <= LOCK_END)).any()
    assert not ((facts["session"] >= LOCK_START) & (facts["session"] <= LOCK_END)).any()
    oi_all["open_interest"] = pd.to_numeric(oi_all["open_interest"], errors="coerce").fillna(0.0)
    oi_all = oi_all[oi_all["open_interest"] > 0]
    by_session = {s: g for s, g in oi_all.groupby("session")}

    rows = []
    for f in facts.itertuples(index=False):
        s = f.session
        half = int(f.is_half_day) == 1
        has_vol = not pd.isna(f.rv20_ann)
        stale = is_stale(s, str(f.oi_date_convention))
        oi = by_session.get(s)
        has_oi = oi is not None and int(f.oi_locked) == 0 and int(f.oi_thin) == 0
        valid = has_oi and has_vol and not half and not stale
        reason = ("" if valid else
                  "no_oi" if not has_oi else "stale_oi" if stale else "no_rv20" if not has_vol else "half_day")
        block = ("DEV" if DEV_START <= s <= DEV_END else "HOLDOUT" if HOLD_START <= s <= HOLD_END else "")
        row = {"session": s, "weekday": f.weekday, "block": block, "segment": "2024" if s < LOCK_START else "2025_26",
               "valid": int(valid), "excluded_reason": reason, "is_half_day": int(f.is_half_day),
               "is_monthly_opex": int(f.is_monthly_opex), "oi_date_convention": f.oi_date_convention,
               "px_0950": f.px_0950, "prior_close": f.prior_close, "rv20_ann": f.rv20_ann}
        if has_oi and has_vol and not stale:
            sigma = max(float(f.rv20_ann), SIGMA_FLOOR)
            spot = float(f.px_0950)
            t = (MIN_0950_TO_CLOSE_HALF if half else MIN_0950_TO_CLOSE_FULL) / MIN_PER_SESSION / DAYS_PER_YEAR
            call, put = dollar_gamma(oi, spot, sigma, t)
            band = spot * sigma / math.sqrt(DAYS_PER_YEAR)          # one expected daily move, dollars
            row.update(sigma_used=sigma, t_years=t, band_usd=band, gex_call=call, gex_put=put, gex_net=call - put,
                       gex_gross=call + put, ngr=(call - put) / (call + put) if call + put > 0 else np.nan)
            # ALT1: same build at the prior close, a full session to expiry (known before the open)
            if not pd.isna(f.prior_close):
                c1, p1 = dollar_gamma(oi, float(f.prior_close), sigma, 1.0 / DAYS_PER_YEAR)
                row["alt1_ngr_prior_close"] = (c1 - p1) / (c1 + p1) if c1 + p1 > 0 else np.nan
            # ALT2: no option model. Call minus put OI over call plus put OI, strikes within one expected daily move
            near = oi[(oi["strike"] >= spot - band) & (oi["strike"] <= spot + band)]
            c2 = float(near.loc[near["type"] == "call", "open_interest"].sum())
            p2 = float(near.loc[near["type"] == "put", "open_interest"].sum())
            row["alt2_oi_imbalance"] = (c2 - p2) / (c2 + p2) if c2 + p2 > 0 else np.nan
            row["alt2_n_strikes"] = int(near["strike"].nunique())
            # pin strike: largest call+put OI within the band; ties -> nearest to the 09:50 price, then the lower
            tot = near.groupby("strike")["open_interest"].sum()
            if len(tot):
                cand = pd.DataFrame({"oi": tot, "dist": (tot.index.to_numpy(float) - spot).__abs__()}, index=tot.index)
                cand = cand.reset_index().sort_values(["oi", "dist", "strike"], ascending=[False, True, True])
                k = float(cand.iloc[0]["strike"])
                row.update(pin_strike=k, pin_oi=float(cand.iloc[0]["oi"]), pin_mirror=2.0 * spot - k,
                           pin_dist_bp=abs(k - spot) / spot * 1e4)
        rows.append(row)

    sig = pd.DataFrame(rows)
    ok = sig["valid"] == 1
    sig["ngr_pct60"] = trailing_pct(sig["ngr"], ok, sig["segment"])
    sig["gross_pct60"] = trailing_pct(sig["gex_gross"], ok, sig["segment"])

    # DEV-only cut points and scaling constants, frozen for the HOLDOUT (no outcome involved)
    dev = sig[ok & (sig["block"] == "DEV")]
    cuts = {"source": "DEV valid sessions only (2024-03-01..2025-12-31, locked block excluded)", "n_dev": int(len(dev))}
    for col in ("ngr", "alt1_ngr_prior_close", "alt2_oi_imbalance"):
        v = dev[col].dropna()
        cuts[col] = {"n": int(len(v)), "t1": float(v.quantile(1 / 3)), "t2": float(v.quantile(2 / 3)),
                     "mean": float(v.mean()), "sd": float(v.std(ddof=1))}
    (DATA / "signal_cuts.json").write_text(json.dumps(cuts, indent=1))

    def regime(v: pd.Series, c: dict) -> pd.Series:
        r = pd.Series(np.where(v <= c["t1"], "low", np.where(v <= c["t2"], "mid", "high")), index=v.index)
        return r.where(v.notna() & ok, "")

    sig["ngr_regime"] = regime(sig["ngr"], cuts["ngr"])
    sig["ngr_z"] = ((sig["ngr"] - cuts["ngr"]["mean"]) / cuts["ngr"]["sd"]).where(ok)
    sig["alt1_regime"] = regime(sig["alt1_ngr_prior_close"], cuts["alt1_ngr_prior_close"])
    sig["alt1_z"] = ((sig["alt1_ngr_prior_close"] - cuts["alt1_ngr_prior_close"]["mean"])
                     / cuts["alt1_ngr_prior_close"]["sd"]).where(ok)
    sig["alt2_regime"] = regime(sig["alt2_oi_imbalance"], cuts["alt2_oi_imbalance"])
    sig["alt2_z"] = ((sig["alt2_oi_imbalance"] - cuts["alt2_oi_imbalance"]["mean"])
                     / cuts["alt2_oi_imbalance"]["sd"]).where(ok)
    sig.to_csv(DATA / "signal.csv", index=False, float_format="%.6g")

    # ---- distribution report (signal only; no outcome exists in this script) ----
    pd.set_option("display.width", 200)
    print("sessions", len(sig), "valid", int(ok.sum()))
    print(sig.groupby(["block", "valid"]).size().to_string())
    print(sig.loc[~ok, "excluded_reason"].value_counts().to_string())
    print(json.dumps(cuts, indent=1))
    q = [0, .05, .25, .5, .75, .95, 1]
    cols = ["ngr", "alt1_ngr_prior_close", "alt2_oi_imbalance", "gex_net", "gex_gross", "sigma_used", "pin_dist_bp",
            "alt2_n_strikes", "ngr_pct60", "gross_pct60"]
    for b in ("DEV", "HOLDOUT"):
        d = sig[ok & (sig["block"] == b)]
        print(b, len(d))
        print(d[cols].quantile(q).T.to_string())
        print("mean/sd ngr", d["ngr"].mean(), d["ngr"].std(), "share ngr>0", (d["ngr"] > 0).mean())
        print("regimes", d["ngr_regime"].value_counts().to_dict(), "pct60 available", int(d["ngr_pct60"].notna().sum()))
        print("floor binds", int((d["rv20_ann"] < SIGMA_FLOOR).sum()))
        print("ngr by weekday\n", d.groupby("weekday")["ngr"].agg(["count", "mean", "median"]).to_string())
        print("gross by weekday (median $bn)\n", (d.groupby("weekday")["gex_gross"].median() / 1e9).to_string())
        print("ngr by convention\n", d.groupby("oi_date_convention")["ngr"].agg(["count", "mean", "median"]).to_string())
        print("opex ngr", d.groupby("is_monthly_opex")["ngr"].agg(["count", "mean"]).to_string())
    v = sig[ok]
    print("corr\n", v[["ngr", "alt1_ngr_prior_close", "alt2_oi_imbalance", "ngr_pct60", "gross_pct60"]].corr(method="spearman").round(3).to_string())
    print("ngr lag-1 autocorr (valid, in order)", v["ngr"].autocorr(1), "lag5", v["ngr"].autocorr(5))
    gap = (v["px_0950"] / v["prior_close"] - 1) * 1e4
    print("spearman ngr vs prior-close->09:50 move (bp) [decision-time input, not an outcome]",
          v["ngr"].rank().corr(gap.rank()), " same for alt1:", v["alt1_ngr_prior_close"].rank().corr(gap.rank()))
    print("pin strike is multiple of $5:", (v["pin_strike"] % 5 == 0).mean(), " $10:", (v["pin_strike"] % 10 == 0).mean(),
          " pin below spot:", (v["pin_strike"] < v["px_0950"]).mean(), " pin_dist<5bp:", (v["pin_dist_bp"] < 5).mean())


if __name__ == "__main__":
    main()
