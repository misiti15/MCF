"""WK-10 A score: bar 1 (what is left at 09:50 of pre-09:50 catalogue moves) and bar 2 (three 09:45 states vs the same-minute
control), exactly as PREREG.md. R = E2 2-year screen (lab t1s1 labels of the 09:50 frame row, production + time-of-day costs,
mcf.research.gates.prod_r). Usage: python score.py <scratch with days.parquet> <out_dir>. Educational only - not financial advice."""
import json, math, sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as pads
ROOT = Path("/home/user/MCF"); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research/history2y"))
import lib
from mcf.research.gates import prod_r
S, OUT = Path(sys.argv[1]), Path(sys.argv[2])
EXCL = {"SPY", "QQQ", "IWM", "DIA", "SQQQ", "SPXS", "SPXU", "SDS", "SH", "PSQ", "QID", "SOXS", "TZA", "SRTY", "TECS", "FAZ", "UVXY", "UVIX",
        "VXX", "VIXY", "SDOW", "LABD", "TSLQ", "NVDQ", "TSDD", "DUST", "YANG", "TQQQ", "SPXL", "UPRO", "SSO", "QLD", "SOXL", "TNA", "TECL",
        "FAS", "LABU", "NVDL", "TSLL", "MUU", "NUGT", "YINN", "UDOW", "SVIX", "SVXY", "CONL", "MSTU", "ETHU", "BITX"}   # greenweek gapup EXCL
