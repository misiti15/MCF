"""KH-03 skeptic (LEAK) step 3: robustness of the frozen cells to timing, hedge and placebo choices.
Educational only - not financial advice. Bar study (2-year history bars / Live session bars), hedged drift in bp
BEFORE costs; not Live trades. Every row here except the re-computed registered ones is a ROBUSTNESS CHECK
(exploratory, post-hoc, counted, never a finalist, cannot change a pass bar).
"""
import json, math, os, pickle
import numpy as np, pandas as pd
from sk_lib import *

HERE = os.path.dirname(os.path.abspath(__file__))
W = World()
P = pickle.load(open(f"{S}/skeptic_leak_priors.pkl", "rb"))
assert P["days"] == W.days
sig, bet, bet60, pit = P["sig"], P["bet"], P["bet60"], P["pit"]
SETS = {"STK": STK, "MIN": MIN, "LEV": LEV, "ETH": ETHSET, "CTL": CTL}
OUT, NCFG = {}, 0
COLS = ("H", "raw", "trig", "spy", "bTtrig", "bSspy")


def events(trig, shock_list, names, h, minf, delay=2, entry="open", b=None, form=1, splits=("dev", "holdout")):
    b = b or bet[trig]
    out = []
    for (i, t, side, z, r) in shock_list:
        d = W.days[i]
        if W.block[d] not in splits:
            continue
        vals = []
        for s in names:
            if not pit[s][i] or not np.isfinite(b[s][0][i]):
                continue
            f = W.follower(i, t, side, s, trig, b[s][0][i], b[s][1][i], h, delay=delay, form=form, entry=entry)
            if f:
                vals.append(f)
        if len(vals) >= minf:
            out.append({"session": d, "si": i, "split": W.block[d], "tier": W.tier[d], "t": t, "side": side, "z": z, "k": len(vals),
                        **{c: float(np.mean([v[c] for v in vals])) for c in COLS}})
    return pd.DataFrame(out)


SH = {("IBIT", 3.0, 1): W.shocks("IBIT", sig["IBIT"], 3.0), ("IBIT", 4.0, 1): W.shocks("IBIT", sig["IBIT"], 4.0),
      ("IBIT", 3.0, 5): W.shocks("IBIT", sig["IBIT"], 3.0, form=5), ("ETHA", 3.0, 1): W.shocks("ETHA", sig["ETHA"], 3.0)}

# ------------------------------------------------------------------ 1. the 24 registered cells on DEV (selection check)
grid = [("IBIT", 3.0, 1, "STK", 3), ("IBIT", 3.0, 1, "MIN", 3), ("IBIT", 4.0, 1, "STK", 3), ("IBIT", 4.0, 1, "MIN", 3),
        ("IBIT", 3.0, 5, "STK", 3), ("IBIT", 3.0, 5, "MIN", 3), ("IBIT", 3.0, 1, "LEV", 2), ("ETHA", 3.0, 1, "ETH", 2)]
cells, no = {}, 0
for (trig, K, form, sset, minf) in grid:
    for h in (5, 15, 30):
        no += 1
        e = events(trig, SH[(trig, K, form)], SETS[sset], h, minf, form=form, splits=("dev",))
        s = day_stats(e, "H")
        s["pass_dev"] = bool(s["day_t"] >= 2.52 and s["wo_top2"] > 0 and s["best_share"] is not None and s["best_share"] < 0.5
                             and s["n"] >= 150 and s["sessions"] >= 60)
        cells[no] = {"def": f"{trig} {form}m K{K:g} {sset} h{h}", **s}
OUT["dev_24_cells"] = cells
print("DEV, all 24 registered cells (own code):")
for k, v in cells.items():
    print(f"  cell {k:2d} {v['def']:24s} {fmt(v)} {'PASS-DEV' if v['pass_dev'] else ''}")

FRO = {"P0_cell2": ("IBIT", 3.0, "STK", 15, 3), "F2_cell7": ("IBIT", 4.0, "STK", 5, 3), "F1_cell22": ("ETHA", 3.0, "ETH", 5, 2)}

