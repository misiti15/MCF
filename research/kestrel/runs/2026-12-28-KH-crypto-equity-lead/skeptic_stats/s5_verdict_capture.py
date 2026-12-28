"""KH-03 stats skeptic, step 5: (a) the mechanical verdict re-derived with own code, (b) the power of the placebo
condition, (c) the whole registered grid on the holdout (robustness only, no finalist), (d) trade forms: how far
from break-even, (e) Move Hunt capture against a same-session chance level.
Educational only - not financial advice. Bar study (2-year history bars / Live session bars), not Live trades.
Costs: the builder's per-row LR8 and LR8-strict columns (engine label "KH-03 bar-return event study with costs").

Usage: python s5_verdict_capture.py > out_s5.txt
"""
import json
import math

import numpy as np
import pandas as pd
from scipy import stats as st

from sk_lib import FROZEN, GRID, MINF, S, SETS, cluster_ratio_t, day_t, events, fmt, load, reg, tp

rows = load("rows", None)
shocks = load("shocks", None)
pl = load("placebo", None)
pm = load("placebo_minutes", None)
cat = load("catalogue", None)
pri = load("priors", None)
ses = pd.read_csv(f"{S}/sessions.csv")
OUT = {}


def placebo_excess(split, d, names, h, minf, ev):
    p = pl[(pl.split == split) & (pl.def_id == d) & pl.symbol.isin(names) & pl[f"valid_{h}"].astype(bool)]
    pv = p.groupby(["parent_event_id", "session", "placebo_rank"])[f"H_bp_{h}"].agg(["mean", "count"]).reset_index()
    pv = pv[pv["count"] >= minf]
    pmn = pv.groupby("parent_event_id")["mean"].agg(["mean", "count"]).rename(columns={"mean": "pl", "count": "npl"})
    ex = ev.merge(pmn, left_on="event_id", right_index=True, how="inner")
    ex["excess"] = ex.v - ex.pl
    return ex, pv


