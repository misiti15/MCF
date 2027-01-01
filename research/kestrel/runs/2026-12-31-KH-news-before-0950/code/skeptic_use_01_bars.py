# Educational only — not financial advice
"""KH-10 skeptic USE, step 1 (no network): reproduction, Amendment-1 sensitivity, usability counts, weight grid,
sub-populations, and direction-free move sizes against a round-trip LR8 / LR8-strict cost LINE.
Bar study on Live session bars + live-ingested news stamps (HOLDOUT 24 sessions 2026-11-16..12-23; DEV 16 sessions
for the refit only). NOT Live trades; no trade is simulated; no R of a trade appears. Every X row is POST-HOC and
counted (see the tally at the end)."""
from __future__ import annotations

import io
import json

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

import analyst_b_match as AB
from skeptic_use_common import HEAD, OUT, RUN, fmt, load, recall, ser_stats, topk

BUF = io.StringIO()
ROWS = []
NX = [0]


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    BUF.write(s + "\n")


def X(label, ser, n, dec=2, **kw):
    NX[0] += 1
    st = ser_stats(ser, n)
    cid = f"X{NX[0]:02d}"
    ROWS.append({"cfg": cid, "label": label, **st, **kw})
    P(f"{cid} {label}: {fmt(st, dec)}" + ("" if not kw else " | " + ", ".join(f"{k} {v:.2f}" if isinstance(v, float) else f"{k} {v}" for k, v in kw.items())))
    return st


def matched(u, pairs, col, report=None):
    """Per-session unit mean, control mean (mean over units of the unit's control mean) of a column."""
    v = u[col].to_numpy(float)
    ses = u.session.to_numpy()
    t = pd.DataFrame({"i": pairs.i.to_numpy(), "c": v[pairs.j.to_numpy()]})
    cm = t.groupby("i").c.mean()
    idx = cm.index.to_numpy()
    ok = np.isfinite(v[idx]) & np.isfinite(cm.to_numpy())
    if report is not None:
        ok &= report[idx]
    idx, cmv = idx[ok], cm.to_numpy()[ok]
    ur = pd.Series(v[idx]).groupby(ses[idx]).mean()
    cr = pd.Series(cmv).groupby(ses[idx]).mean()
    return ur, cr, int(len(idx))


u = load("holdout")
d = load("dev")
C = json.load(open(f"{RUN}/frozen/coefs.json"))["fits"]["S1"]["coef"]
N = len(u)
hl = u.hl_any.to_numpy(bool)
yb = u.y.to_numpy(bool)
u["yf"] = u.y.astype(float)
t9 = topk(u, u.s9, 50)
s1 = C["s9"] * u.s9 + C["hl_any"] * hl
t1 = topk(u, s1, 50)
r9 = recall(u, t9)
sin, sout = t1 & ~t9, t9 & ~t1
ses = u.session.to_numpy()
per = lambda m: pd.Series(np.asarray(m, float)).groupby(ses).sum()

P("== A. Reproduction (own top-k, own statistics; matcher imported)")
a1 = recall(u, t1) - r9
P("A1 reproduced:", fmt(ser_stats(a1, N)), f"| levels {recall(u, t1).mean():.2f} vs {r9.mean():.2f} | movers {int((yb & t1).sum())} vs {int((yb & t9).sum())} of {int(yb.sum())}")
pB = AB.match(u, hl, ~hl)
ur, cr, nB = matched(u, pB, "yf")
b1 = 100 * (ur - cr)
P("B1 reproduced:", fmt(ser_stats(b1, nB)), f"| levels {100 * ur.mean():.2f} vs {100 * cr.mean():.2f}")
ho = u.hl_other.to_numpy(bool)
pC = AB.match(u, ho, ~hl)
urc, crc, nC = matched(u, pC, "yf")
P("C1 reproduced:", fmt(ser_stats(100 * (urc - crc), nC)), f"| levels {100 * urc.mean():.2f} vs {100 * crc.mean():.2f}")