# ------------------------------------------------------------------ 2. entry timing ladder (latency ceiling .. t+5)
print("\nEntry ladder (hedged drift, bp). close_t = the shock bar's own close: NOT takeable, zero-latency ceiling.")
lad = {}
for key, (trig, K, sset, h, minf) in FRO.items():
    base = events(trig, SH[(trig, K, 1)], SETS[sset], h, minf)
    keep = set(zip(base.session, base.t))
    for tag, kw in (("close_t (ceiling)", dict(entry="close_t")), ("open t+1 (D8)", dict(delay=1)), ("open t+2 (registered)", dict(delay=2)),
                    ("open t+3", dict(delay=3)), ("open t+5 (D9)", dict(delay=5))):
        e = events(trig, SH[(trig, K, 1)], SETS[sset], h, minf, **kw)
        e = e[[x in keep for x in zip(e.session, e.t)]]
        if tag in ("close_t (ceiling)", "open t+3"):
            NCFG += 1
        for sp in ("dev", "holdout"):
            lad[f"{key}|{tag}|{sp}"] = {c: day_stats(e[e.split == sp], c) for c in ("H", "raw", "trig")}
            print(f"  {key:10s} {tag:22s} {sp:8s} {fmt(lad[f'{key}|{tag}|{sp}']['H'])}")
    # the 1x funds at the same ladder ends: the bar-timing floor of the ceiling row
    if trig == "IBIT":
        for tag, kw in (("close_t (ceiling)", dict(entry="close_t")), ("open t+2 (registered)", dict(delay=2))):
            e = events(trig, SH[(trig, K, 1)], CTL, h, 3, **kw)
            NCFG += 1 if tag.startswith("close") else 0
            for sp in ("dev", "holdout"):
                lad[f"{key}|1x funds {tag}|{sp}"] = {"H": day_stats(e[e.split == sp], "H")}
                print(f"  {key:10s} 1x funds {tag:13s} {sp:8s} {fmt(lad[f'{key}|1x funds {tag}|{sp}']['H'])}")
OUT["entry_ladder"] = lad

# ------------------------------------------------------------------ 3. hedge: decomposition, 60-session beta, hedge-ratio scale
print("\nHedge decomposition: H = raw - bT*trigger - bS*SPY (means of day means, bp)")
hd = {}
for key, (trig, K, sset, h, minf) in FRO.items():
    e = events(trig, SH[(trig, K, 1)], SETS[sset], h, minf)
    for sp in ("dev", "holdout"):
        x = e[e.split == sp]
        o = {c: day_stats(x, c) for c in COLS}
        for lam in (0.0, 0.5, 1.5):
            NCFG += 1
            o[f"H_trigger_hedge_x{lam}"] = day_stats(x.assign(v=x.raw - lam * x.bTtrig - x.bSspy), "v")
        o["H_no_hedge_at_all"] = o["raw"]
        # pooled event-level OLS raw ~ a + c*(bT*trig) + d*(bS*spy), session-clustered sandwich
        A = np.column_stack([np.ones(len(x)), x.bTtrig, x.bSspy]); y = x.raw.values
        co = np.linalg.lstsq(A, y, rcond=None)[0]; u = y - A @ co
        XtX = np.linalg.inv(A.T @ A); meat = np.zeros((3, 3))
        for _, idx in x.groupby("session").indices.items():
            g = A[idx].T @ u[idx]; meat += np.outer(g, g)
        se = np.sqrt(np.diag(XtX @ meat @ XtX)); NCFG += 1
        o["ols_raw_on_hedge_legs"] = {"intercept_bp": float(co[0]), "intercept_t_cluster": float(co[0] / se[0]),
                                      "slope_on_bT_trigger": float(co[1]), "slope_se": float(se[1]),
                                      "slope_on_bS_spy": float(co[2]), "slope_spy_se": float(se[2])}
        hd[f"{key}|{sp}"] = o
        print(f"  {key:10s} {sp:8s} H {o['H']['avg_day']:+.2f} = raw {o['raw']['avg_day']:+.2f} - bT*trig {o['bTtrig']['avg_day']:+.2f} - bS*spy {o['bSspy']['avg_day']:+.2f}"
              f" | trig {o['trig']['avg_day']:+.2f} (t {o['trig']['day_t']:+.2f}) | per event: H {o['H']['avg_event']:+.2f} raw {o['raw']['avg_event']:+.2f} bT*trig {o['bTtrig']['avg_event']:+.2f} bS*spy {o['bSspy']['avg_event']:+.2f}")
        r = o["ols_raw_on_hedge_legs"]
        print(f"      realised hedge slope on bT*trig {r['slope_on_bT_trigger']:.2f} (se {r['slope_se']:.2f}), on bS*spy {r['slope_on_bS_spy']:.2f} (se {r['slope_spy_se']:.2f}); "
              f"intercept {r['intercept_bp']:+.2f} bp (cluster t {r['intercept_t_cluster']:+.2f})")
        for lam in (0.0, 0.5, 1.5):
            print(f"      trigger hedge x{lam}: {fmt(o[f'H_trigger_hedge_x{lam}'])}")
    if trig == "IBIT":
        e60 = events(trig, SH[(trig, K, 1)], SETS[sset], h, minf, b=bet60["IBIT"]); NCFG += 1
        for sp in ("dev", "holdout"):
            hd[f"{key}|{sp}|beta60"] = day_stats(e60[e60.split == sp], "H")
            print(f"  {key:10s} {sp:8s} 60-session beta: {fmt(hd[f'{key}|{sp}|beta60'])}")
