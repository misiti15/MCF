"""ROUND 11 (cost audit) tables -> out/tables.md (+ out/summary11.json, out/params11.json for rescore11.py).
Inputs (scratch, deleted after the run): fills11.parquet (Primary, broker-confirmed), ext_q.parquet + ext bars (9 other
accounts, journal times). Every CI is a day-clustered bootstrap 95 % interval (1,000 reps). Educational only - not
financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "round6"))
import feat11 as F  # noqa: E402

D = Path(sys.argv[1])
CELLS = json.load(open(HERE.parents[1] / "primshorts_1126" / "cells_live.json"))
CAL = json.load(open(HERE.parents[1] / "primshorts_1126" / "calib_live.json"))
L = ["# ROUND 11 — LIVE-L cost audit (tables)", "", "Educational only — not financial advice.", "",
     "All slippage in bps of the NBBO mid; s = +1 buy, −1 sell. `exc` = s × (fill − touch at submission) = cost beyond "
     "the quoted half-spread. CI = day-clustered bootstrap 95 %. n = fills, d = trading days.", ""]
SUM = {}

# ------------------------------------------------------------------------------------------- 1. provenance
L += ["## 1. LIVE-L provenance (research/primshorts_1126: load_live.py → calib_live.py → cells_live.json)", "",
      "Model: cost_R = a / w + b per (price bucket × exit kind); OLS on winsorised [1, 99] % per-trade realised cost in R; "
      "w = |decision ref − stop| in bps. Fit on even days, validated on odd days, refit on all days.", "",
      "| Cell | a (bps) | b (R) | n trades |", "|---|---|---|---|"]
for k in sorted(CELLS):
    a, b, n = CELLS[k]; L.append(f"| {k} | {a:.2f} | {b:.4f} | {n} |")
v = CAL["validation"]["ALL"]
L += ["", f"Validation (odd days): n {int(v['n'])}, live cost {v['live_R']:.4f}R vs LIVE-L {v['liveL_R']:.4f}R "
      f"(error {v['err_liveL']:+.4f}R); median stop width {v['med_w_bps']:.0f} bps; live cost {v['live_bps']:.1f} bps per round trip.", ""]
L += ["| Validation by stop width | n | live R | LIVE-L R | live bps | median w bps |", "|---|---|---|---|---|---|"]
for k, x in CAL["validation"]["wb"].items():
    L.append(f"| {k} | {int(x['n'])} | {x['live_R']:.4f} | {x['liveL_R']:.4f} | {x['live_bps']:.1f} | {x['med_w_bps']:.0f} |")
L.append("")

# ------------------------------------------------------------------------------------------- 2. Primary fills
f = pd.read_parquet(D / "fills11.parquet")
dfe = None
L += ["## 2. Primary paper fills (broker-confirmed submitted_at / filled_at), 2026-10-06..2026-12-01", "",
      "| Fill type | ToD | measure | n | d | mean bps | 95 % CI |", "|---|---|---|---|---|---|---|"]
def row(lbl, tod, meas, g, col, nd=2):
    t = F.boot(g, col); L.append(f"| {lbl} | {tod} | {meas} | {F.fmt(t, nd)} |"); return t
for role, lbl in (("entry_mkt", "market entry"), ("exit_mkt", "market exit")):
    g0 = f[f.role == role]
    for tod in ["all"] + sorted(g0.tod.unique()):
        g = g0 if tod == "all" else g0[g0.tod == tod]
        if len(g) < 20: continue
        for col, m in (("hs", "half-spread"), ("exc", "exc vs touch @submit"), ("drift", "mid drift submit→fill"),
                       ("vtf", "fill vs touch @fill"), ("delay_s", "paper delay (s)")):
            t = row(lbl, tod, m, g, col)
            SUM[f"prim|{role}|{tod}|{col}"] = t
g = f[f.role == "exit_stop"]
for col, m in (("hs", "half-spread @fill"), ("slip_stop", "fill vs stop price"), ("hs_trig", "half-spread @trigger"),
               ("exc_trig", "exc vs touch @trigger"), ("vtf", "fill vs touch @fill"), ("trig_delay", "trigger→fill (s)")):
    SUM[f"prim|stop|{col}"] = row("stop exit", "all", m, g, col)
g = f[f.role == "exit_target"].copy(); g["pi"] = g.s * (g.px - g.limit_price.astype(float)) / g.px * 1e4
SUM["prim|target|pi"] = row("target (limit)", "all", "fill vs limit (− = better)", g, "pi")
mk = f[f.type == "market"]
L += ["", f"Paper fill model: {np.mean(mk.vtf.abs() < 0.01):.0%} of market fills print exactly at the touch prevailing at the "
      f"fill time, {np.mean(mk.vtf < -0.01):.0%} inside, {np.mean(mk.vtf > 0.01):.0%} outside; {np.mean(f.n_part > 1):.0%} of "
      f"orders are split into several partial fills although the median order is ${mk.notional.median():,.0f} and fits inside "
      f"the displayed touch size {np.mean(mk.q_touch <= 1):.0%} of the time (median qty / touch size {mk.q_touch.median():.2f}).", ""]

# buckets for market orders (entries + exits)
mk = mk.assign(pb=pd.cut(mk.px, F.PB, labels=F.PBL, right=False).astype(str),
               hsb=pd.cut(mk.hs, [0, 2, 5, 10, 1e9], labels=["<2", "2-5", "5-10", "10+"], right=False).astype(str),
               sgb=pd.cut(mk.sig30, [0, 8, 15, 30, 1e9], labels=["<8", "8-15", "15-30", "30+"], right=False).astype(str),
               rvb=pd.cut(mk.rvol_pace, [0, 1, 2, 4, 1e9], labels=["<1", "1-2", "2-4", "4+"], right=False).astype(str),
               qtb=pd.cut(mk.q_touch, [0, 0.25, 1, 1e9], labels=["≤0.25", "0.25-1", ">1"], right=False).astype(str),
               ip=np.where(F.inplay(mk.assign(gap_pct=mk.gap_pct)), "in-play-like", "other"),
               wb=pd.cut(mk.w_bps, [0, 50, 100, 200, 1e9], labels=["<50", "50-100", "100-200", "200+"], right=False).astype(str))
L += ["### Market orders (entries + exits) by bucket: exc vs touch @submit", "",
      "| Split | bucket | n | d | mean bps | 95 % CI | half-spread bps |", "|---|---|---|---|---|---|---|"]
for col, lbl in (("pb", "price $"), ("hsb", "half-spread bps"), ("sgb", "σ30 1-min bps"), ("rvb", "pace RVOL"),
                 ("qtb", "qty / touch size"), ("ip", "in-play-like ($5+, RVOL≥2 or |gap|≥3 %)"), ("wb", "live stop width bps"),
                 ("tod", "time of day"), ("role", "role")):
    for k, g in mk.groupby(col):
        if len(g) < 20 or k == "nan": continue
        t = F.boot(g, "exc")
        L.append(f"| {lbl} | {k} | {F.fmt(t)} | {g.hs.mean():.2f} |")
        SUM[f"prim|mkt|{col}|{k}"] = t
x = mk.dropna(subset=["exc", "w_bps", "sig30"])
X = np.c_[np.ones(len(x)), x.w_bps / 100, x.sig30 / 10, x.hs]
beta, *_ = np.linalg.lstsq(X, x.exc.to_numpy(), rcond=None)
L += ["", f"OLS exc_bps = {beta[0]:+.2f} {beta[1]:+.3f}·(w/100 bps) {beta[2]:+.3f}·(σ30/10 bps) {beta[3]:+.3f}·half-spread "
      f"(n {len(x)}): non-spread slippage does not grow with the stop width or volatility in these fills.", ""]

# LIVE-L shape fitted to the spread alone
e = f[(f.role == "entry_mkt") & f.w_bps.notna()]; xx = f[(f.role == "exit_mkt") & f.w_bps.notna()]
L += ["### Where LIVE-L's b comes from: the same a / w + b form fitted to the quoted half-spread alone (Primary)", "",
      "| Leg | n | a (bps) | b (R) |", "|---|---|---|---|"]
for nm, g in (("entry half-spread", e), ("market-exit half-spread", xx)):
    a, b = np.linalg.lstsq(np.c_[1 / g.w_bps, np.ones(len(g))], (g.hs / g.w_bps).to_numpy(), rcond=None)[0]
    L.append(f"| {nm} | {len(g)} | {a:.2f} | {b:.4f} |"); SUM[f"spreadfit|{nm}"] = [a, b]
L += ["", "Spread in bps rises with the stop width across names (wide-stop names are volatile and wide-quoted), so the "
      "spread lands almost entirely in b, not in a. Rounds 6-10 dropped a as \"the spread part\" and kept b × w on top "
      "of the real-quote spread: that double-counts the spread and then scales it by w.", ""]

# ------------------------------------------------------------------------------------------- 3. other accounts
xp = D / "ext_q.parquet"
if xp.exists():
    t = pd.read_parquet(xp)
    t["s_e"] = np.where(t.side > 0, 1, -1); t["s_x"] = -t.s_e
    ms = (t.e_sub_bid + t.e_sub_ask) / 2; mf = (t.e_fill_bid + t.e_fill_ask) / 2; mx = (t.x_fill_bid + t.x_fill_ask) / 2
    t["hs"] = (t.e_sub_ask - t.e_sub_bid) / 2 / ms * 1e4
    t["exc"] = t.s_e * (t.entry - np.where(t.s_e > 0, t.e_sub_ask, t.e_sub_bid)) / ms * 1e4
    t["vtf_e"] = t.s_e * (t.entry - np.where(t.s_e > 0, t.e_fill_ask, t.e_fill_bid)) / mf * 1e4
    t["hs_x"] = (t.x_fill_ask - t.x_fill_bid) / 2 / mx * 1e4
    t["vtf_x"] = t.s_x * (t.exit - np.where(t.s_x > 0, t.x_fill_ask, t.x_fill_bid)) / mx * 1e4
    t["slip_stop"] = t.s_x * (t.exit - t.stop) / t.stop * 1e4
    t["px"] = t.entry
    t["date"] = t.date.astype(str).str[:10]
    if (D / "ext" / "daily.parquet").exists():
        dfe = F.daily_feats(pd.read_parquet(D / "ext" / "daily.parquet")); mfe = F.minute_feats(pd.read_parquet(D / "ext" / "min1.parquet"))
        t = F.attach(t, "signal_time", dfe, mfe)
        t["ip"] = np.where(F.inplay(t), "in-play-like", "other")
    else:
        t["ip"] = "n/a"
    xt = pd.to_datetime(t.exit_time, utc=True, format="mixed").dt.tz_convert(F.ET); xm = xt.dt.hour * 60 + xt.dt.minute
    t["xtod"] = np.where(xm >= 955, "15:55-16:00", "earlier")
    t["mkt_x"] = t.exit_reason.isin(["flatten", "timestop", "spy_exit"])
    L += ["## 3. Other 9 paper accounts (journal times = broker times; Testing 1/2, D/E/F, Gen, Graveyard, Explore 1, Live Lab)", "",
          "| Fill type | subset | measure | n | d | mean bps | 95 % CI |", "|---|---|---|---|---|---|---|"]
    en = t[t.e_sub_bid.notna()]
    for sub, g in [("all", en)] + [(k, g) for k, g in en.groupby("ip")]:
        for col, m in (("hs", "half-spread"), ("exc", "exc vs touch @submit"), ("vtf_e", "fill vs touch @fill")):
            r_ = F.boot(g, col); L.append(f"| market entry 10:00-11:30 | {sub} | {m} | {F.fmt(r_)} |"); SUM[f"ext|entry|{sub}|{col}"] = r_
    ex = t[t.mkt_x & t.x_fill_bid.notna()]
    for sub, g in [("all", ex), ("15:55-16:00", ex[ex.xtod == "15:55-16:00"])] + [(f"15:55 {k}", g) for k, g in ex[ex.xtod == "15:55-16:00"].groupby("ip")]:
        for col, m in (("hs_x", "half-spread @fill"), ("vtf_x", "fill vs touch @fill")):
            r_ = F.boot(g, col); L.append(f"| market exit | {sub} | {m} | {F.fmt(r_)} |"); SUM[f"ext|exit|{sub}|{col}"] = r_
    st = t[(t.exit_reason == "stop") & t.x_fill_bid.notna()]
    for sub, g in [("all", st)] + [(k, g) for k, g in st.groupby("ip")]:
        for col, m in (("hs_x", "half-spread @fill"), ("slip_stop", "fill vs stop price"), ("vtf_x", "fill vs touch @fill")):
            r_ = F.boot(g, col); L.append(f"| stop exit | {sub} | {m} | {F.fmt(r_)} |"); SUM[f"ext|stop|{sub}|{col}"] = r_
    L.append("")
    T_ext = t
else:
    T_ext = None

# ------------------------------------------------------------------------------------------- 4. independent estimate
pool = mk[mk.ip == "in-play-like"].copy()
if T_ext is not None and "adv_usd" in T_ext:
    pool = pd.concat([pool[["px", "atr_pct", "adv_usd", "hs", "date"]],
                      T_ext[T_ext.ip == "in-play-like"][["px", "atr_pct", "adv_usd", "hs", "date"]]])
pool = pool.dropna(subset=["atr_pct", "adv_usd"])
pool = pool[pool.adv_usd >= 10e6]   # rounds 9-10 liquid filter: ADV >= $10M
L += ["## 4. Independent estimate: half-spread + square-root impact (in-play-like fills)", "",
      "Pool: in-play-like fills ($5+, pace RVOL ≥ 2 or |gap| ≥ 3 %) on names with ADV ≥ $10M (the rounds 9-10 liquid filter). "
      "Impact per side = Y × daily ATR % × √(Q / ADV$), Y = 1 (upper end of the published 0.5-1 range). The square-root law "
      "is fitted on meta-orders of ~0.1-10 % of ADV; at Q / ADV ~ 1e-4 it is an extrapolation and an upper bound, since "
      "an order inside the displayed touch size pays no book walk.", "",
      "| Order size Q | n | median bps | p90 bps | mean bps |", "|---|---|---|---|---|"]
for Q in (3_000, 5_000, 25_000, 100_000):
    imp = 1.0 * pool.atr_pct * 100 * np.sqrt(Q / pool.adv_usd)
    L.append(f"| ${Q:,} | {len(imp)} | {imp.median():.2f} | {imp.quantile(.9):.2f} | {imp.mean():.2f} |")
    SUM[f"impact|{Q}"] = [float(imp.median()), float(imp.quantile(.9)), float(imp.mean())]
ipm = mk[(mk.ip == "in-play-like")].dropna(subset=["touch_sz"])
for Q in (3_000, 25_000):
    L.append(f"\nOrders of ${Q:,} that fit inside the displayed touch size (in-play-like Primary market orders, n {len(ipm)}): {np.mean(Q / ipm.px <= ipm.touch_sz):.0%}.")
L.append(f"\nIn-play-like quoted half-spread: median {pool.hs.median():.2f} bps, mean {pool.hs.mean():.2f} bps (n {len(pool)}).\n")

# ------------------------------------------------------------------------------------------- 5. correction params
ent_pt = SUM.get("ext|entry|in-play-like|exc", SUM["prim|entry_mkt|all|exc"])
ex_pt = SUM["prim|exit_mkt|15:55-16:00|exc"]
imp25 = SUM["impact|25000"][2]   # mean (a mean cost needs the mean impact) at 5-8x the live order size
P = {"pt_rt_bps": max(0.0, ent_pt[2]) + max(0.0, ex_pt[2]),
     "hi_rt_bps": max(0.0, ent_pt[4]) + max(0.0, ex_pt[4]) + 2 * imp25,
     "entry_exc": ent_pt, "exit1555_exc": ex_pt, "impact_mean_25k": imp25}
json.dump(P, open(HERE / "out" / "params11.json", "w"), indent=1, default=float)
json.dump({k: list(map(float, v)) for k, v in SUM.items()}, open(HERE / "out" / "summary11.json", "w"), indent=1)
L += ["## 5. Proposed non-spread round-trip allowance (PROPOSAL ONLY — needs a ledger entry and owner approval)", "",
      f"- P11-pt: measured exc, entry {ent_pt[2]:+.2f} bps (floored at 0) + 15:55 market exit {ex_pt[2]:+.2f} bps → {P['pt_rt_bps']:.2f} bps per round trip",
      f"- P11-hi: upper CIs ({ent_pt[4]:+.2f} + {ex_pt[4]:+.2f}) + 2 × mean impact at $25k ({imp25:.2f}) → {P['hi_rt_bps']:.2f} bps per round trip",
      "- both keep the LR8 explicit items (1 bp entry cushion, max(1 bp, $0.01) exit, SEC/TAF/CAT, 1.2 bp borrow on shorts) "
      "and the full quoted spread at the real NBBO; they replace only LIVE-L's b × w.", ""]
(HERE / "out").mkdir(exist_ok=True)
open(HERE / "out" / "tables_part1.md", "w").write("\n".join(L) + "\n")
print("\n".join(L))
