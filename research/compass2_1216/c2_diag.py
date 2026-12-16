"""COMPASS2 step 2 (DIAGNOSE, W60 only - no variant is computed here). Source: 2-year history bars (Alpaca SIP GET,
c2_fetch.py) with the live W60 recomputed (c2_panel / c2_lib, parity in parity.csv); live era rows are the same recompute
(recorded live rows match per parity.csv). Truth = sign of SPY's return from the decision mark T (last 1-min close
before T) to the 15:59 close (direction anchor, owner 2026-11-14).
    python c2_diag.py <datadir>  -> diag_days.csv, diag_turns.csv, diag.json (this folder)
Educational only - not financial advice."""
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c2_lib as L  # noqa: E402

D = Path(sys.argv[1])
p = pd.read_parquet(D / "panel.parquet").sort_values(["date", "T"])
dd = pd.read_parquet(D / "days.parquet").set_index("date")
days = sorted(dd.index)
cut = days[int(len(days) * 0.6) - 1]                  # last day of the CHOOSE part (earlier 60%)
LIVE0 = "2026-10-06"
per = lambda d: "LIVE" if d >= LIVE0 else ("CHOOSE" if d <= cut else "SCORE")
# SCORE = later 40%; LIVE (10-06..12-16) is inside SCORE and also shown alone


def readings(fn):
    out = {}
    for d, g in p.groupby("date"):
        g = g.sort_values("T").reset_index(drop=True)
        out[d] = (g, fn(g) if fn is L.w60 else fn(g, dd.loc[d].to_dict()))
    return out


def gate_tl(Ts, lv):
    """compass_gate timeline: side set by the first confirmed reading, switched only by a confirmed opposite one;
    effective at T + 2 min."""
    tl, side = [], 0
    for T, l in zip(Ts, lv):
        s = int(np.sign(l)) if abs(l) == 2 else 0
        if s and s != side:
            side = s; tl.append((T + 2, s, T))
    return tl


def day_table(R):
    rows = []
    for d, (g, lv) in R.items():
        x = dd.loc[d]
        close = x.close
        ret = lambda T: close / g.loc[g["T"] == T, "spy_px"].iloc[0] - 1
        tl = gate_tl(g["T"].tolist(), lv)
        first = tl[0] if tl else None
        l10 = lv[g["T"].tolist().index(600)]
        m1, m2 = x.p950 / x.open - 1, close / x.p950 - 1
        rows.append(dict(
            date=d, period=per(d), first_T=first[2] if first else np.nan, first_side=first[1] if first else 0,
            first_ret=ret(first[2]) if first else np.nan, l1000=l10, ret1000=ret(600), flips=max(0, len(tl) - 1),
            m_0930_0950=m1, m_0950_close=m2, oc=close / x.open - 1,
            gap=x.open / x.prev_close - 1 if np.isfinite(x.prev_close or np.nan) else np.nan,
            er_range=(x.er_hi - x.er_lo) / x.open, timeline=" ".join(f"{t // 60:02d}:{t % 60:02d}>{'UP' if s > 0 else 'DN'}" for t, s, _ in tl),
            bo_first=g.loc[g["T"] == first[2], "bo"].iloc[0] if first else np.nan,
            fo_first=g.loc[g["T"] == first[2], "spy_fo"].iloc[0] if first else np.nan))
    t = pd.DataFrame(rows).set_index("date")
    c = dd.close
    t["prev_ret"] = (dd.prev_close / dd.prev_close.shift(1) - 1).reindex(t.index)   # prior session close-to-close
    r = np.log(c / dd.prev_close)
    t["rv20"] = r.rolling(20, min_periods=10).std().shift(1).reindex(t.index) * np.sqrt(252)
    t["first_hit"] = np.where(t.first_side != 0, (np.sign(t.first_ret) == t.first_side).astype(float), np.nan)
    t["l1000_conf"] = (t.l1000.abs() == 2)
    t["hit1000"] = np.where(t.l1000 != 0, (np.sign(t.ret1000) == np.sign(t.l1000)).astype(float), np.nan)
    t["early_rev"] = (np.sign(t.m_0930_0950) != np.sign(t.m_0950_close)) & (t.m_0950_close.abs() >= 0.003)
    return t


def mark_table(R, lo=600, hi=930):
    rows = []
    for d, (g, lv) in R.items():
        close = dd.loc[d, "close"]
        for T, px, l in zip(g["T"], g.spy_px, lv):
            if lo <= T <= hi:
                rows.append(dict(date=d, period=per(d), T=T, l=l, ret=close / px - 1))
    m = pd.DataFrame(rows)
    m["conf"] = m.l.abs() == 2
    m["s"] = np.sign(m.l) * m.conf
    m["hit"] = np.where(m.conf, (np.sign(m.ret) == m.s).astype(float), np.nan)
    m["cap_bp"] = m.s * m.ret * 1e4                    # R-free: signed SPY bps captured from T to close (0 if unconfirmed)
    return m