OUT["hedge"] = hd

# ------------------------------------------------------------------ 4. placebo (own code) and two other readings
scored = [i for i, d in enumerate(W.days) if W.block[d] in ("dev", "holdout")]
pos = {i: j for j, i in enumerate(scored)}


def placebo_excess(key, mode):
    trig, K, sset, h, minf = FRO[key]
    ev = events(trig, SH[(trig, K, 1)], SETS[sset], h, minf)
    own = {}
    for (i, t, *_) in SH[(trig, K, 1)]:
        own.setdefault(i, []).append(t)
    k3 = {}
    for (i, t, *_) in SH[(trig, 3.0, 1)]:
        k3.setdefault(i, []).append(t)
    rows = []
    for r in ev.itertuples():
        j0 = pos[r.si]; vals = []
        for j in scored[max(0, j0 - 5):j0]:                   # the prior 5 scored sessions (earlier dates only)
            c = W.C[j, IX[trig]]; a, b_ = c[r.t], c[r.t - 1]
            if not (np.isfinite(a) and np.isfinite(b_)) or not np.isfinite(sig[trig][j]):
                continue
            ret = math.log(a / b_); z = ret / sig[trig][j]
            if abs(z) >= 2 or ret == 0:
                continue
            if mode == "registered":                          # no event of this definition within 30 minutes
                if any(abs(r.t - m) <= 30 for m in own.get(j, [])):
                    continue
            elif mode == "no_K3_event_within_30":             # literal PREREG wording: no P0 (3-sigma) event near
                if any(abs(r.t - m) <= 30 for m in k3.get(j, []) + own.get(j, [])):    # (and none of its own)
                    continue
            elif mode == "backward_only":                     # nothing after the placebo minute is consulted
                if any(0 <= r.t - m <= 30 for m in own.get(j, [])):
                    continue
            side = 1 if ret > 0 else -1
            pe = events(trig, [(j, r.t, side, z, ret)], SETS[sset], h, minf, splits=("warmup", "dev", "purge", "holdout"))
            if len(pe):
                vals.append(float(pe.H.iloc[0]))
        rows.append({"session": r.session, "split": r.split, "t": r.t, "H": r.H, "npl": len(vals),
                     "pl": float(np.mean(vals)) if vals else np.nan})
    d = pd.DataFrame(rows); d["excess"] = d.H - d.pl
    return d