lines = []
def p(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); lines.append(s)
def day_t(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    return float(v.mean() / (v.std(ddof=1) / math.sqrt(len(v)))) if len(v) > 2 and v.std() > 0 else float("nan")

cols = ["symbol", "date", "tod", "close", "atr_d", "adv20", "r_long_t1s1", "win_long_t1s1", "r_short_t1s1", "win_short_t1s1"]
F = []
for m in lib.months():
    assert m not in lib.LOCKED_MONTHS
    F.append(pads.dataset(str(lib.DATA / "frames" / f"month={m}"), format="parquet").to_table(columns=cols, filter=pads.field("tod") == 950).to_pandas())
F = pd.concat(F, ignore_index=True); F["date"] = F.date.astype(str); F["symbol"] = F.symbol.astype(str)
for sd in ("long", "short"):
    ok = np.isfinite(F[f"r_{sd}_t1s1"].to_numpy(float))
    F[f"net_{sd}"] = np.where(ok, prod_r(F[f"r_{sd}_t1s1"].to_numpy(float), F[f"win_{sd}_t1s1"].to_numpy(float), F.close.to_numpy(float),
                                         F.atr_d.to_numpy(float), "t1s1", tod=F.tod.to_numpy(float)), np.nan)
X = pd.read_parquet(S / "days.parquet").merge(F[["symbol", "date", "close", "atr_d", "adv20", "net_long", "net_short"]], on=["symbol", "date"])
assert not X.date.between(*lib.LOCKED).any()
lastmax = X.groupby("date").last_mm.transform("max")
X = X[~X.symbol.isin(EXCL) & (X.adv20 >= 95e6) & (X.p50 >= 5) & (X.atr_d > 0) & (X.n20 >= 15) & X.up_move.notna() & (X.last_mm >= lastmax - 5)].reset_index(drop=True)
a = X.atr_d
X["up_atr"], X["dn_atr"] = X.up_move / a, X.dn_move / a
X["hitL"] = (X.hi_110 >= X.p50 + 0.5 * a).astype(float); X["hitS"] = (X.lo_110 <= X.p50 - 0.5 * a).astype(float)
X["half"] = np.where(X.date <= "2025-12-31", "H1 (2024-10, 2025-03..12)", "H2 (2026-01..12-03)")
nses = X.date.nunique()
p(f"WK-10 A | 2-year history bars (1-min cache + lab 09:50 row) | sessions {nses} ({X.date.min()}..{X.date.max()}), universe names/session {len(X) / nses:.0f}, locked block never read")
p(f"frame-vs-minute check: median |frame 09:50 close / minute P50 - 1| = {((X.close / X.p50 - 1).abs()).median() * 1e4:.2f} bp")

# ------------------------------------------------------------------ catalogue and bar 1
C = []
for side, col, mmc in ((1, "up_atr", "up_mm"), (-1, "dn_atr", "dn_mm")):
    b = X.sort_values(["date", col], ascending=[True, False]); b = b[b.groupby("date").cumcount() < 25].copy()
    b["side"], b["move_atr"], b["dec_mm"] = side, b[col], b[mmc]; C.append(b)
C = pd.concat(C, ignore_index=True)
C["pre"] = C.dec_mm < 20
e = (C.dec_mm + 90).clip(upper=385)
own_hi = np.select([e == 95, e == 100, e == 105], [C.hi_95, C.hi_100, C.hi_105], np.nan); own_lo = np.select([e == 95, e == 100, e == 105], [C.lo_95, C.lo_100, C.lo_105], np.nan)
C["res_own"] = np.where(C.side == 1, own_hi - C.p50, C.p50 - own_lo) / C.atr_d
C["res_90"] = np.where(C.side == 1, C.hi_110 - C.p50, C.p50 - C.lo_110) / C.atr_d
C["res_eod"] = np.where(C.side == 1, C.hi_385 - C.p50, C.p50 - C.lo_385) / C.atr_d
C["net"] = np.where(C.side == 1, C.net_long, C.net_short)
incat = set(zip(C.date, C.symbol))
ctl = X[[(d, s) not in incat for d, s in zip(X.date, X.symbol)]]
cday = ctl.groupby("date").agg(cL=("net_long", "mean"), cS=("net_short", "mean"), n=("symbol", "size"))
ctl_res = pd.concat([((ctl.hi_110 - ctl.p50) / ctl.atr_d), ((ctl.p50 - ctl.lo_110) / ctl.atr_d)])
P = C[C.pre].copy()
R = {"sessions": int(nses), "catalogue_rows": int(len(C)), "pre_share": round(float(C.pre.mean()), 4), "pre_n": int(len(P))}
p(f"\n== Catalogue (top 25 long + 25 short / session, decision 09:35..15:00, 90-min window): {len(C)} moves; decided before 09:50: {len(P)} = {C.pre.mean():.1%}"
  f" (long {C[C.side == 1].pre.mean():.1%}, short {C[C.side == -1].pre.mean():.1%}); median move all {C.move_atr.median():.2f} ATR, pre-09:50 {P.move_atr.median():.2f} ATR")
b1 = float((P.res_own >= 0.5).mean()); R["bar1_share_own_window"] = round(b1, 4)
bd = P.assign(ok=P.res_own >= 0.5).groupby("date").ok.mean()
p(f"BAR 1  share of pre-09:50 moves with >= 0.5 ATR left from the 09:50 price (own window): {b1:.1%}  (need >= 40%)  -> {'MET' if b1 >= 0.40 else 'NOT MET'}"
  f"   [per-session mean {bd.mean():.1%}, sessions >= 40%: {(bd >= 0.4).mean():.0%}; long {(P[P.side == 1].res_own >= 0.5).mean():.1%}, short {(P[P.side == -1].res_own >= 0.5).mean():.1%}]")
for k, lab in (("res_own", "own window (decision + 90 min)"), ("res_90", "09:50 -> 11:20"), ("res_eod", "09:50 -> 15:55")):
    p(f"   residual {lab}: median {P[k].median():.2f} ATR, mean {P[k].mean():.2f}, share >= 0.5 ATR {(P[k] >= 0.5).mean():.1%}, >= 1.0 ATR {(P[k] >= 1.0).mean():.1%}, <= 0.1 ATR {(P[k] <= 0.1).mean():.1%}")
    R[f"{k}_median"] = round(float(P[k].median()), 3); R[f"{k}_share05"] = round(float((P[k] >= 0.5).mean()), 4)
p(f"   share of the whole move already done by 09:50 (1 - residual / move, own window): median {(1 - P.res_own / P.move_atr).median():.0%}")
p(f"   by decision time: " + "; ".join(f"09:{30 + int(m)}: n {len(g)}, >= 0.5 ATR left {(g.res_own >= 0.5).mean():.1%}" for m, g in P.groupby("dec_mm")))
p(f"   by half: " + "; ".join(f"{h}: {(g.res_own >= 0.5).mean():.1%} (n {len(g)})" for h, g in P.groupby("half")))
p(f"   same-minute control (names in neither list, either side, 09:50 -> 11:20): share >= 0.5 ATR {(ctl_res >= 0.5).mean():.1%}, median {ctl_res.median():.2f} ATR")
Pn = P[P.net.notna()].copy(); Pn["ctl"] = np.where(Pn.side == 1, Pn.date.map(cday.cL), Pn.date.map(cday.cS))
d = Pn.groupby("date").agg(r=("net", "mean"), c=("ctl", "mean"), tot=("net", "sum"))
best = d.tot.idxmax()
p(f"   R of a 09:50 entry in the move's direction (E2 2-year screen, t1s1, prod + TOD costs; HINDSIGHT list = ceiling, not a setup): n {len(Pn)}, avg {Pn.net.mean():+.3f}R,"
  f" win {(Pn.net > 0).mean():.1%}, day t {day_t(d.r):.1f}, w/o best day {Pn[Pn.date != best].net.mean():+.3f}, best-day share {d.tot.max() / d.tot.sum():.1%};"
  f" same-minute control {Pn.ctl.mean():+.3f}R")
R.update(pre_entry950_avg_r=round(float(Pn.net.mean()), 4), pre_entry950_ctl_r=round(float(Pn.ctl.mean()), 4))
Q = C[~C.pre & C.net.notna()]
p(f"   context: moves decided at/after 09:50, same label taken at 09:50 in the move's direction: avg {Q.net.mean():+.3f}R (n {len(Q)})")

# ------------------------------------------------------------------ bar 2: three 09:45 states
o, p45 = X.open, X.p45
pos = (p45 - X.l15) / (X.h15 - X.l15).replace(0, np.nan)
D1 = np.sign(p45 - o)
s1 = ((p45 - o).abs() >= 0.5 * a) & (((D1 > 0) & (pos >= 0.75)) | ((D1 < 0) & (pos <= 0.25))) & (X.v15 >= 2 * X.v15_med) & (X.n15 >= 11)
gap = o - X.prev_close; D2 = np.sign(gap)
s2 = (gap.abs() >= 0.5 * a) & (D2 * (p45 - o) > 0) & (D2 * (p45 - X.vwap15) > 0) & (X.n15 >= 11)
up_fail = ((X.h10 - o) >= 0.4 * a) & ((o - p45) >= 0.1 * a); dn_fail = ((o - X.l10) >= 0.4 * a) & ((p45 - o) >= 0.1 * a)
s3 = (up_fail | dn_fail) & (X.n15 >= 11); D3 = np.where(dn_fail, 1.0, -1.0)
STATES = {"S1 DRIVE-HOLD": (s1.fillna(False), D1), "S2 GAP-HOLD": (s2.fillna(False), D2), "S3 FAILED-PUSH": (s3.fillna(False), pd.Series(D3, index=X.index))}
R["states"] = {}
for name, (msk, D) in STATES.items():
    msk = np.asarray(msk, bool); D = np.asarray(D, float)
    X["_in"] = msk; X["_D"] = D
    X["_hit"] = np.where(D > 0, X.hitL, X.hitS); X["_opp"] = np.where(D > 0, X.hitS, X.hitL); X["_r"] = np.where(D > 0, X.net_long, X.net_short)
    X["_chit"] = (X.hitL + X.hitS) / 2; X["_cr"] = (X.net_long + X.net_short) / 2
    st, ct = X[X._in], X[~X._in]
    g = pd.DataFrame({"s": st.groupby("date")._hit.mean(), "o": st.groupby("date")._opp.mean(), "n": st.groupby("date").size()}).join(
        ct.groupby("date").agg(c=("_chit", "mean"), cr=("_cr", "mean")), how="inner")
    ratio = g.s.mean() / g.c.mean(); t = day_t(g.s - g.c); ts = day_t(g.s - 1.5 * g.c)
    ok = (ratio >= 1.5) and (t >= 2)
    p(f"\n== {name}: {len(st)} name-sessions on {len(g)} of {nses} sessions ({len(st) / nses:.1f}/session; long {int((st._D > 0).sum())}, short {int((st._D < 0).sum())})")
    p(f"BAR 2  hit +0.5 ATR from 09:50 by 11:20 in the state's direction: state {g.s.mean():.1%} vs same-minute control {g.c.mean():.1%} -> ratio {ratio:.2f} (need >= 1.5),"
      f" day t (state - control) {t:.2f} (need >= 2) -> {'MET' if ok else 'NOT MET'}   [stricter t of (state - 1.5 x control): {ts:.2f}; pooled name-level hit {st._hit.mean():.1%}]")
    p(f"   opposite direction (-0.5 ATR) hit: {g.o.mean():.1%}  -> right-way minus wrong-way {g.s.mean() - g.o.mean():+.1%} (day t {day_t(g.s - g.o):.2f}); both {((st._hit == 1) & (st._opp == 1)).mean():.1%}")
    sr = st[st._r.notna()]; dd = sr.groupby("date").agg(r=("_r", "mean"), tot=("_r", "sum")); best = dd.tot.idxmax()
    dd = dd.join(g.cr); tot = dd.tot.sum()
    p(f"   R of a 09:50 entry in the state's direction (E2 2-year screen, t1s1, prod + TOD costs): n {len(sr)}, avg {sr._r.mean():+.4f}R, win {(sr._r > 0).mean():.1%}, day t {day_t(dd.r):.2f},"
      f" w/o best day {sr[sr.date != best]._r.mean():+.4f}, best-day share {(dd.tot.max() / tot if tot > 0 else float('nan')):.0%}; control {dd.cr.mean():+.4f}R, excess day t {day_t(dd.r - dd.cr):.2f}")
    sub = {}
    for lab, mk in (("long", st._D > 0), ("short", st._D < 0)):
        q = st[mk]; gg = pd.DataFrame({"s": q.groupby("date")._hit.mean()}).join(g.c, how="inner")
        sub[lab] = {"n": int(len(q)), "hit": round(float(gg.s.mean()), 4), "ratio": round(float(gg.s.mean() / gg.c.mean()), 3), "t": round(day_t(gg.s - gg.c), 2), "avg_r": round(float(q._r.mean()), 4)}
    for h in sorted(X.half.unique()):
        q = st[st.half == h]; gg = g[g.index.isin(q.date.unique())]
        sub[h] = {"n": int(len(q)), "hit": round(float(gg.s.mean()), 4), "ctl": round(float(gg.c.mean()), 4), "ratio": round(float(gg.s.mean() / gg.c.mean()), 3), "t": round(day_t(gg.s - gg.c), 2), "avg_r": round(float(q._r.mean()), 4)}
    for k, v in sub.items():
        p(f"   {k}: {v}")
    R["states"][name] = {"n": int(len(st)), "sessions": int(len(g)), "hit": round(float(g.s.mean()), 4), "ctl": round(float(g.c.mean()), 4), "ratio": round(float(ratio), 3), "t": round(t, 2),
                         "t_strict": round(ts, 2), "opp_hit": round(float(g.o.mean()), 4), "t_right_minus_wrong": round(day_t(g.s - g.o), 2), "avg_r": round(float(sr._r.mean()), 4), "r_day_t": round(day_t(dd.r), 2),
                         "r_wo_best": round(float(sr[sr.date != best]._r.mean()), 4), "ctl_r": round(float(dd.cr.mean()), 4), "r_excess_t": round(day_t(dd.r - dd.cr), 2), "bar2_met": bool(ok), "splits": sub}
R["bar1_met"] = bool(b1 >= 0.40); R["any_state_met"] = any(v["bar2_met"] for v in R["states"].values())
R["verdict"] = "GO" if R["bar1_met"] and R["any_state_met"] else "NO-GO"; R["configs"] = 3
p(f"\nVERDICT: bar 1 {'met' if R['bar1_met'] else 'not met'}; states meeting bar 2: {[k for k, v in R['states'].items() if v['bar2_met']] or 'none'} -> {R['verdict']}   (configurations: 3)")
p("Educational only - not financial advice.")
(OUT / "results.json").write_text(json.dumps(R, indent=1)); (OUT / "score_out.txt").write_text("\n".join(lines) + "\n")
