"""COMPASS2 readings on the 15-min mark panel (c2_panel.py). Every reading at mark T uses only panel rows with mark <= T
(point-in-time; the panel values at T come from bars closed by T). Levels: +2 UP-confirmed, -2 DOWN-confirmed,
+-1 leaning, 0 mixed (the live 5-level scale). Educational only - not financial advice."""
import numpy as np
import pandas as pd

sg = lambda x: 0 if x is None or not np.isfinite(x) else int(np.sign(x))


def level(v, p, ok=True):
    if v >= 4 and p == 1 and ok:
        return 2
    if v >= 2:
        return 1
    if v <= -4 and p == -1 and ok:
        return -2
    if v <= -2:
        return -1
    return 0


def base(r):
    s = sg(r.spy_fo)
    agree = s if (sg(r.qqq_fo) == s and sg(r.iwm_fo) == s) else 0
    bo = r.bo
    bside = (1 if bo > 0.5 else (-1 if bo < 0.5 else 0)) if np.isfinite(bo) else 0
    return s, sg(r.spy_vw), bside, agree


def w60(g: pd.DataFrame) -> list[int]:
    """The live W60 (mcf.report.compass_live.compute) on one day's panel rows (sorted by T)."""
    g = g.reset_index(drop=True)
    Ts = g["T"].tolist()
    fo_s = [sg(x) for x in g.spy_fo]
    out = []
    for i, r in g.iterrows():
        T = r["T"]
        idx = [j for j, t in enumerate(Ts) if T - 60 < t <= T]
        ss = [fo_s[j] for j in idx]
        pw = ss[-1] if ss[-1] != 0 and all(s == ss[-1] for s in ss) else 0
        s, vw, b, ag = base(r)
        out.append(level(s + vw + b + ag + pw, pw, len(idx) >= 2))
    return out


# ------------------------------------------------------------------------------------------- pre-registered variants
# (PREREG.md; frozen before any variant score was computed). All three use only panel rows with mark <= T and the
# day's 09:30-09:50 facts (p950 = last 1-min close before 09:50, er_hi / er_lo = 09:30-09:49 high / low), known at 09:50.
def _pers(hist, T):
    ss = [x for t, x in hist if T - 60 < t <= T]
    return (ss[-1] if ss and ss[-1] != 0 and all(x == ss[-1] for x in ss) else 0), len(ss)


def v_anchor(g: pd.DataFrame, day: dict) -> list[int]:
    """V1 ANCHOR-950. The W60 vote set and thresholds, with the SPY move, the SPY/QQQ/IWM agreement and the 60-min
    persistence measured from each index's 09:50 price instead of its 09:30 open (VWAP vote and breadth_open vote
    unchanged). No reading before 10:00 (09:45 = mixed); persistence counts marks from 10:00 on."""
    g = g.reset_index(drop=True)
    out, hist = [], []
    for _, r in g.iterrows():
        T = r["T"]
        if T < 600:
            out.append(0); continue
        s = sg(r.spy_px / day["p950"] - 1)
        q = sg((1 + r.qqq_fo) / (1 + day["q950_fo"]) - 1)
        w = sg((1 + r.iwm_fo) / (1 + day["i950_fo"]) - 1)
        hist.append((T, s))
        pw, n = _pers(hist, T)
        _, vw, b, _ = base(r)
        ag = s if (q == s and w == s) else 0
        out.append(level(s + vw + b + ag + pw, pw, n >= 2))
    return out


def v_erflip(g: pd.DataFrame, day: dict) -> list[int]:
    """V2 ER-FLIP. The W60 reading, plus one fast-flip override: when the variant's own gate side is s (set / switched by
    its confirmed readings, as compass_gate RULE.md section 3) and at mark T (>= 10:00) SPY is outside the 09:30-09:50
    range on the other side (px > er_hi when s = DOWN, px < er_lo when s = UP) AND on that other side of its session
    VWAP, the reading at T is confirmed on the other side (no 60-min persistence)."""
    base_l = w60(g)
    g = g.reset_index(drop=True)
    side, out = 0, []
    for i, r in g.iterrows():
        l = base_l[i]
        if r["T"] >= 600 and side != 0 and abs(l) != 2:
            if side < 0 and r.spy_px > day["er_hi"] and r.spy_vw > 0:
                l = 2
            elif side > 0 and r.spy_px < day["er_lo"] and r.spy_vw < 0:
                l = -2
        if abs(l) == 2:
            side = int(np.sign(l))
        out.append(l)
    return out


def v_breadth(g: pd.DataFrame, day: dict) -> list[int]:
    """V3 BREADTH-LED. The W60 reading, plus a breadth-led confirm at marks >= 10:00: breadth_open >= 0.60 AND SPY above
    its VWAP AND SPY above its 09:50 price -> UP-confirmed; breadth_open <= 0.40 AND below VWAP AND below the 09:50 price
    -> DOWN-confirmed (no persistence needed); otherwise the W60 level."""
    base_l = w60(g)
    g = g.reset_index(drop=True)
    out = []
    for i, r in g.iterrows():
        l = base_l[i]
        if r["T"] >= 600 and np.isfinite(r.bo):
            d = r.spy_px / day["p950"] - 1
            if r.bo >= 0.60 and r.spy_vw > 0 and d > 0:
                l = 2
            elif r.bo <= 0.40 and r.spy_vw < 0 and d < 0:
                l = -2
        out.append(l)
    return out


VARIANTS = {"V1-ANCHOR950": v_anchor, "V2-ERFLIP": v_erflip, "V3-BREADTHLED": v_breadth}