print("################ (a) VERDICT RE-DERIVED (own aggregation; holdout) and (b) placebo power ################")
ref = json.load(open("../holdout/holdout_results.json"))
for key, rk in (("P0", "P0_cell2"), ("c22", "F1_cell22"), ("c7", "F2_cell7")):
    d, sset, h = FROZEN[key]
    names, minf = SETS[sset], MINF[sset]
    o = {}
    for split in ("dev", "holdout"):
        r_ = rows[rows.split == split]
        ev = events(r_, d, names, h, minf)
        H = reg(ev)
        ex, pv = placebo_excess(split, d, names, h, minf, ev)
        E = reg(ex, "excess")
        m_e, t_e, _ = cluster_ratio_t(ex, "excess")
        se = E["avg"] / E["day_t"] if E["day_t"] else float("nan")
        PLV = reg(pv.rename(columns={"mean": "v"}), "v")
        o[split] = {"H": H, "excess": E, "se_excess": se, "placebo_level_unpaired": PLV}
        print(f"\n===== {split.upper()} {key}")
        print(" H                  ", fmt(H))
        print(" placebo excess     ", fmt(E), f"| per-event cluster t {t_e:+.2f} | SE of the avg {se:.2f} bp")
        print(" placebo level (unpaired, placebo minutes clustered by their own session)", fmt(PLV))
        print(f" placebo minutes per event with a placebo: mean {ex.npl.mean():.2f}; events without: {len(ev) - len(ex)}")
        if split == "holdout":
            dev_drift = o["dev"]["H"]["avg"]
            dev_exc = o["dev"]["excess"]["avg"]
            for lab, x in (("the DEV placebo excess", dev_exc), ("the whole DEV drift", dev_drift)):
                pw = float(st.norm.sf(1.5 - x / se))
                print(f"   power of condition 4a (t >= 1.5) if the true excess were {lab} ({x:+.2f} bp): {100 * pw:.0f}%")
            print(f"   excess needed for 80% power at t >= 1.5: {(1.5 + 0.8416) * se:.1f} bp")
            ctl = events(r_, d, SETS["CTL"], h, 3)
            spy = events(r_, "SPY_1m_K3", names, h, minf)
            hed = shocks[shocks.def_id == d].hedge.iloc[0]
            spy_ok = shocks[shocks.def_id == "SPY_1m_K3"].hedge.iloc[0] == hed
            C, SP = reg(ctl) if len(ctl) else None, reg(spy) if spy_ok else None
            tier = shocks.set_index("event_id").tier
            ev["tier"] = ev.event_id.map(tier)
            tiers = {t: reg(g) for t, g in ev.groupby("tier")}
            c1 = H["avg"] > 0 and H["day_t"] >= 1.5
            c2 = (H["wo_best"] or -1) > 0 and (H["wo_top2"] or -1) > 0 and H["best_share"] is not None and H["best_share"] < .5
            c3 = H["avg"] > 0 and H["n"] >= 100 and H["sessions"] >= 40 and all(t["avg"] > 0 for t in tiers.values()) and len(tiers) == 2
            c4a = E["avg"] > 0 and E["day_t"] >= 1.5
            c4b = C is not None and H["avg"] > C["avg"]
            c4c = SP is not None and H["avg"] > SP["avg"]
            # trade forms
            evid = shocks[(shocks.def_id == d) & (shocks[f"n_valid_{sset}_{h}"] >= minf)].event_id
            forms = {}
            for delay in (2, 5):
                r = r_[(r_.def_id == d) & (r_.delay == delay) & r_.event_id.isin(evid) & r_[f"valid_{h}"].astype(bool) & r_.symbol.isin(names)]
                F = {"T1_long": ("t1", r[r.side > 0]), "T1_short_etb": ("t1", r[(r.side < 0) & r.etb]), "T2_both": ("t2", r),
                     "T2_long": ("t2", r[r.side > 0]), "T2_short_etb": ("t2", r[(r.side < 0) & r.etb])}
                for k, (f, sub) in F.items():
                    forms[(k, delay)] = {c: reg(sub.rename(columns={f"{f}_{c}_{h}": "v"}), "v") for c in ("gross_R", "R_lr8", "R_strict")}
                    forms[(k, delay)]["cost_strict_R"] = float((sub.cost_strict_R if f == "t1" else sub.t2_cost_strict_R).mean())
                    forms[(k, delay)]["cost_lr8_R"] = float((sub.cost_lr8_R if f == "t1" else sub.t2_cost_lr8_R).mean())
            ok5 = {k: (forms[(k, 2)]["R_strict"]["per_event"] > 0 and (forms[(k, 2)]["R_strict"]["wo_best"] or -1) > 0
                       and forms[(k, 5)]["R_strict"]["per_event"] > 0) for k in ("T1_long", "T1_short_etb", "T2_both", "T2_long", "T2_short_etb")}
            c5 = any(ok5.values())
            c4 = c4a and c4b and c4c
            v = "PASS" if (c1 and c2 and c3 and c4 and c5) else "PROMISING" if ((c1 and c2 and c3 and c4 and not c5) or (c1 and c2 and c3 and c5 and (c4a + c4b + c4c) == 2)) else "FAIL"
            rv = ref["verdict"][rk]
            print(f" conditions (mine): 1 {c1} | 2 {c2} | 3 {c3} | 4a {c4a} | 4b {c4b} | 4c {c4c} | 5 {c5} -> {v}"
                  f"   [holdout_results.json: {rv['verdict']}; same flags: "
                  f"{(c1, c2, c3, c4a, c4b, c4c, c5) == tuple(rv[k] for k in ('c1_drift_t', 'c2_robust', 'c3_sign_counts_tiers', 'c4a_placebo', 'c4b_gt_1x_funds', 'c4c_gt_spy_shocks', 'c5_tradable'))}]")
            print(f"   control avg {None if C is None else round(C['avg'], 2)}, after SPY shocks {None if SP is None else round(SP['avg'], 2)}, tiers "
                  + ", ".join(f"{t} {x['avg']:+.2f}" for t, x in tiers.items()))
            print("   (d) trade forms, registered entry: per-trade avg R (day t) before costs | after LR8 | after LR8-strict | mean cost strict R | gross / strict cost")
            for k in ("T1_long", "T1_short_etb", "T2_both"):
                f = forms[(k, 2)]
                g, l8, sx = f["gross_R"], f["R_lr8"], f["R_strict"]
                print(f"     {k:13s} n {g['n']:5d}/{g['sessions']:3d} | {g['per_event']:+.3f} ({g['day_t']:+.2f}) | {l8['per_event']:+.3f} ({l8['day_t']:+.2f}) | "
                      f"{sx['per_event']:+.3f} ({sx['day_t']:+.2f}) | {f['cost_strict_R']:.3f} | {100 * g['per_event'] / f['cost_strict_R']:+.0f}%"
                      f" | cost at which it breaks even: {100 * max(g['per_event'], 0) / f['cost_lr8_R']:.0f}% of LR8")
            o["verdict_mine"] = v
            o["forms"] = {f"{k}_d{dl}": x for (k, dl), x in forms.items()}
    OUT[key] = o