def turns(R):
    """A real intraday turn: the session low (high) after 09:50 comes while the gate side is DOWN (UP), and SPY then
    closes >= 0.40% above (below) it, the extreme before 14:30. Lag = first opposite confirmed mark (+2 min) - extreme."""
    rows = []
    for d, (g, lv) in R.items():
        x = dd.loc[d]
        tl = gate_tl(g["T"].tolist(), lv)
        for side, tm, ext in ((-1, 570 + x.t_lo, x.lo), (1, 570 + x.t_hi, x.hi)):
            move = (x.close / ext - 1) * -side            # >0 = reversal against the old side
            if move < 0.004 or tm > 870:
                continue
            gs = 0
            for m, s, _ in tl:
                if m <= tm:
                    gs = s
            if gs != side:
                continue
            flip = next(((m, T) for m, s, T in tl if m > tm and s == -side), None)
            pxf = g.loc[g["T"] == flip[1], "spy_px"].iloc[0] if flip else np.nan
            rows.append(dict(date=d, period=per(d), old_side=side, turn_min=int(tm), move=move,
                             flip_min=flip[0] if flip else np.nan, lag=flip[0] - tm if flip else np.nan,
                             left_at_flip=((x.close / pxf - 1) * -side) / move if flip else 0.0))
    return pd.DataFrame(rows)


def summ(t, m, tu):
    o = {}
    for P in ("CHOOSE", "SCORE+LIVE", "LIVE", "ALL"):
        tt = t if P == "ALL" else (t[t.period != "CHOOSE"] if P == "SCORE+LIVE" else t[t.period == P])
        mm = m if P == "ALL" else (m[m.period != "CHOOSE"] if P == "SCORE+LIVE" else m[m.period == P])
        uu = tu if P == "ALL" else (tu[tu.period != "CHOOSE"] if P == "SCORE+LIVE" else tu[tu.period == P])
        er = tt[tt.early_rev]
        o[P] = dict(
            days=len(tt), first_confirm_days=int((tt.first_side != 0).sum()),
            first_hit=round(tt.first_hit.mean(), 3), first_median_T=float(tt.first_T.median()),
            conf1000_days=int(tt.l1000_conf.sum()),
            hit1000_confirmed=round(tt[tt.l1000_conf].hit1000.mean(), 3),
            hit1000_any_nonmixed=round(tt.hit1000.mean(), 3),
            always_long_hit_from1000=round((tt.ret1000 > 0).mean(), 3),
            mark_hit=round(mm.hit.mean(), 3), mark_cov=round(mm.conf.mean(), 3),
            mark_cap_bp=round(mm.cap_bp.mean(), 2),
            always_long_mark_hit=round((mm.ret > 0).mean(), 3), always_long_cap_bp=round(mm.ret.mean() * 1e4, 2),
            early_rev_days=len(er), early_rev_first_hit=round(er.first_hit.mean(), 3) if len(er) else None,
            early_rev_hit1000=round(er[er.l1000_conf].hit1000.mean(), 3) if len(er) else None,
            early_rev_first_side_with_0930=round((np.sign(er.first_side) == np.sign(er.m_0930_0950)).mean(), 3) if len(er) else None,
            turns=len(uu), turns_flipped=int(uu.lag.notna().sum()), turn_lag_median_min=float(uu.lag.median()) if len(uu) else None,
            turn_move_left_at_flip_median_flipped=round(float(uu[uu.lag.notna()].left_at_flip.median()), 3) if uu.lag.notna().any() else None,
            turns_flipped_within_60min=int((uu.lag <= 60).sum()),
            flips_per_day=round(tt.flips.mean(), 3))
    return o


def misses(t):
    x = t[t.first_side != 0].copy()
    x["div"] = np.sign(x.bo_first - 0.5) != np.sign(x.fo_first)
    x["with_gap"] = np.sign(x.gap) == x.first_side
    x["with_prev"] = np.sign(x.prev_ret) == x.first_side
    out = {}
    for f in ("gap", "prev_ret", "er_range", "rv20", "fo_first"):
        y = x.dropna(subset=[f])
        q = pd.qcut(y[f].abs() if f != "rv20" and f != "er_range" else y[f], 3, labels=["low", "mid", "high"])
        out[f"hit_by_|{f}|_tercile"] = {k: [round(v.first_hit.mean(), 3), len(v)] for k, v in y.groupby(q, observed=True)}
    for f in ("with_gap", "with_prev", "div"):
        out[f"hit_by_{f}"] = {str(k): [round(v.first_hit.mean(), 3), len(v)] for k, v in x.groupby(f)}
    out["first_T_bucket"] = {str(k): [round(v.first_hit.mean(), 3), len(v)] for k, v in
                             x.groupby(pd.cut(x.first_T, [0, 600, 660, 720, 999], labels=["10:00", "10:15-11:00", "11:15-12:00", "after 12"]), observed=True)}
    return out


if __name__ == "__main__":
    R = readings(L.w60)
    t = day_table(R); m = mark_table(R); tu = turns(R)
    t.to_csv(HERE / "diag_days.csv"); tu.to_csv(HERE / "diag_turns.csv", index=False)
    out = dict(cut=cut, n_days=len(days), first=days[0], last=days[-1], summary=summ(t, m, tu), misses=misses(t),
               misses_choose=misses(t[t.period == "CHOOSE"]))
    m.groupby(["period", "T"]).agg(hit=("hit", "mean"), cov=("conf", "mean"), cap_bp=("cap_bp", "mean")).round(3).to_csv(HERE / "diag_by_mark.csv")
    json.dump(out, open(HERE / "diag.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))