P("\n== B. Amendment 1 sensitivity (would the old reading - drop DEV 2026-10-30 - change the gated answer?)")


def fit(df):
    m = LogisticRegression(C=1.0, max_iter=2000, tol=1e-8).fit(np.c_[df.s9.to_numpy(float), df.hl_any.to_numpy(float)], df.y.to_numpy(int))
    return m.coef_[0]


cf = fit(d)
P(f"full-DEV refit: s9 {cf[0]:.6f} hl_any {cf[1]:.6f} (frozen {C['s9']:.6f} / {C['hl_any']:.6f})")
cd = fit(d[d.session != "2026-10-30"])
P(f"DEV without 2026-10-30 (15 sessions): s9 {cd[0]:.6f} hl_any {cd[1]:.6f}, c/b {cd[1] / cd[0]:.4f} (frozen 0.4685)")
tx = topk(u, cd[0] * u.s9 + cd[1] * hl, 50)
X("A1 with the S1 weight fitted on DEV without 2026-10-30", recall(u, tx) - r9, N, names_differ_vs_frozen_list=int((tx != t1).sum() // 2))
P("B1 / C1 carry no fitted weight: dropping a DEV session cannot change their HOLDOUT value.")

P("\n== C. Usability counts (HOLDOUT, per session)")
k = pd.DataFrame({"flagged": per(hl), "flagged_res": per(u.hl_res), "flagged_in_top50": per(hl & t9), "movers": per(yb),
                  "flagged_movers": per(hl & yb), "flagged_movers_in_top50": per(hl & yb & t9), "flagged_movers_shortable": per(hl & yb & u.shortable),
                  "swapped_in": per(sin), "swapped_in_hits": per(sin & yb), "swapped_out_hits": per(sout & yb),
                  "top50_hits_s9": per(t9 & yb), "top50_hits_S1": per(t1 & yb)})
k.to_csv(f"{OUT}/01_counts_per_session.csv")
P(k.describe().loc[["mean", "min", "50%", "max"]].round(1).T.to_string())
P(f"pooled: precision of the tag {100 * (hl & yb).sum() / hl.sum():.2f}% ({int((hl & yb).sum())} of {int(hl.sum())}) | base {100 * yb.mean():.2f}% | "
  f"no headline {100 * (~hl & yb).sum() / (~hl).sum():.2f}% | s9 top 50 {100 * (t9 & yb).sum() / t9.sum():.2f}% | S1 top 50 {100 * (t1 & yb).sum() / t1.sum():.2f}%")
P(f"flagged movers: {int((hl & yb).sum())}; already in s9 top 50: {int((hl & yb & t9).sum())}; new to the list via S1: {int((sin & yb).sum())}; pushed out: {int((sout & yb).sum())}")
g = lambda m: f"common+ETB (snapshot) {100 * u.shortable[m].mean():.1f}% | class unknown {100 * (~u.class_known[m]).mean():.1f}% | lev/inv {100 * u.lev_inv[m].mean():.1f}% | n {int(m.sum())}"
for nm, m in (("all eligible", np.ones(N, bool)), ("flagged", hl), ("flagged movers", hl & yb), ("unflagged movers", ~hl & yb),
              ("swapped in", sin), ("swapped out", sout), ("swapped-in hits", sin & yb), ("swapped-out hits", sout & yb)):
    P(f"  borrow flag, {nm}: {g(m)}")

P("\n== D. Is the fail an artefact of the DEV weight? weight grid scored on the HOLDOUT (post-hoc; an upper bound, not a result)")
best = None
for r in (0.1, 0.25, 1.0, 2.0):
    tm = topk(u, u.s9 + r * hl, 50)
    st = X(f"A1 form, c/b = {r} (frozen 0.47)", recall(u, tm) - r9, N, swaps_a_session=float((tm & ~t9).sum() / 24))
ch = fit(u)
th = topk(u, ch[0] * u.s9 + ch[1] * hl, 50)
X(f"A1 form, weight FITTED ON THE HOLDOUT itself (in-sample oracle, c/b {ch[1] / ch[0]:.3f})", recall(u, th) - r9, N, swaps_a_session=float((th & ~t9).sum() / 24))

P("\n== E. Sub-populations (post-hoc; 'no lift' hiding something?)")
for t in (0, 1, 2):
    m = (u.ladv_t3 == t).to_numpy()
    a, b, n = matched(u, pB, "yf", report=m)
    X(f"B1 form inside ladv tercile {t + 1} of 3 (1 = least liquid)", 100 * (a - b), n, unit=float(100 * a.mean()), ctrl=float(100 * b.mean()))
for yc in ("y_up", "y_dn"):
    u[yc + "f"] = u[yc].astype(float)
    a, b, n = matched(u, pB, yc + "f")
    X(f"B1 form, target {yc} (who only: member of that list)", 100 * (a - b), n, unit=float(100 * a.mean()), ctrl=float(100 * b.mean()))
for yc in ("y_up", "y_dn"):
    X(f"A1 lists, recall over {yc} members", recall(u, t1, yc) - recall(u, t9, yc), N, S1=float(recall(u, t1, yc).mean()), s9=float(recall(u, t9, yc).mean()))
sh = u.shortable.to_numpy(bool)
ps = AB.match(u, hl & sh, ~hl & sh)
a, b, n = matched(u, ps, "yf")
X("B1 form, common+ETB names only (units and controls)", 100 * (a - b), n, unit=float(100 * a.mean()), ctrl=float(100 * b.mean()))
u["y_sh"] = u.yf * sh
X("A1 lists, recall over common+ETB movers", recall(u, t1, "y_sh") - recall(u, t9, "y_sh"), N)
a, b, n = matched(u, pB, "yf", report=(u.hl_n == 2).to_numpy() & ~t9)
X("B1 form, exactly 2 items AND outside s9's top 50 (DC2-2 was +1.79)", 100 * (a - b), n, unit=float(100 * a.mean()), ctrl=float(100 * b.mean()))
a, b, n = matched(u, pB, "yf", report=(u.gap_t3 == 2).to_numpy() & ~t9)
X("B1 form, top gap tercile AND outside s9's top 50 (DB1 top gap was +2.57)", 100 * (a - b), n, unit=float(100 * a.mean()), ctrl=float(100 * b.mean()))
a, b, n = matched(u, pB, "yf", report=(u.s9_rank > 50).to_numpy() & (u.s9_rank <= 100).to_numpy())
X("B1 form, units at s9 rank 51-100 (the names a re-order could pull in)", 100 * (a - b), n, unit=float(100 * a.mean()), ctrl=float(100 * b.mean()))
# results names: are the controls inside the list too? (DC3 +20.71 with 50 of 52 movers already listed)
res = u.hl_res.to_numpy(bool)
P(f"results-headline names: {int(res.sum())}; in s9 top 50 {int((res & t9).sum())}; movers {int((res & yb).sum())}, of them in top 50 {int((res & yb & t9).sum())}; "
  f"results names OUTSIDE top 50: {int((res & ~t9).sum())} names, {int((res & ~t9 & yb).sum())} movers ({100 * (res & ~t9 & yb).sum() / max(1, (res & ~t9).sum()):.1f}%)")

P("\n== F. Direction-free move sizes after 09:50 (sizes only: no side, no trade, no simulator) and the cost line")
v = u.valid_e.to_numpy(bool)
P(f"rows with a 09:51 bar and 11:21 / 15:54 prices: {100 * v.mean():.1f}% ({int(v.sum()):,})")
tab = []
for nm, m in (("all eligible", v), ("no headline", v & ~hl), ("flagged (hl_any)", v & hl), ("flagged, no results headline", v & ho), ("results headline", v & res),
              ("s9 top 50", v & t9), ("s9 top 50, headline", v & t9 & hl), ("s9 top 50, no headline", v & t9 & ~hl),
              ("outside top 50, headline", v & ~t9 & hl), ("outside top 50, no headline", v & ~t9 & ~hl),
              ("swapped in", v & sin), ("swapped out", v & sout), ("movers (y)", v & yb), ("flagged movers", v & yb & hl), ("unflagged movers", v & yb & ~hl)):
    x = u[m]
    tab.append({"group": nm, "n": len(x), "rx_atr_mean": x.rx_atr.mean(), "rx_atr_med": x.rx_atr.median(), "best_atr_med": x.best_atr.median(),
                "abs_to_1121_bp_med": x.abs_90_bp.median(), "abs_to_1554_bp_med": x.abs_cl_bp.median(), "abs_to_1554_R_med": x.abs_cl_R.median(),
                "lr8_rt_bp_med": x.lr8_bp.median(), "strict_rt_bp_med": x.strict_bp.median(), "lr8_rt_R_med": x.lr8_R.median(), "strict_rt_R_med": x.strict_R.median(),
                "strict_R_p90": x.strict_R.quantile(0.9), "share_strict_le_0.15R": 100 * (x.strict_R <= 0.15).mean(), "share_lr8_le_0.15R": 100 * (x.lr8_R <= 0.15).mean(),
                "share_abs1554_gt_2x_strict": 100 * (x.abs_cl_R > 2 * x.strict_R).mean()})
tab = pd.DataFrame(tab)
tab.to_csv(f"{OUT}/01_move_and_cost_levels.csv", index=False)
P(tab.round(2).to_string(index=False))
P("(rx_atr = range expansion beyond the 09:30-09:50 range, in ATR14; best_atr = KH-06 catalogue move after 09:50 from the best decision point, hindsight;\n"
  " abs_to_* = |09:51 open -> 11:21 / 15:54|, no side; lr8 / strict = round-trip cost of a time exit, no stop; 1R = 0.25 x ATR14 as in the KH-04 engine.)")
for col, dec in (("rx_atr", 3), ("abs_cl_R", 3), ("abs_90_R", 3), ("best_atr", 3)):
    a, b, n = matched(u, pB, col, report=v)
    X(f"matched (B1 pairs) difference in {col}: headline names - controls", a - b, n, dec, unit=float(a.mean()), ctrl=float(b.mean()))
a, b, n = matched(u, pC, "rx_atr", report=v)
X("matched (C1 pairs) difference in rx_atr: non-results headline names - controls", a - b, n, 3, unit=float(a.mean()), ctrl=float(b.mean()))
for col in ("rx_atr", "abs_cl_R"):
    a, b, n = matched(u, pB, col, report=v & t9)
    X(f"matched difference in {col}, units inside s9's top 50 (DB4_in form)", a - b, n, 3, unit=float(a.mean()), ctrl=float(b.mean()))
for col in ("rx_atr", "abs_cl_R"):
    a = u[v & sin].groupby("session")[col].mean()
    b = u[v & sout].groupby("session")[col].mean()
    X(f"swapped-in minus swapped-out names, {col}", (a - b), int((v & (sin | sout)).sum()), 3, swapped_in=float(a.mean()), swapped_out=float(b.mean()))
# the list as a whole: does S1's list hold more after-09:50 movement than s9's?
for col in ("rx_atr", "abs_cl_R"):
    a = u[v & t1].groupby("session")[col].mean()
    b = u[v & t9].groupby("session")[col].mean()
    X(f"mean {col} of S1's top 50 minus s9's top 50", a - b, int(v.sum()), 3, S1=float(a.mean()), s9=float(b.mean()))
a, b, n = matched(u, pB, "strict_R", report=v)
P(f"cost line, matched: LR8-strict round trip {a.mean():.3f}R headline names vs {b.mean():.3f}R controls (difference {fmt(ser_stats(a - b, n), 3)})")

P(f"\nPOST-HOC configurations in this script: {NX[0]}")
pd.DataFrame(ROWS).to_csv(f"{OUT}/01_posthoc_cells.csv", index=False)
open(f"{OUT}/01_out.txt", "w").write(HEAD + "\n" + BUF.getvalue())