print("\n################ (c) THE REGISTERED 24-CELL GRID ON BOTH BLOCKS (holdout column = ROBUSTNESS ONLY, never finalists) ################")
print(" cell | definition set h | DEV avg (t) | HOLDOUT n/sess avg per-ev (t) | holdout w/o top2 | same sign")
grid = []
for no, d, sset in GRID:
    for j, h in enumerate((5, 15, 30)):
        a = reg(events(rows[rows.split == "dev"], d, SETS[sset], h, MINF[sset]))
        b = reg(events(rows[rows.split == "holdout"], d, SETS[sset], h, MINF[sset]))
        grid.append({"cell": no + j, "def": d, "set": sset, "h": h, "dev_avg": a["avg"], "dev_t": a["day_t"], "ho_avg": b["avg"],
                     "ho_per_event": b["per_event"], "ho_t": b["day_t"], "ho_n": b["n"], "ho_sessions": b["sessions"], "ho_wo_top2": b["wo_top2"]})
        print(f" {no + j:3d} | {d:11s} {sset:3s} {h:2d} | {a['avg']:+6.2f} ({a['day_t']:+.2f}) | {b['n']:3d}/{b['sessions']:3d} {b['avg']:+6.2f} {b['per_event']:+6.2f} ({b['day_t']:+.2f}) | "
              f"{b['wo_top2']:+.2f} | {'yes' if a['avg'] * b['avg'] > 0 else 'NO'}")
g = pd.DataFrame(grid)
print(f" holdout: {int((g.ho_avg > 0).sum())}/24 cells positive, {int((g.ho_t >= 1.5).sum())} with day t >= 1.5, {int((g.ho_t >= 2.13).sum())} with t >= 2.13; "
      f"rank correlation of DEV t and HOLDOUT t across the 24 cells: {st.spearmanr(g.dev_t, g.ho_t)[0]:+.2f}")
print(f" DEV cells with t >= 2.52: {list(g[g.dev_t >= 2.52].cell)}; their holdout t: {[round(x, 2) for x in g[g.dev_t >= 2.52].ho_t]}")
OUT["grid"] = grid

print("\n################ (e) CAPTURE: same-session chance level for C1 (catalogue INFRA: information only) ################")
T0, T1 = 20, 355
rng = np.random.default_rng(1228)
names = SETS["STK"]
d = "IBIT_1m_K3"
pri_ok = pri[pri.pit_base.astype(bool) & np.isfinite(pri.bT_IBIT) & np.isfinite(pri.bS_IBIT)]
elig = pri_ok.groupby("session").symbol.apply(set).to_dict()


def gap_draw(n, L, gap=31):
    free = L - gap * (n - 1)
    return np.sort(rng.integers(0, free, size=n)) + gap * np.arange(n)


