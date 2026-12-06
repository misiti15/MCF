"""OPTIONS_HOLD_1206 charts.json + decision views (decay-first rule, break-even hit rate). Plain arrays, labels, units.
Educational only - not financial advice.   usage: python -I make_charts.py <outdir> <charts.json>"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import common as C
O = Path(sys.argv[1])
cells = pd.read_csv(O / "cells_real.csv"); summ = pd.read_csv(O / "summary_real.csv")
model = pd.read_csv(O / "cells_model.csv"); model = model[model.wd == "Mon"]
ho = pd.read_csv(O / "holdout_real.csv"); gl = pd.read_csv(O / "overnight_gap_loss_real.csv")
gap = json.load(open(O / "gap_distribution.json")); ss = pd.read_csv(O / "sweet_spot_real.csv")
GROUPS = ["ETF", "A", "B"]; HS = [0, 1, 2, 3, 4]; TS = C.DTES; BK = [b for b, _, _ in C.BUCKETS]
HL = ["same day (sell 15:55 day 1)", "1 night (sell day 2)", "2 nights (sell day 3)", "3 nights (sell day 4)", "4 nights (sell day 5)"]
GL = {"ETF": "Index ETFs (SPY/QQQ/IWM)", "A": "A-list stocks", "B": "B-list stocks"}
r1 = lambda v: None if v is None or not np.isfinite(v) else round(float(v), 1)
r2 = lambda v: None if v is None or not np.isfinite(v) else round(float(v), 2)
CI = cells.set_index(["group", "tgt", "H", "T", "bucket"]); SI = summ.set_index(["group", "tgt", "H", "T"])
MI = model.set_index(["group", "tgt", "H", "T", "bucket"])

def cv(g, d, h, t, b, col, minn=30):
    k = (g, d, h, t, b)
    if k not in CI.index: return None
    r = CI.loc[k]
    return r1(r[col]) if r.n >= minn else None

def sv(g, d, h, t, col, f=r1):
    k = (g, d, h, t)
    return f(SI.loc[k][col]) if k in SI.index else None

def mv(g, d, h, t, b):
    k = (g, d, h, t, b)
    return r1(MI.loc[k].model_med) if k in MI.index else None

# ------------------------------------------------------------- decision views (added after seeing results; labelled)
dec = []
for g in GROUPS:
    for d in (0.5, 0.7):
        for h in HS:
            for b in ("+0.5 ATR", "+1 ATR", "+2 ATR", "+3 ATR"):
                rows = []
                for t in TS:
                    if t < h: continue
                    m = cv(g, d, h, t, b, "med"); z = cv(g, d, h, t, "no move", "med"); w = cv(g, d, h, t, "wrong-way 1 ATR", "med")
                    dec_ = sv(g, d, h, t, "decay_pre")
                    if m is None or z is None: continue
                    pstar = abs(min(z, 0)) / (m + abs(min(z, 0))) * 100 if m > 0 else None
                    pstar_w = abs(min(w, 0)) / (m + abs(min(w, 0))) * 100 if (m > 0 and w is not None) else None
                    rows.append(dict(T=t, ret=m, nomove=z, wrong=w, decay=dec_, p_need=r1(pstar), p_need_wrong=r1(pstar_w)))
                if not rows: continue
                R = pd.DataFrame(rows)
                ok = R[R.decay >= -15]
                best_cap = ok.loc[ok.ret.idxmax()] if len(ok) and ok.ret.max() > 0 else None
                out = dict(group=g, delta=d, H=h, move=b, expiries=R["T"].tolist())
                if best_cap is not None:
                    out["decay_capped_best_T"] = int(best_cap["T"]); out["decay_capped_best_ret"] = r1(best_cap.ret)
                    for thr in (0.7, 0.8, 0.9):
                        q = ok[ok.ret >= thr * best_cap.ret]
                        out[f"decay_first_longest_{int(thr*100)}"] = int(q["T"].max())
                else:
                    out["decay_capped_best_T"] = None
                pr = R.dropna(subset=["p_need"])
                if len(pr):
                    i = pr.p_need.idxmin(); out["lowest_hit_rate_T"] = int(pr.loc[i, "T"]); out["lowest_hit_rate_pct"] = r1(pr.loc[i, "p_need"])
                    near = pr[pr.p_need <= pr.p_need.min() + 2]
                    out["hit_rate_within_2pts_T"] = [int(x) for x in near["T"]]
                prw = R.dropna(subset=["p_need_wrong"])
                if len(prw):
                    i = prw.p_need_wrong.idxmin(); out["lowest_hit_rate_wrongway_T"] = int(prw.loc[i, "T"]); out["lowest_hit_rate_wrongway_pct"] = r1(prw.loc[i, "p_need_wrong"])
                dec.append(out)
pd.DataFrame(dec).to_csv(O / "decision_views.csv", index=False)

# ------------------------------------------------------------- chooser cube
chooser = {}
for g in GROUPS:
    for d in C.DELTAS:
        for h in HS:
            for b in BK:
                key = f"{g}|{d}|{h}|{b}"
                ent = dict(expiry=TS, n=[], ret_med=[], ret_mean=[], ret_tight=[], ret_monthly=[], efficiency=[], model=[],
                           source=[], decay_nomove_pre=[], breakeven_atr=[], breakeven_pct=[], roundtrip_cost=[], leverage=[],
                           real_exit_share=[], dte_actual_median=[])
                for t in TS:
                    k = (g, d, h, t, b); valid = t >= h
                    has = k in CI.index and valid
                    n = int(CI.loc[k].n) if has else 0
                    ent["n"].append(n)
                    for col, nm in (("med", "ret_med"), ("mean", "ret_mean"), ("med_tight", "ret_tight"), ("med_mo", "ret_monthly"), ("eff", "efficiency")):
                        ent[nm].append(r2(CI.loc[k][col]) if (has and n >= 15) else None)
                    ent["model"].append(mv(g, d, h, t, b) if valid else None)
                    ent["source"].append("real" if n >= 30 else "real-thin" if n >= 15 else ("model" if valid else "n/a"))
                    ent["decay_nomove_pre"].append(sv(g, d, h, t, "decay_pre") if valid else None)
                    ent["breakeven_atr"].append(sv(g, d, h, t, "be_atr", r2) if valid else None)
                    ent["breakeven_pct"].append(sv(g, d, h, t, "be_pct", r2) if valid else None)
                    ent["roundtrip_cost"].append(sv(g, d, h, t, "rt_cost") if valid else None)
                    ent["leverage"].append(sv(g, d, h, t, "lev") if valid else None)
                    ent["real_exit_share"].append(r2(CI.loc[k].real_exit_share) if has else None)
                    ent["dte_actual_median"].append(sv(g, d, h, t, "dte_med") if valid else None)
                chooser[key] = ent

def heat(g, d, b, col="med"):
    return [[cv(g, d, h, t, b, col) if t >= h else None for t in TS] for h in HS]

charts = dict(
    title="Options expiry chooser: move expected within 1-5 trading days (OPTIONS_HOLD_1206)",
    disclaimer="Educational only — not financial advice.",
    source="2-year history, option-bar repricing: real Alpaca OPRA 1-minute option bars, entries ~10:00 ET every 2nd trading day "
           "2024-01-19..2024-10-24 and 2025-03-03..2026-11-27 (locked block 2024-11-01..2025-02-28 never read). Model cells = Black-Scholes (labelled).",
    units=dict(returns="% of premium paid, after costs (spread x1.5 + $0.05/contract/side) unless stated", decay="% of premium lost with no move, before costs",
               breakeven="favourable stock move needed to break even after costs, in ATR14 and in % of the stock", expiry="calendar days to expiry at purchase (cell = nearest listed expiry in [T, next T))",
               window="H = trading days held: 0 = buy ~10:00, sell 15:55 same day; 1 = sell 15:55 next trading day, ..."),
    axes=dict(windows=HS, window_labels=HL, expiries=TS, moves=BK, groups=GROUPS, group_labels=GL, deltas=C.DELTAS),
    a_heatmaps={f"{g}|{d}|{b}": dict(rows=HL, cols=TS, values=heat(g, d, b), n=heat(g, d, b, "n"), unit="% of premium after costs, median",
                                     title=f"{GL[g]}, {d} delta: return for a {b} move, by window x expiry")
                for g in GROUPS for d in (0.5, 0.7) for b in ("+1 ATR", "+2 ATR", "no move")},
    b_decay_lines={f"{g}|{d}": dict(x=TS, series=[dict(label=HL[h], y=[sv(g, d, h, t, "decay_pre") if t >= h else None for t in TS]) for h in HS],
                                    unit="% of premium lost with no move (before costs)", title=f"{GL[g]}, {d} delta: decay with no move vs expiry")
                   for g in GROUPS for d in C.DELTAS},
    c_breakeven_lines={f"{g}|{d}": dict(x=TS, series=[dict(label=HL[h], y=[sv(g, d, h, t, "be_atr", r2) if t >= h else None for t in TS]) for h in HS],
                                        unit="ATR14 move needed to break even after costs", title=f"{GL[g]}, {d} delta: break-even move vs expiry")
                       for g in GROUPS for d in C.DELTAS},
    d_sweet_spot=dict(pre_registered=ss[ss.tgt.isin([0.5, 0.7])].replace({np.nan: None}).to_dict("records"),
                      decay_first_and_hit_rate=pd.DataFrame(dec).replace({np.nan: None}).to_dict("records"),
                      note="pre_registered: best median return (n>=30); longest = longest expiry with return >= 70/80/90% of the best AND no-move decay <= 15%. "
                           "decay_first (added after seeing results): apply the 15% decay cap FIRST, then best / longest within 70/80/90% of that best. "
                           "hit rate needed (added after seeing results) = |no-move return| / (move return + |no-move return|): how often the move must "
                           "come for the trade to break even if the alternative is no move (p_need_wrong: alternative = 1 ATR the wrong way)."),
    e_day1_vs_slipped={f"{g}|{d}|{b}": dict(x=TS, series=[
        dict(label="move on day 1, sold day 1", y=[r1(v) for v in ho[(ho.group == g) & (ho.tgt == d) & (ho.bucket == b)].set_index("T").reindex(TS).day1_sold_day1])] +
        [dict(label=f"move slipped to day {N} (sold day {N})", y=[r1(v) for v in ho[(ho.group == g) & (ho.tgt == d) & (ho.bucket == b)].set_index("T").reindex(TS)[f"slipped_to_day{N}"]]) for N in (2, 3, 4, 5)] +
        [dict(label=f"no move, held to day {N}", y=[r1(v) for v in ho[(ho.group == g) & (ho.tgt == d) & (ho.bucket == b)].set_index("T").reindex(TS)[f"nomove_day{N}"]]) for N in (2, 3, 5)],
        unit="% of premium after costs, median (n >= 15)", title=f"{GL[g]}, {d} delta, {b}: move on day 1 vs slipped to a later day")
        for g in GROUPS for d in (0.5, 0.7) for b in ("+1 ATR", "+2 ATR")},
    f_overnight_gap={**{f"loss|{g}|{d}": dict(x=[t for t in TS if t >= 1], series=[dict(label=lab, y=[r1(v) for v in gl[(gl.group == g) & (gl.tgt == d) & (gl.gb == gb)].set_index("T").reindex([t for t in TS if t >= 1])["median"]])
                                                                           for gb, lab in (("-1.5..-0.75", "gap 0.75-1.5 ATR against you"), ("< -1.5", "gap > 1.5 ATR against you"), ("flat", "flat open (|gap| < 0.25 ATR)"))],
                                         unit="% of premium, day-1 15:55 -> day-2 ~09:40, before costs, non-earnings nights", title=f"{GL[g]}, {d} delta: overnight loss on a bad gap, by expiry")
                        for g in GROUPS for d in (0.5, 0.7)},
                     "gap_distribution": gap},
    chooser=dict(note="Pick group|delta|window|move: every expiry's median after-cost return, decay with no move, break-even move, round-trip cost, "
                      "leverage (% option gain per 1% favourable stock move, before costs), n and source (real n>=30, real-thin 15-29, model otherwise).",
                 cube=chooser),
)
json.dump(charts, open(sys.argv[2], "w"), separators=(",", ":"), allow_nan=False, default=lambda o: None)
print("charts written", Path(sys.argv[2]).stat().st_size // 1024, "KB; decision rows", len(dec))
