"""ROUND 3 signal definitions (indicator states -> desired side) and the config registry. Every config listed here
was evaluated on FIT exactly once (out/configs_fit.jsonl). Educational only - not financial advice."""
import numpy as np, pandas as pd

FOLDS_A = {"F1": ["2024-10", "2025-03"], "F2": ["2025-04", "2025-05"], "F3": ["2025-06", "2025-07"], "F4": ["2025-08", "2025-09"]}
FOLDS_B = {"F1": ["2026-04", "2026-05"], "F2": ["2026-06"], "F3": ["2026-07"]}


def sg(x, th=0.0):
    x = np.asarray(x, float)
    return np.where(x > th, 1, np.where(x < -th, -1, 0))


def agree(*cols):
    m = np.vstack(cols)
    a = np.all(m == m[0], axis=0) & (m[0] != 0)
    return np.where(a, m[0], 0)


def ind_a(D):
    """A indicators on the underlying, each in {-1, 0, +1}"""
    return dict(
        mtf=agree(sg(D.s5), sg(D.s15), sg(D.s60)),                     # 5/15/60-minute EMA slopes agree
        vw=sg(D.vwap),                                                  # side of session VWAP
        orb=np.asarray(D.orb), orbf=np.asarray(D.orb_fail),             # opening-range (30 min) break / failed break
        br=np.where(D.breadth > 0.6, 1, np.where(D.breadth < 0.4, -1, 0)),   # share of components above their VWAP
        vx=-sg(D.vxx30, 20),                                            # VXX 30-minute slope (falling = +1)
        clv=np.where(D.clv_prev > 0.7, 1, np.where(D.clv_prev < 0.3, -1, 0)),  # prior-day close location
        dret=sg(D.ret_open, 0.5), gap=sg(D.gap, 0.3), drive10=sg(D.ret_open, 1.0), drive05=sg(D.ret_open, 0.5),
        br80=np.where(D.breadth >= 0.8, 1, np.where(D.breadth <= 0.2, -1, 0)))


def ind_b(D):
    return dict(react=sg(D.react, 1.0), react2=sg(D.react, 2.0), rvol2=(D.rvol >= 2).to_numpy(), rvol3=(D.rvol >= 3).to_numpy(),
                vw=sg(D.vwap), clv=np.where(D.clv > 0.6, 1, np.where(D.clv < 0.4, -1, 0)),
                xs=sg(np.sign(D.react) * 1e4 * D.sig20 * np.abs(D.react) - D.spy_w.fillna(0) * 1.0, 0),   # stock beat SPY in its direction
                last5=sg(D.last5, 0.0), pre=D.pre.to_numpy().astype(bool), react05=sg(D.react, 0.5), rvol15=(D.rvol >= 1.5).to_numpy())