for split in ("dev", "holdout"):
    c_ = cat[(cat.split == split) & cat.top25.astype(bool) & cat.symbol.isin(names)].copy()
    c_["sgn"] = np.where(c_.side == "long", 1, -1)
    ev = shocks[(shocks.def_id == d) & (shocks.split == split)]
    e = rows[(rows.split == split) & (rows.def_id == d) & (rows.delay == 2) & rows.symbol.isin(names) & rows.has_entry.astype(bool)]
    m = e.merge(c_[["session", "symbol", "sgn", "m_ext", "ext_px", "atr14", "move_atr"]], on=["session", "symbol"], suffixes=("", "_mv"))
    fl = m[(m.sgn == m.side) & (m.m_e < m.m_ext) & (m.side * (m.ext_px - m.F_e) / m.atr14_mv >= 0.5 * m.move_atr)]
    act = fl.drop_duplicates(["session", "symbol", "sgn", "m_ext"]).shape[0]
    n_cat_sess = cat[cat.split == split].session.nunique()
    print(f"\n===== {split.upper()}: top-25 moves in the 18 stocks {len(c_)} on {c_.session.nunique()} of {n_cat_sess} sessions; flagged by a real P0 shock {act} ({100 * act / len(c_):.1f}%)")
    # where do the catalogue moves in these stocks sit? event sessions vs the placebo sessions used as 'chance'
    per_s = c_.groupby("session").size()
    es = ev.groupby("session").size()
    pk = pm[(pm.split == split) & (pm.def_id == d) & pm.kept.astype(bool)]
    mv_ev = float(np.average([per_s.get(s_, 0) for s_ in es.index], weights=es.values))
    mv_pl = float(np.mean([per_s.get(s_, 0) for s_ in pk.placebo_session]))
    allm = float(per_s.reindex(sorted(set(cat[cat.split == split].session)), fill_value=0).mean())
    print(f" top-25 moves in the 18 stocks per session: all sessions {allm:.2f}; event sessions (event-weighted) {mv_ev:.2f}; "
          f"placebo sessions (placebo-minute-weighted) {mv_pl:.2f}  -> a session effect of {mv_ev / max(mv_pl, 1e-9):.2f}x sits inside 'event minus placebo'")
    # same-session null: same number of minutes per session, >= 31 apart, side = sign of IBIT's return in that minute
    B = 2000
    flagsets = []            # per session: list of (allowed minute mask for side +1, for side -1) per move
    tt = np.arange(T0, T1 + 1)
    null = np.zeros(B, int)
    null_same_side = np.zeros(B, int)
    for s_, n_ev in es.items():
        mv = c_[c_.session == s_]
        if not len(mv):
            continue
        z = np.load(f"{S}/bars/{s_}.npz", allow_pickle=False)
        syms = [str(x) for x in z["syms"]]
        O, C = np.asarray(z["O"], float), np.asarray(z["C"], float)
        cT = C[syms.index("IBIT")]
        with np.errstate(invalid="ignore", divide="ignore"):
            sgn_t = np.sign(np.log(cT[tt] / cT[tt - 1]))
        masks = []
        for _, x in mv.iterrows():
            if x.symbol not in syms or x.symbol not in elig.get(s_, set()):
                masks.append(np.zeros(len(tt), bool))
                continue
            o = O[syms.index(x.symbol)]
            p1, p2 = ~np.isnan(o[tt + 2]), ~np.isnan(o[tt + 3])
            m_e = np.where(p1, tt + 2, tt + 3)
            F_e = o[m_e]
            with np.errstate(invalid="ignore"):
                okm = (p1 | p2) & (m_e < x.m_ext) & (x.sgn * (x.ext_px - F_e) / x.atr14 >= 0.5 * x.move_atr)
            masks.append((okm, x.sgn))
        real_sides = ev[ev.session == s_].side.to_numpy()
        for b in range(B):
            xs = gap_draw(int(n_ev), len(tt))
            sd = sgn_t[xs]
            sd2 = rng.permutation(real_sides)
            for mk in masks:
                if isinstance(mk, tuple):
                    okm, sg = mk
                    null[b] += bool((okm[xs] & (sd == sg)).any())
                    null_same_side[b] += bool((okm[xs] & (sd2 == sg)).any())
    for lab, nn in (("side = sign of bitcoin in the random minute", null), ("side = the real shocks' sides, reshuffled", null_same_side)):
        p = float((nn >= act).mean())
        print(f" same-session random minutes ({lab}): mean {nn.mean():.1f} flagged ({100 * nn.mean() / len(c_):.1f}%), 5%..95% {np.quantile(nn, .05):.0f}..{np.quantile(nn, .95):.0f}, "
              f"max {nn.max()} | actual {act} -> one-sided p {p:.4f}; lift {act / max(nn.mean(), 1e-9):.2f}x")
    OUT[f"capture_{split}"] = {"moves": int(len(c_)), "flagged": int(act), "null_mean": float(null.mean()), "p": float((null >= act).mean()),
                               "moves_per_session_event": mv_ev, "moves_per_session_placebo": mv_pl}

json.dump(OUT, open("out_s5.json", "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