print("\nPlacebo excess (event H minus the mean of its placebo minutes), bp")
pl = {}
for key in ("P0_cell2", "F2_cell7", "F1_cell22"):
    for mode in ("registered", "no_K3_event_within_30", "backward_only"):
        if mode == "no_K3_event_within_30" and FRO[key][1] == 3.0:
            continue
        if mode != "registered":
            NCFG += 1
        d = placebo_excess(key, mode)
        for sp in ("dev", "holdout"):
            x = d[(d.split == sp) & d.pl.notna()]
            pl[f"{key}|{mode}|{sp}"] = {"excess": day_stats(x, "excess"), "placebo_level": day_stats(x, "pl"),
                                         "events_without_placebo": int(((d.split == sp) & d.pl.isna()).sum())}
            print(f"  {key:10s} {mode:22s} {sp:8s} {fmt(pl[f'{key}|{mode}|{sp}']['excess'])} | no placebo: {pl[f'{key}|{mode}|{sp}']['events_without_placebo']}"
                  f" | placebo level {pl[f'{key}|{mode}|{sp}']['placebo_level']['avg_day']:+.2f}")
OUT["placebo"] = pl

# ------------------------------------------------------------------ 5. spot BTC/USD as the trigger clock (does the fund hide a lead?)
z = np.load(f"{S}/skeptic_leak_spot.npz"); spot = z["btc"]
sd = np.full(len(W.days), np.nan)
for i in range(len(W.days)):
    r = np.log(spot[i, 20:385] / spot[i, 19:384]); r = r[np.isfinite(r)]
    if len(r) >= 300:                                         # near-complete spot sessions only
        sd[i] = r.std(ddof=1)
sg = np.full(len(W.days), np.nan)
for i in range(20, len(W.days)):
    w = sd[i - 20:i]
    if np.isfinite(w).sum() >= 15 and W.days[i] >= "2025-09-16" and W.days[i] != "2026-03-12" and np.isfinite(sd[i]):
        sg[i] = np.nanmedian(w)
sp_sh = W.shocks("IBIT", sg, 3.0, series=spot)
fund = W.C[:, IX["IBIT"]]
print("\nSpot BTC/USD 1-minute 3-sigma shocks as the trigger (hedge still IBIT + SPY, entry at the t+2 open) - EXPLORATORY")
so = {}
NCFG += 2
for tag, lst in (("all spot shocks", sp_sh),
                 ("spot shocks the fund has NOT yet followed (fund move in t under half the spot move)",
                  [x for x in sp_sh if not (np.isfinite(fund[x[0], x[1]]) and np.isfinite(fund[x[0], x[1] - 1])
                                            and x[2] * math.log(fund[x[0], x[1]] / fund[x[0], x[1] - 1]) >= 0.5 * abs(x[4]))])):
    e = events("IBIT", lst, STK, 15, 3)
    for sp in ("dev", "holdout"):
        x = e[e.split == sp] if len(e) else e
        so[f"{tag}|{sp}"] = {c: day_stats(x, c) for c in ("H", "raw", "trig")} if len(x) else {"H": {"n": 0}}
        print(f"  {tag[:60]:60s} {sp:8s} H: {fmt(so[f'{tag}|{sp}']['H'])}")
        if len(x):
            print(f"  {'':60s} {'':8s} trigger continuation: {fmt(so[f'{tag}|{sp}']['trig'])}")
ib = {(i, t) for (i, t, *_) in SH[("IBIT", 3.0, 1)]}
so["overlap"] = {"spot_shocks": len(sp_sh), "same_minute_as_an_IBIT_event": sum((i, t) in ib for (i, t, *_) in sp_sh),
                 "within_1_minute": sum(any((i, t + k) in ib for k in (-1, 0, 1)) for (i, t, *_) in sp_sh)}
print("  overlap with the IBIT event list:", so["overlap"])
OUT["spot_trigger"] = so
OUT["exploratory_configurations_in_this_script"] = NCFG
print("\nexploratory configurations counted in this script:", NCFG)
json.dump(OUT, open(f"{HERE}/s3_robust.json", "w"), indent=1, default=str)