# name: (signal(I) -> side array, times or W, H, k, note)
A = {
 "A01": (lambda I: agree(I["mtf"], I["vw"], I["orb"], I["br"]), [630], 999, 5, "trend4 @10:30 (MTF EMA + VWAP + ORB30 + breadth), to close"),
 "A02": (lambda I: agree(I["mtf"], I["vw"], I["orb"], I["br"], I["vx"]), [630], 999, 5, "trend5 = trend4 + VXX slope, @10:30, to close"),
 "A03": (lambda I: agree(I["mtf"], I["vw"], I["orb"], I["br"]), [630, 660, 720], 999, 5, "trend4, first of 10:30/11:00/12:00, to close"),
 "A04": (lambda I: agree(I["mtf"], I["vw"], I["orb"], I["br"]), [630], 120, 5, "trend4 @10:30, 120 m"),
 "A05": (lambda I: agree(I["mtf"], I["vw"], I["orb"], I["br"]), [660], 999, 5, "trend4 @11:00, to close"),
 "A06": (lambda I: agree(I["gap"], I["clv"], I["mtf"], I["vw"]), [600], 999, 5, "gap-and-go: gap + prior CLV + MTF + VWAP @10:00, to close"),
 "A07": (lambda I: agree(I["orbf"], I["vw"], I["br"]), [660, 720, 780], 120, 5, "failed OR break + VWAP + breadth, 11-13h, 120 m"),
 "A08": (lambda I: agree(I["dret"], I["vw"], I["mtf"], I["br"]), [840], 999, 5, "afternoon trend @14:00 (day ret 0.5σ + VWAP + MTF + breadth), to close"),
 "A09": (lambda I: I["drive10"], [590], 60, 5, "opening drive 09:50 D1.0, 60 m (fresh prereg on LETFs)"),
 "A10": (lambda I: I["drive10"], [590], 999, 5, "opening drive 09:50 D1.0, to close"),
 "A11": (lambda I: I["drive05"], [590], 999, 5, "opening drive 09:50 D0.5, to close"),
 "A12": (lambda I: agree(I["mtf"], I["vw"], I["orb"], I["br"]), [630], 999, 3, "trend4 @10:30, to close, k3"),
 "A13": (lambda I: agree(I["mtf"], I["vw"], I["orb"], I["br"]), [630], 999, 8, "trend4 @10:30, to close, k8"),
 "A14": (lambda I: -agree(I["mtf"], I["vw"], I["orb"], I["br"]), [630], 999, 5, "trend4 faded @10:30, to close"),
 # iteration 2 (after reading A01-A14 / B01-B08 on FIT)
 "A15": (lambda I: agree(I["drive05"], I["vw"], I["br"]), [600], 999, 5, "drive D0.5 measured to 10:00 + VWAP + breadth @10:00, to close"),
 "A16": (lambda I: agree(I["drive05"], I["vw"], I["br"]), [590], 999, 5, "drive D0.5 @09:50 + VWAP + breadth, to close"),
 "A17": (lambda I: agree(I["mtf"], I["vw"], I["orb"], I["br"], I["vx"]), [660], 999, 5, "trend5 @11:00, to close"),
 "A18": (lambda I: I["drive05"], [590], 999, 8, "opening drive 09:50 D0.5, to close, k8"),
 # iteration 3
 "A19": (lambda I: agree(I["br80"], I["vw"], I["mtf"]), [630], 999, 5, "breadth thrust (≥80% / ≤20% above VWAP) + VWAP + MTF @10:30, to close"),
 "A20": (lambda I: agree(I["drive05"], I["vw"], I["br"], I["vx"]), [590], 999, 5, "drive D0.5 @09:50 + VWAP + breadth + VXX slope, to close"),
}

B = {
 "B01": (lambda I: np.where(I["rvol2"], agree(I["react"], I["vw"], I["clv"]), 0), 15, 60, 3, "drift: react ≥1σ + rvol ≥2 + VWAP + window CLV, W15, 60 m"),
 "B02": (lambda I: np.where(I["rvol2"], agree(I["react"], I["vw"], I["clv"]), 0), 15, 120, 3, "B01, 120 m"),
 "B03": (lambda I: np.where(I["rvol2"], agree(I["react"], I["vw"], I["clv"]), 0), 30, 60, 3, "B01 with W30"),
 "B04": (lambda I: np.where(I["rvol2"], agree(I["react"], I["vw"], I["clv"], I["xs"]), 0), 15, 60, 3, "B01 + beat SPY"),
 "B05": (lambda I: np.where(I["rvol2"], agree(I["react"], I["vw"], I["clv"], I["last5"]), 0), 15, 60, 3, "B01 + last-5-min push"),
 "B06": (lambda I: np.where(I["rvol2"], -agree(I["react2"], -I["clv"]), 0), 15, 60, 3, "fade: react ≥2σ + rvol ≥2 + window close off the extreme, 60 m"),
 "B07": (lambda I: np.where(I["rvol2"], agree(I["react"], I["vw"], I["clv"]), 0), 15, 60, 5, "B01, k5"),
 "B08": (lambda I: np.where(I["rvol2"], agree(I["react"], I["vw"], I["clv"]), 0), 15, 180, 3, "B01, 180 m"),
 # iteration 2
 "B09": (lambda I: np.where(I["rvol2"], agree(I["react"], I["vw"], I["clv"]), 0), 15, 180, 5, "B01, 180 m, k5"),
 "B10": (lambda I: np.where(I["rvol2"] & I["pre"], agree(I["react"], I["vw"], I["clv"]), 0), 15, 120, 5, "pre-market news only, B01 rules, 120 m, k5"),
 "B11": (lambda I: np.where(I["rvol15"], agree(I["react05"], I["vw"], I["clv"]), 0), 15, 120, 5, "looser: react ≥0.5σ + rvol ≥1.5 + VWAP + CLV, 120 m, k5"),
 # iteration 3
 "B12": (lambda I: np.where(I["rvol2"] & I["pre"], agree(I["react"], I["vw"], I["clv"]), 0), 15, 180, 5, "B10 with 180 m"),
}
