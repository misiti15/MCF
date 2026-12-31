"""I9 slope / trend, scoring half of TEST 2 (PREREG.md T2). Source of every number: 2-year backtest bars. Educational only - not financial advice.

usage:  t2.py score          (this file is called by t2.py; env PACK, T2OUT, RES, DRY as in t2.py). Needs T2OUT/DONE_fit. Run again after `t2.py safeguard ...` to add the refit rows.

Gate       FULL over the training base rate on the rows to 2026-12-24, within +-0.0005 points of I1's +0.3136% (PREREG "Data"). Printed first and written to RES/t2_gate.txt.
Primary    PLUS over FULL and FULL over NOSLOPE (the verdict) and PLUS over PLACEBO (an over-fitting control in ONE direction: above 0 is never evidence, only its failure is quoted),
           paired on the same test rows, 95% and 97.5% CI clustered by day, the day-and-ticker t (../ind-rs/code/rslib.py robust), without the best day and without the top 2 days.
           The same three on the rows to 12-24 only (comparison with I1-I7; same predictions, no refit).
Described  PLACEBO over FULL (what 13 useless columns cost), FULL over NOSLOPE-W (the back door), L-PLUS over L-FULL and L-FULL over L-NOSLOPE (the logistic parts of the same fits).
First minute (no refit, 3 scores)   FULL, NOSLOPE, PLUS on the label "next close > the close of the next bar's first minute", after one logit shift per version and month so that the
           month's mean prediction equals that label's TRAINING base rate; same paired skills. This is the bounce number the verdict uses.
Tie check (no refit, 3 scores)      the same three on changed closes only, after one logit shift per version and month to the training up-rate among changed closes.
           An incremental gain whose changed-closes skill is 0 or below is written "ties only".
Safeguard  if T2OUT holds bc_* files (t2.py safeguard), the refitted pair on the first-minute label is added (2 conditional configurations).
Also       splits of the same predictions (5 time buckets, hindsight SPY day type, 3 name classes), hit rates on all rows and on the top 40 per bar, paired hit-rate gaps,
           months (16 full months, December 2026 included; the 15-month figure to November next to it), and the T2 side of the verdict rule (RES/t2_verdict.csv).
Writes     RES/t2_gate.txt, t2_paired.csv, t2_splits.csv, t2_hits.csv, t2_hit_gaps.csv, t2_months.csv, t2_folds.csv, t2_verdict.csv.
Configurations scored here: 6 (3 first-minute + 3 tie scores); + 2 if the safeguard files are present. Splits, months, removals and the logistic parts are not extra configurations."""
import json, os
import numpy as np, pandas as pd
from ielib import sig, logit, bl, skill, ece, TOD
import rslib as RL
import t2 as T
I1_FULL, GATE_TOL, CUT, MIN_SKILL = 0.3136, 0.0005, "2026-12-24", 0.02
PRIMARY = [("PLUS", "FULL"), ("FULL", "NOSLOPE"), ("PLUS", "PLACEBO")]
DESCRIBED = [("PLACEBO", "FULL"), ("FULL", "NOSLOPE-W"), ("L-PLUS", "L-FULL"), ("L-FULL", "L-NOSLOPE")]
V3 = ["FULL", "NOSLOPE", "PLUS"]; V = T.VERS + ["L-" + v for v in T.VERS]
SRC = "2-year backtest"


def paired(p, q, y, day, tick, **kw):
    """skill of p over q (Brier and log-loss), 95% and 97.5% CI, day-clustered; each also with the day-and-ticker t and without the top 2 days"""
    a, b = bl(np.asarray(p, float), y), bl(np.asarray(q, float), y); r = dict(kw)
    for k, n in enumerate(("brier", "logloss")):
        s = skill(a[k], b[k], day); r.update({f"{n}_{x}": s[x] for x in ("skill", "se", "t", "lo", "hi", "days_better", "wo_best_day", "best_day_share")}); r[f"{n}_lo975"], r[f"{n}_hi975"] = s["skill"] - 2.2414 * s["se"], s["skill"] + 2.2414 * s["se"]
        r.update({f"{n}_{x}": v for x, v in RL.robust(b[k] - a[k], b[k], day, tick).items()})
    r.update(days=s["days"], n=s["n"]); return r


