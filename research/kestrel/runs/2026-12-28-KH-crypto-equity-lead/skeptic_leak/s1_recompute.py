"""KH-03 skeptic (LEAK) step 1: recompute the three frozen cells on DEV and HOLDOUT from the reduced grids with own
code (sk_lib.py), and compare event by event with the builder's tables. Educational only - not financial advice.
Bar study (2-year history bars / Live session bars); hedged drift in bp BEFORE costs. Not Live trades.
The holdout was already scored once by the run; this is the skeptic's re-computation of the same frozen cells.
"""
import json, os, pickle, sys
import numpy as np, pandas as pd
from sk_lib import *

HERE = os.path.dirname(os.path.abspath(__file__))
W = World()
print("good sessions", len(W.days), {b: sum(v == b for v in W.block.values()) for b in ("warmup", "dev", "purge", "holdout")})
sig = {s: W.sigma(s) for s in ("IBIT", "ETHA", "SPY", "QQQ")}
bet = {"IBIT": W.betas("IBIT", STK + LEV + CTL), "ETHA": W.betas("ETHA", ETHSET)}
bet60 = {"IBIT": W.betas("IBIT", STK, nwin=60, need=45)}
pit = W.pit(sorted(set(STK + LEV + CTL + ETHSET)))
atr = {s: W.atr14(s) for s in sorted(set(STK + LEV + CTL + ETHSET))}
pickle.dump({"days": W.days, "sig": sig, "bet": bet, "bet60": bet60, "pit": pit, "atr": atr},
            open(f"{S}/skeptic_leak_priors.pkl", "wb"))

# ---- inputs against the builder (no outcome involved)
bs = pd.read_parquet(f"{S}/sigma.parquet")
d = {x: i for i, x in enumerate(W.days)}
mx = 0.0
for s in ("IBIT", "ETHA", "SPY", "QQQ"):
    mine = np.array([sig[s][d[x]] for x in bs.session]); mx = max(mx, np.nanmax(np.abs(mine / bs[f"sigma_{s}"].values - 1)))
print(f"sigma: max relative difference to the builder {mx:.2e} on {len(bs)} sessions")
bp = pd.read_parquet(f"{S}/priors.parquet")
mb, nb, npit, dpit = 0.0, 0, 0, 0
for r in bp.itertuples():
    if r.symbol in bet["IBIT"]:
        a = bet["IBIT"][r.symbol][0][d[r.session]]; b = r.bT_IBIT
        if np.isfinite(a) and np.isfinite(b):
            mb = max(mb, abs(a - b)); nb += 1
        elif np.isfinite(a) != np.isfinite(b):
            dpit += 1
    if r.symbol in pit:
        npit += 1; dpit += int(bool(pit[r.symbol][d[r.session]]) != bool(r.pit_base) and np.isfinite(r.atr14))
print(f"beta (IBIT leg): max abs difference {mb:.2e} on {nb} name-sessions; point-in-time / beta-availability mismatches {dpit} of {npit}")

CELLS = {"P0_cell2": ("IBIT", "IBIT_1m_K3", 3.0, STK, 15, 3), "F2_cell7": ("IBIT", "IBIT_1m_K4", 4.0, STK, 5, 3),
         "F1_cell22": ("ETHA", "ETHA_1m_K3", 3.0, ETHSET, 5, 2)}


def events(trig, K, names, h, minf, delay=2, entry="open", b=None, shock_list=None, form=1):
    b = b or bet[trig]
    out = []
    for (i, t, side, z, r) in (shock_list if shock_list is not None else W.shocks(trig, sig[trig], K, form=form)):
        if W.block[W.days[i]] == "warmup":
            continue
        vals = []
        for s in names:
            if not pit[s][i] or not np.isfinite(b[s][0][i]):
                continue
            f = W.follower(i, t, side, s, trig, b[s][0][i], b[s][1][i], h, delay=delay, form=form, entry=entry)
            if f:
                vals.append(f)
        if len(vals) >= minf:
            out.append({"session": W.days[i], "split": W.block[W.days[i]], "tier": W.tier[W.days[i]], "t": t, "side": side,
                        "z": z, "k": len(vals), **{c: float(np.mean([v[c] for v in vals])) for c in ("H", "raw", "trig", "spy")}})
    return pd.DataFrame(out)


RES = {}
rows_b = pd.read_parquet(f"{S}/rows.parquet", columns=["event_id", "def_id", "session", "split", "symbol", "t", "delay",
                                                       "valid_5", "valid_15", "H_bp_5", "H_bp_15"])
for key, (trig, def_id, K, names, h, minf) in CELLS.items():
    ev = events(trig, K, names, h, minf)
    ev.to_parquet(f"{S}/skeptic_leak_{key}.parquet")
    # builder's event values
    rb = rows_b[(rows_b.def_id == def_id) & (rows_b.delay == 2) & rows_b.symbol.isin(names) & rows_b[f"valid_{h}"].astype(bool)]
    eb = rb.groupby(["session", "t"]).agg(Hb=(f"H_bp_{h}", "mean"), kb=("symbol", "size"), split=("split", "first")).reset_index()
    eb = eb[eb.kb >= minf]
    m = ev.merge(eb, on=["session", "t"], how="outer", indicator=True, suffixes=("", "_b"))
    both = m[m._merge == "both"]
    RES[key] = {"compare": {"mine_only": int((m._merge == "left_only").sum()), "builder_only": int((m._merge == "right_only").sum()),
                            "both": int(len(both)), "max_abs_diff_bp": float((both.H - both.Hb).abs().max()),
                            "events_with_diff_gt_0.01bp": int(((both.H - both.Hb).abs() > 0.01).sum()),
                            "follower_count_diff_events": int((both.k != both.kb).sum())}}
    print(f"\n=== {key}: {def_id}, set of {len(names)}, {h} min ===")
    print("  vs builder:", RES[key]["compare"])
    for sp in ("dev", "holdout"):
        e = ev[ev.split == sp]
        RES[key][sp] = {c: day_stats(e, c) for c in ("H", "raw", "trig", "spy")}
        print(f"  {sp:8s} hedged drift  {fmt(RES[key][sp]['H'])}")
        print(f"  {sp:8s} raw carry     {fmt(RES[key][sp]['raw'])}")
        print(f"  {sp:8s} trigger cont. {fmt(RES[key][sp]['trig'])}")
        if sp == "holdout":
            for tr in ("2y", "live"):
                RES[key][f"holdout_{tr}"] = day_stats(e[e.tier == tr], "H")
                print(f"  holdout tier {tr:4s}     {fmt(RES[key][f'holdout_{tr}'])}")
        for sd, nm in ((1, "up"), (-1, "down")):
            RES[key][f"{sp}_{nm}"] = day_stats(e[e.side == sd], "H")
            print(f"  {sp:8s} {nm:4s} shocks   {fmt(RES[key][f'{sp}_{nm}'])}")
json.dump(RES, open(f"{HERE}/s1_recompute.json", "w"), indent=1)