def rate(x, day):
    """mean of x in pp with a day-clustered SE, t, and without the best day"""
    u, k = np.unique(day, return_inverse=True); d, n = np.bincount(k, x), np.bincount(k); m = d.sum() / n.sum(); e = d - m * n; se = np.sqrt((e ** 2).sum() * len(u) / max(len(u) - 1, 1)) / n.sum(); j = np.argmax(d); return 100 * m, 100 * se, m / se if se > 0 else np.nan, 100 * (d.sum() - d[j]) / max(n.sum() - n[j], 1)


def top40(p, bar):
    c = np.abs(p - .5); o = np.lexsort((-c, bar)); b = bar[o]; f = np.r_[0, np.flatnonzero(b[1:] != b[:-1]) + 1]; r = np.arange(len(o)) - np.repeat(f, np.diff(np.r_[f, len(o)])); m = np.zeros(len(p), bool); m[o[r < 40]] = True; return m


def hits(p, y, day, **kw):
    """hit rate against the set's own majority side (picked in hindsight, so a hard bar)"""
    h = (p > .5) == (y > .5); up = y.mean(); maj = (y > .5) if up > .5 else (y < .5); e = rate(h.astype(float) - maj, day); return dict(kw, n=len(y), hit=100 * h.mean(), majority=100 * maj.mean(), edge_pp=e[0], edge_se=e[1], edge_t=e[2], edge_wo_best_day=e[3], up_rate=100 * up, ece=100 * ece(p, y))


def shift(p, sub, mon, mons, target):
    """one logit shift per month on the rows `sub`: the month's mean prediction becomes target[month] (a training-side number; no test label is used). Returns p on `sub`."""
    o = np.full(len(p), np.nan)
    for m in mons:
        k = (mon == m) & sub
        if not k.any(): continue
        z, a = logit(p[k].astype(float)), 0.
        for _ in range(30): q = sig(z + a); a -= (q.mean() - target[m]) / (q * (1 - q)).mean()
        o[k] = sig(z + a)
    return o[sub]


def score(pk, OUT, RES):
    mons = sorted(f.stem[4:] for f in OUT.glob("idx_*.npy")); meta = {m: json.load(open(OUT / f"meta_{m}.json")) for m in mons}; assert (OUT / "DONE_fit").exists(), "t2.py fit is not complete"; assert T.DRY or len(mons) == 16
    cat = lambda f: np.concatenate([np.load(OUT / f.format(m=m)) for m in mons]); idx = cat("idx_{m}.npy"); P = {v: cat(v + "_{m}.npy") for v in V}; assert all(np.isfinite(x).all() and len(x) == len(idx) for x in P.values())
    y = pk.y[idx].astype(float); day = pk.dayof(idx); mon = pk.month[day]; tod = pk.tod(idx); bar = idx // len(pk.sym); tk = pk.s(idx); ncl = RL.name_class(pk)[tk]; early = pk.dates[day] <= CUT
    per = lambda key: np.concatenate([np.full(meta[m]["test"], meta[m][key]) for m in mons]); base = per("base")
    j = pk.sym.index("SPY"); c = np.load(pk.d / "raw_c.npy", mmap_mode="r")[:, :, j]; o = np.load(pk.d / "raw_o.npy", mmap_mode="r")[:, 0, j]; td = np.unique(day); rs = np.array([(lambda x: x[np.isfinite(x)][-1])(c[d]) / o[d] - 1 for d in td])
    dt = np.full(len(pk.dates), -1); dt[td] = np.digitize(rs, np.quantile(rs, [1 / 3, 2 / 3])); dt = dt[day]; DT = ["SPY down day", "SPY flat day", "SPY up day"]
    pd.DataFrame(meta.values()).to_csv(RES / "t2_folds.csv", index=False)
    last = pk.dates[day.max()]; A_, E_ = f"all rows (to {last})", f"rows to {CUT}"; row = lambda a, b, k, lab, role, scope: paired(P[a][k], P[b][k] if isinstance(b, str) else b[k], y[k], day[k], tk[k], cmp=f"{a} over {b if isinstance(b, str) else 'base rate'}", label=lab, role=role, scope=scope, source=SRC)
    al = np.ones(len(y), bool); out = [row(a, b, al, "M1", "primary", A_) for a, b in PRIMARY] + [row(a, b, al, "M1", "described", A_) for a, b in DESCRIBED] + [row(v, base, al, "M1", "level", A_) for v in V]
    out += [row(a, b, early, "M1", "primary", E_) for a, b in PRIMARY] + [row(v, base, early, "M1", "level", E_) for v in V3]
    full = out[-3]["brier_skill"]; assert out[-3]["cmp"] == "FULL over base rate"; gate = abs(full - I1_FULL) <= GATE_TOL
    gtxt = f"GATE (PREREG Data; {SRC}, rows to {CUT}): FULL over the base rate {full:+.4f}% against I1's +{I1_FULL:.4f}% (tolerance +-{GATE_TOL}): " + ("PASS" if gate else "FAIL - stop and look for a build bug; if the cause is refetched bars, every T2 sentence carries both FULL numbers")
    (RES / "t2_gate.txt").write_text(gtxt + ("\n(DRY code test: labels shuffled, this line means nothing)" if T.DRY else "") + "\n")
    if not gate and not T.DRY and os.environ.get("GATE_REFETCHED") != "1":      # PREREG "Gate before any T2 number is read": no other T2 number is printed or written on a FAIL
        print(gtxt); raise SystemExit("T2 scoring stopped at the gate (only the gate line was printed; t2_gate.txt written). Look for a build bug. ONLY if the cause is shown to be refetched bars: "
                                      "record it in AMENDMENTS.md and run `GATE_REFETCHED=1 python t2.py score`; every T2 sentence then carries both FULL numbers.")
    # ---- after the first minute, no refit (3 scores): one logit shift per version and month to that label's training base rate
    ok = np.isfinite(pk.skip[idx]); yb = (pk.skip[idx] > 0).astype(float)[ok]; bfm = per("base_fm"); lb = "first-minute, no refit (bounce check)"; F = {v: shift(P[v], ok, mon, mons, {m: meta[m]["base_fm"] for m in mons}) for v in V3}
    prow = lambda Q, a, b, yy, k, lab, role: paired(Q[a], Q[b] if isinstance(b, str) else b, yy, day[k], tk[k], cmp=f"{a} over {b if isinstance(b, str) else 'base rate'}", label=lab, role=role, scope=A_, source=SRC)
    out += [prow(F, a, b, yb, ok, lb, "primary") for a, b in PRIMARY[:2]] + [prow(F, v, bfm[ok], yb, ok, lb, "level") for v in V3]
    # ---- tie check, no refit (3 scores): changed closes only, one logit shift per version and month to the training up-rate among changed closes
    ch = pk.ret[1][idx] != 0; tb = per("tb"); lt = "changed closes only, no refit (tie check)"; C_ = {v: shift(P[v], ch, mon, mons, {m: meta[m]["tb"] for m in mons}) for v in V3}
    out += [prow(C_, a, b, y[ch], ch, lt, "primary") for a, b in PRIMARY[:2]] + [prow(C_, v, tb[ch], y[ch], ch, lt, "level") for v in V3]
    # ---- STRONG safeguard refit on the first-minute label, only if it was run (conditional, 2 configurations)
    sg = [(a, b) for a, b in PRIMARY[:2] if (OUT / f"DONE_safeguard_{a}_{b}").exists()]; ls = "first-minute, REFIT (STRONG safeguard)"
    for a, b in sg:
        B = {v: cat("bc_" + v + "_{m}.npy") for v in (a, b)}; kb = np.isfinite(B[a]) & np.isfinite(B[b]); assert (kb == ok).all(); out.append(paired(B[a][kb], B[b][kb], yb, day[kb], tk[kb], cmp=f"{a} over {b}", label=ls, role="safeguard [conditional]", scope=A_, source=SRC))
    R = pd.DataFrame(out); R.to_csv(RES / "t2_paired.csv", index=False, float_format="%.6f")
    # ---- splits of the same predictions, hit rates, top 40 per bar
    sp, hh = [], []; T4 = {v: top40(P[v], bar) for v in V}
    S = [("all", "all", al), ("to 12-24", E_, early)] + [("time", TOD[k], tod == k) for k in range(5)] + [("day type", DT[k], dt == k) for k in range(3)] + [("name class", RL.NC[k], ncl == k) for k in range(3)]
    for a, b, k in S:
        if k.sum() < 2: continue
        if a != "all": sp += [paired(P[u][k], P[w][k], y[k], day[k], tk[k], cmp=f"{u} over {w}", split=a, value=b, source=SRC) for u, w in PRIMARY]
        for v in (V if a == "all" else T.VERS[:4]):
            hh.append(hits(P[v][k], y[k], day[k], version=v, subset="all rows", split=a, value=b, source=SRC)); q = k & T4[v]; hh.append(hits(P[v][q], y[q], day[q], version=v, subset="top 40 per bar", split=a, value=b, source=SRC))
    SP = pd.DataFrame(sp); SP.to_csv(RES / "t2_splits.csv", index=False, float_format="%.6f"); H = pd.DataFrame(hh); H.to_csv(RES / "t2_hits.csv", index=False, float_format="%.4f")
    hit = lambda v, k: ((P[v][k] > .5) == (y[k] > .5)).astype(float); g = []
    for sub, k in (("all rows", al), ("top 40 per bar of the first version", None)):
        for a, b in PRIMARY: kk = al if k is not None else T4[a]; g.append(dict(cmp=f"{a} minus {b}", subset=sub, source=SRC, **dict(zip(("pp", "se", "t", "wo_best_day"), rate(hit(a, kk) - hit(b, kk), day[kk])))))
    HG = pd.DataFrame(g); HG.to_csv(RES / "t2_hit_gaps.csv", index=False, float_format="%.4f")
    M = pd.DataFrame([paired(P[a][mon == m], P[b][mon == m], y[mon == m], day[mon == m], tk[mon == m], cmp=f"{a} over {b}", month=m, source=SRC) for a, b in PRIMARY + DESCRIBED[:2] for m in mons]); M.to_csv(RES / "t2_months.csv", index=False, float_format="%.6f")
    # ---- the T2 side of the verdict rule (fixed in the PREREG; T1's part - a reading at t >= 3.73, or Holm over 15 - is read from T1's tables, not here)
    q = R[R.scope == A_].set_index(["label", "cmp"]); vd = []
    FULLM = [m for m in mons if m < "2026-12" or pk.dates[-1] >= "2026-12-30" or T.DRY]; BAR_S, BAR_U = int(np.ceil(.75 * len(FULLM))), int(np.ceil(.60 * len(FULLM)))   # PREREG "Data": 12 / 10 of 16; a part December is not counted (12 / 9 of 15)
    for a, b in PRIMARY[:2]:
        c_ = f"{a} over {b}"; m1, fm, ti = q.loc[("M1", c_)], q.loc[(lb, c_)], q.loc[(lt, c_)]; z = M[(M.cmp == c_) & M.month.isin(FULLM)]; pos = int((z.brier_skill > 0).sum()); pos15 = int((z[z.month <= "2026-11"].brier_skill > 0).sum()); nm = len(z)
        ci, big, m12, m10, fm_ci, fm_pos, ll_same = m1.brier_lo > 0, m1.brier_skill >= MIN_SKILL, pos >= BAR_S, pos >= BAR_U, fm.brier_lo > 0, fm.brier_skill > 0, np.sign(m1.logloss_skill) == np.sign(m1.brier_skill)
        trig = bool(ci and big and m12 and fm_ci and ll_same); ref = R[(R.label == ls) & (R.cmp == c_)]; ref_ok = bool(len(ref) and ref.iloc[0].brier_lo > 0)
        t2class = "no incremental (WEAK or NONE by T1)" if not (ci and m10 and fm_pos) else "STRONG if T1 has a reading at t >= 3.73" if trig and ref_ok else "USEFUL"
        note = [] if ci else ["CI not above 0"]
        if ci and not fm_pos: note.append("all bounce: first-minute skill 0 or below, cannot count as USEFUL")
        if ci and fm_pos and not fm_ci: note.append("partly bounce")
        if ci and not ll_same: note.append("log-loss has the opposite sign: STRONG becomes USEFUL")
        if ti.brier_skill <= 0: note.append("ties only")
        if trig and not len(ref): note.append(f"STRONG SAFEGUARD TRIGGERED (if T1 has a reading at t >= 3.73): run `t2.py safeguard {a} {b}` then `t2.py score` again; USEFUL until the refit's CI is above 0")
        if trig and len(ref) and not ref_ok: note.append("safeguard refit CI not above 0: USEFUL, not STRONG")
        vd.append(dict(incremental=c_, source=SRC, brier_skill=m1.brier_skill, lo=m1.brier_lo, hi=m1.brier_hi, t_day=m1.brier_t, t_day_ticker=m1.brier_t_day_ticker, wo_best_day=m1.brier_wo_best_day, wo_top2_days=m1.brier_wo_top2_days, best_day_share=m1.brier_best_day_share, logloss_skill=m1.logloss_skill,
                       months_positive=pos, months=nm, months_positive_to_nov=pos15, first_minute_skill=fm.brier_skill, first_minute_lo=fm.brier_lo, first_minute_hi=fm.brier_hi, changed_closes_skill=ti.brier_skill, changed_closes_lo=ti.brier_lo,
                       safeguard_refit_skill=ref.iloc[0].brier_skill if len(ref) else np.nan, safeguard_refit_lo=ref.iloc[0].brier_lo if len(ref) else np.nan, t2_side=t2class, notes="; ".join(note)))
    VD = pd.DataFrame(vd); VD.to_csv(RES / "t2_verdict.csv", index=False, float_format="%.6f"); pl = q.loc[("M1", "PLUS over PLACEBO")]; nconf = 6 + 2 * len(sg)
    if T.DRY:
        print(f"ran (DRY, labels shuffled within day - nothing is a result): {len(R)} paired rows, {len(SP)} split rows, {len(H)} hit rows, {len(HG)} hit-gap rows, {len(M)} month rows, {len(VD)} verdict rows; safeguard pairs present: {sg}")
    else:
        pd.set_option("display.width", 280, "display.max_columns", 60, "display.max_colwidth", 200); C = ["cmp", "label", "role", "scope", "brier_skill", "brier_lo", "brier_hi", "brier_lo975", "brier_hi975", "brier_t", "brier_t_day_ticker", "brier_wo_best_day", "brier_wo_top2_days", "brier_best_day_share", "logloss_skill", "logloss_lo", "logloss_hi", "n", "days"]
        print(f"Educational only - not financial advice. Source of every number below: {SRC} bars (Hunch's 200 names), walk-forward by month, 'v2-like' models, not v2."); print(gtxt); print(R[C].round(5).to_string())
        print(SP[["cmp", "split", "value", "brier_skill", "brier_lo", "brier_hi", "brier_t_day_ticker", "brier_wo_top2_days", "logloss_skill", "n"]].round(5).to_string()); print(H.round(3).to_string()); print(HG.round(4).to_string())
        print(M[["cmp", "month", "brier_skill", "brier_lo", "brier_hi", "logloss_skill"]].round(5).to_string())
        for a, b in PRIMARY + DESCRIBED[:2]: z = M[M.cmp == f"{a} over {b}"]; print(f"{a} over {b}: months positive {(z[z.month.isin(FULLM)].brier_skill > 0).sum()} of {len(FULLM)} full months (bars {BAR_S} STRONG / {BAR_U} USEFUL); to November {(z[z.month <= '2026-11'].brier_skill > 0).sum()} of {(z.month <= '2026-11').sum()}")
        if not pl.brier_lo > 0: print("CONTROL: PLUS is not told apart from scrambled columns (PLUS over PLACEBO: CI not above 0)")
        else: print("CONTROL: PLUS over PLACEBO has its CI above 0 (an over-fitting control only; never quoted as evidence)")
        print(f"T2 side of the verdict (the bars: CI above 0; >= +0.02%; {BAR_S} of {len(FULLM)} full months STRONG / {BAR_U} USEFUL; first-minute CI above 0; 'incremental' = either line, all conditions on the same line):"); print(VD.T.to_string())
    print(f"CONFIGS scored by this command: {nconf} (3 first-minute + 3 tie scores, no refit" + (f"; + {2 * len(sg)} safeguard refits [conditional]" if sg else "") + f"). T2 running count: 5 fits + {nconf} = {5 + nconf}; the forward check (t2_forward.py) adds 2.")
